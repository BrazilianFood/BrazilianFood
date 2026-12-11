"""Verificação periódica das assinaturas (canais e playlists).

A cada minuto o agendador procura assinaturas "vencidas" (``last_checked`` +
``interval_hours`` no passado), lista os vídeos de forma rápida (``extract_flat``)
e coloca na fila apenas os que ainda não estão no ``archive.txt`` do yt-dlp.
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from sqlmodel import select

from .autocorrecao import AguardandoCorrecao, autocorrecao
from .config import Settings, get_settings
from .downloader import DownloadOptions, list_entries, translate_error, video_url
from .models import SeenVideo, Subscription, session_scope, utcnow
from .queue import DownloadQueue

log = logging.getLogger(__name__)

Lister = Callable[..., dict[str, Any]]


def archived_ids(settings: Settings) -> set[str]:
    """IDs de vídeos do YouTube registrados no ``archive.txt``."""
    path = settings.archive_path
    if not path.exists():
        return set()
    ids: set[str] = set()
    with path.open(encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) == 2 and parts[0].lower() == "youtube":
                ids.add(parts[1])
    return ids


class SubscriptionScheduler:
    """Agendador das assinaturas."""

    def __init__(
        self,
        queue: DownloadQueue,
        lister: Lister = list_entries,
        settings_provider: Callable[[], Settings] = get_settings,
        tick_seconds: float = 60.0,
    ) -> None:
        self._queue = queue
        self._lister = lister
        self._settings = settings_provider
        self._tick = tick_seconds
        self._task: asyncio.Task[None] | None = None
        self._checking: set[int] = set()

    async def start(self) -> None:
        """Inicia o laço de verificação em segundo plano."""
        self._task = asyncio.create_task(self._loop(), name="coxinha-scheduler")

    async def stop(self) -> None:
        """Para o laço."""
        if self._task:
            self._task.cancel()

    def is_checking(self, sub_id: int) -> bool:
        """Indica se a assinatura está sendo verificada agora."""
        return sub_id in self._checking

    async def _loop(self) -> None:
        await asyncio.sleep(5)  # deixa a aplicação terminar de subir
        while True:
            try:
                for sub_id in self.due_subscriptions():
                    await self.check(sub_id)
            except Exception:  # noqa: BLE001
                log.exception("Erro no agendador de assinaturas")
            await asyncio.sleep(self._tick)

    def due_subscriptions(self) -> list[int]:
        """IDs das assinaturas ativas cuja próxima verificação já passou."""
        now = utcnow()
        with session_scope() as s:
            subs = s.exec(select(Subscription).where(Subscription.enabled == True)).all()  # noqa: E712
            return [
                sub.id
                for sub in subs
                if sub.id is not None
                and (sub.last_checked is None or now - sub.last_checked >= timedelta(hours=sub.interval_hours))
            ]

    async def check(self, sub_id: int) -> dict[str, Any]:
        """Verifica uma assinatura agora e enfileira os vídeos novos."""
        if sub_id in self._checking:
            return {"ok": False, "message": "Verificação já em andamento."}
        self._checking.add(sub_id)
        self._queue.broadcast({"type": "subscription", "id": sub_id, "checking": True})
        try:
            with session_scope() as s:
                sub = s.get(Subscription, sub_id)
            if sub is None:
                return {"ok": False, "message": "Assinatura não encontrada."}
            settings = self._settings()
            limite = sub.scan_limit or None

            def listar(extras: dict[str, Any]) -> dict[str, Any]:
                if self._lister is list_entries:
                    return list_entries(sub.url, settings, limit=limite, extras=extras)
                return self._lister(sub.url, settings, limit=limite)

            try:
                listing = await asyncio.to_thread(autocorrecao.executar, listar, f"Assinatura {sub.name or sub.url}")
            except AguardandoCorrecao as exc:
                self._save_result(sub_id, f"Aguardando correção automática: {exc.mensagem}", name=None)
                return {"ok": False, "message": exc.mensagem}
            except Exception as exc:  # noqa: BLE001
                message = translate_error(exc)[0]
                log.warning("Falha ao verificar assinatura %s: %s", sub_id, exc)
                self._save_result(sub_id, f"Erro: {message}", name=None)
                return {"ok": False, "message": message}
            result = self._process(sub, listing, settings)
            self._save_result(sub_id, result["message"], name=listing.get("title") or listing.get("channel"))
            if result["added"]:
                self._queue.notify(f"🍗 {sub.name or sub.url}: {result['added']} vídeo(s) novo(s) na fila.")
            return result
        finally:
            self._checking.discard(sub_id)
            self._queue.broadcast({"type": "subscription", "id": sub_id, "checking": False})

    def _process(self, sub: Subscription, listing: dict[str, Any], settings: Settings) -> dict[str, Any]:
        entries = [e for e in listing.get("entries") or [] if e.get("live_status") not in ("is_upcoming", "is_live")]
        archive = archived_ids(settings)
        with session_scope() as s:
            seen = set(s.exec(select(SeenVideo.video_id).where(SeenVideo.subscription_id == sub.id)).all())
        if sub.only_new and sub.last_checked is None:
            with session_scope() as s:
                for e in entries:
                    if e["id"] not in seen:
                        s.add(SeenVideo(subscription_id=sub.id or 0, video_id=e["id"]))
            return {"ok": True, "added": 0, "message": f"Ponto de partida salvo: {len(entries)} vídeo(s) existente(s) ignorado(s)."}

        options = DownloadOptions.model_validate(json.loads(sub.options_json or "{}"))
        added = 0
        for e in entries:
            vid = e["id"]
            if vid in archive or vid in seen or self._queue.is_queued(vid, include_errors=True):
                continue
            self._queue.add(
                video_url(vid), options, title=e.get("title"), channel=e.get("channel") or listing.get("channel"),
                duration=e.get("duration"), video_id=vid, subscription_id=sub.id,
            )
            added += 1
        msg = f"{added} vídeo(s) novo(s) adicionado(s) à fila." if added else f"Nada novo ({len(entries)} vídeo(s) verificados)."
        return {"ok": True, "added": added, "message": msg}

    def _save_result(self, sub_id: int, message: str, name: str | None) -> None:
        with session_scope() as s:
            sub = s.get(Subscription, sub_id)
            if sub is None:
                return
            sub.last_checked = utcnow()
            sub.last_result = message
            if name and not sub.name:
                sub.name = name
            s.add(sub)
