"""Fila de downloads assíncrona (asyncio + threads), sem Redis.

* As tarefas ficam no SQLite (tabela :class:`~app.models.Job`), então a fila
  sobrevive a reinícios; tarefas interrompidas voltam para "aguardando" e o yt-dlp
  retoma os arquivos ``.part``.
* Um *dispatcher* inicia tarefas enquanto houver vagas (``settings.concurrency``,
  ajustável em tempo real). Cada download roda numa thread do ``ThreadPoolExecutor``.
* O progresso vem das threads via ``loop.call_soon_threadsafe`` e é repassado aos
  ouvintes (WebSocket) como mensagens JSON.
* Erros temporários (rede, 403, 429) são repetidos com backoff exponencial.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from sqlmodel import col, delete, select

from .autocorrecao import AguardandoCorrecao
from .config import Settings, get_settings
from .downloader import (
    DownloadCancelled,
    DownloadOptions,
    DownloadResult,
    IntegrityError,
    JobContext,
    extract_video_id,
    run_download_auto,
    translate_error,
)
from .models import ACTIVE_STATUSES, FINAL_STATUSES, Job, LibraryItem, session_scope, utcnow

log = logging.getLogger(__name__)

Runner = Callable[[JobContext, Settings], DownloadResult]


class DownloadQueue:
    """Gerencia a fila de downloads.

    Args:
        runner: função que executa um download (injetável para testes).
        settings_provider: função que devolve as configurações atuais.
        backoff_base: segundos de espera antes da 1ª nova tentativa (dobra a cada falha).
        max_workers: limite de threads (o limite efetivo é ``settings.concurrency``).
    """

    def __init__(
        self,
        runner: Runner = run_download_auto,
        settings_provider: Callable[[], Settings] = get_settings,
        backoff_base: float = 5.0,
        max_workers: int = 8,
    ) -> None:
        self._runner = runner
        self._settings = settings_provider
        self._backoff_base = backoff_base
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="coxinha-dl")
        self._loop: asyncio.AbstractEventLoop | None = None
        self._wake: asyncio.Event | None = None
        self._dispatcher: asyncio.Task[None] | None = None
        self._running: dict[int, JobContext] = {}
        self._tasks: set[asyncio.Task[None]] = set()
        self._live: dict[int, dict[str, Any]] = {}
        self._actions: dict[int, str] = {}  # job_id -> "pausar" | "cancelar" | "remover"
        self._retry_at: dict[int, float] = {}
        self._listeners: set[asyncio.Queue[dict[str, Any]]] = set()
        self.on_finished: list[Callable[[Job], None]] = []

    # ------------------------------------------------------------------ ciclo de vida

    async def start(self) -> None:
        """Recupera tarefas interrompidas e inicia o dispatcher."""
        self._loop = asyncio.get_running_loop()
        self._wake = asyncio.Event()
        with session_scope() as s:
            for job in s.exec(select(Job).where(col(Job.status).in_(ACTIVE_STATUSES))).all():
                job.status = "aguardando"
                job.stage = "Retomando após reinício"
                s.add(job)
        self._dispatcher = asyncio.create_task(self._dispatch_loop(), name="coxinha-dispatcher")
        self.wake()

    async def stop(self) -> None:
        """Interrompe downloads em andamento (ficam como "aguardando" para retomar depois)."""
        for job_id, ctx in list(self._running.items()):
            self._actions[job_id] = "desligar"
            ctx.cancel_event.set()
        if self._dispatcher:
            self._dispatcher.cancel()
        if self._tasks:
            await asyncio.wait(self._tasks, timeout=10)
        self._executor.shutdown(wait=False, cancel_futures=True)

    def wake(self) -> None:
        """Pede ao dispatcher para olhar a fila de novo (ex.: concorrência mudou)."""
        if self._wake is not None:
            self._wake.set()

    # ------------------------------------------------------------------ ouvintes

    def subscribe(self) -> asyncio.Queue[dict[str, Any]]:
        """Registra um ouvinte (ex.: conexão WebSocket) e devolve sua fila de mensagens."""
        q: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=1000)
        self._listeners.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue[dict[str, Any]]) -> None:
        """Remove um ouvinte."""
        self._listeners.discard(q)

    def broadcast(self, message: dict[str, Any]) -> None:
        """Envia uma mensagem a todos os ouvintes (descarta se algum estiver lotado)."""
        for q in list(self._listeners):
            try:
                q.put_nowait(message)
            except asyncio.QueueFull:
                pass

    def notify(self, message: str, level: str = "info") -> None:
        """Mostra um aviso na interface."""
        self.broadcast({"type": "notice", "level": level, "message": message})

    # ------------------------------------------------------------------ consulta

    def snapshot(self, job: Job) -> dict[str, Any]:
        """Job em dicionário, incluindo o progresso ao vivo (velocidade, ETA)."""
        data = job.model_dump(mode="json")
        data["options"] = json.loads(job.options_json or "{}")
        data.pop("options_json", None)
        data["speed"] = None
        data["eta"] = None
        if job.id is not None and job.id in self._live and job.status in ACTIVE_STATUSES:
            data.update(self._live[job.id])
        if job.id in self._retry_at:
            data["retry_in"] = max(0, round(self._retry_at[job.id] - time.monotonic()))
        return data

    def list_jobs(self, limit: int = 500) -> list[dict[str, Any]]:
        """Lista as tarefas, mais recentes primeiro."""
        with session_scope() as s:
            jobs = s.exec(select(Job).order_by(col(Job.id).desc()).limit(limit)).all()
            return [self.snapshot(j) for j in jobs]

    def get_job(self, job_id: int) -> Job | None:
        """Busca uma tarefa pelo ID."""
        with session_scope() as s:
            return s.get(Job, job_id)

    def is_queued(self, video_id: str, *, include_errors: bool = False) -> bool:
        """Verdadeiro se o vídeo já está na fila (não finalizado; opcionalmente com erro)."""
        excluded = tuple(s for s in FINAL_STATUSES if not (include_errors and s == "erro"))
        with session_scope() as s:
            stmt = select(Job.id).where(Job.video_id == video_id, col(Job.status).not_in(excluded))
            return s.exec(stmt).first() is not None

    # ------------------------------------------------------------------ comandos

    def add(
        self,
        url: str,
        options: DownloadOptions,
        *,
        title: str | None = None,
        channel: str | None = None,
        thumbnail: str | None = None,
        duration: float | None = None,
        video_id: str | None = None,
        subscription_id: int | None = None,
    ) -> Job:
        """Adiciona um vídeo à fila e devolve a tarefa criada."""
        vid = video_id or extract_video_id(url)
        job = Job(
            url=url,
            video_id=vid,
            title=title,
            channel=channel,
            thumbnail=thumbnail or (f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg" if vid else None),
            duration=duration,
            options_json=options.model_dump_json(),
            subscription_id=subscription_id,
        )
        with session_scope() as s:
            s.add(job)
            s.flush()
            s.refresh(job)
        self.broadcast({"type": "job", "job": self.snapshot(job)})
        self.wake()
        return job

    def _set(self, job_id: int, **fields: Any) -> Job | None:
        with session_scope() as s:
            job = s.get(Job, job_id)
            if job is None:
                return None
            for k, v in fields.items():
                setattr(job, k, v)
            job.updated_at = utcnow()
            s.add(job)
        self.broadcast({"type": "job", "job": self.snapshot(job)})
        return job

    def pause(self, job_id: int) -> bool:
        """Pausa uma tarefa (o arquivo .part é mantido para retomar depois)."""
        return self._interrupt(job_id, "pausar", "pausado", "Pausado")

    def cancel(self, job_id: int) -> bool:
        """Cancela uma tarefa."""
        return self._interrupt(job_id, "cancelar", "cancelado", "Cancelado")

    def _interrupt(self, job_id: int, action: str, status: str, stage: str) -> bool:
        if job_id in self._running:
            self._actions[job_id] = action
            self._running[job_id].cancel_event.set()
            self._set(job_id, stage="Interrompendo…")
            return True
        job = self.get_job(job_id)
        if job is None or job.status in FINAL_STATUSES:
            return False
        self._retry_at.pop(job_id, None)
        self._set(job_id, status=status, stage=stage)
        return True

    def retry(self, job_id: int) -> bool:
        """Recoloca na fila uma tarefa pausada, cancelada, com erro ou concluída."""
        if job_id in self._running:
            return False
        job = self.get_job(job_id)
        if job is None:
            return False
        self._retry_at.pop(job_id, None)
        self._set(job_id, status="aguardando", error=None, stage=None, attempts=0, progress=0.0 if job.status != "pausado" else job.progress)
        self.wake()
        return True

    def remove(self, job_id: int) -> bool:
        """Remove a tarefa da lista (interrompe se estiver rodando). O arquivo baixado é mantido."""
        if job_id in self._running:
            self._actions[job_id] = "remover"
            self._running[job_id].cancel_event.set()
            return True
        with session_scope() as s:
            job = s.get(Job, job_id)
            if job is None:
                return False
            s.delete(job)
        self._retry_at.pop(job_id, None)
        self.broadcast({"type": "job_removed", "id": job_id})
        return True

    def retry_waiting_now(self) -> int:
        """Antecipa as novas tentativas: tarefas aguardando uma espera (backoff/correção) rodam já."""
        n = len(self._retry_at)
        self._retry_at.clear()
        self.wake()
        return n

    def clear_finished(self) -> int:
        """Remove da lista todas as tarefas concluídas/ignoradas/canceladas."""
        with session_scope() as s:
            ids = s.exec(select(Job.id).where(col(Job.status).in_(("concluido", "ignorado", "cancelado")))).all()
            s.exec(delete(Job).where(col(Job.id).in_(ids)))  # type: ignore[call-overload]
        for job_id in ids:
            self.broadcast({"type": "job_removed", "id": job_id})
        return len(ids)

    # ------------------------------------------------------------------ execução

    def _next_waiting(self) -> Job | None:
        now = time.monotonic()
        blocked = set(self._running) | {j for j, t in self._retry_at.items() if t > now}
        with session_scope() as s:
            stmt = select(Job).where(Job.status == "aguardando").order_by(col(Job.id))
            if blocked:
                stmt = stmt.where(col(Job.id).not_in(blocked))
            return s.exec(stmt.limit(1)).first()

    async def _dispatch_loop(self) -> None:
        assert self._wake is not None
        while True:
            try:
                await asyncio.wait_for(self._wake.wait(), timeout=1.0)
            except asyncio.TimeoutError:
                pass
            self._wake.clear()
            try:
                while len(self._running) < self._settings().concurrency:
                    job = self._next_waiting()
                    if job is None:
                        break
                    self._start_job(job)
            except Exception:  # noqa: BLE001 — o dispatcher nunca pode morrer
                log.exception("Erro no dispatcher da fila")

    def _start_job(self, job: Job) -> None:
        assert job.id is not None and self._loop is not None
        job_id = job.id
        self._retry_at.pop(job_id, None)
        options = DownloadOptions.model_validate_json(job.options_json or "{}")
        loop = self._loop

        def report(data: dict[str, Any]) -> None:
            loop.call_soon_threadsafe(self._on_report, job_id, data)

        ctx = JobContext(job_id=job_id, url=job.url, options=options, video_id=job.video_id, report=report)
        self._running[job_id] = ctx
        self._live[job_id] = {"speed": None, "eta": None}
        self._set(job_id, status="baixando", stage="Iniciando", error=None, attempts=job.attempts + 1)
        task = asyncio.create_task(self._run(job_id, ctx), name=f"coxinha-job-{job_id}")
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    def _on_report(self, job_id: int, data: dict[str, Any]) -> None:
        if job_id not in self._running or self._running[job_id].cancel_event.is_set():
            return
        live = self._live.setdefault(job_id, {})
        live.update({k: v for k, v in data.items() if k != "status"})
        status = data.get("status")
        job = self.get_job(job_id)
        if job is None:
            return
        if status and status != job.status or data.get("stage") != job.stage and status == "processando":
            self._set(job_id, status=status or job.status, stage=data.get("stage"), progress=data.get("progress", job.progress))
            return
        job.progress = float(data.get("progress") or job.progress)
        job.stage = data.get("stage") or job.stage
        job.downloaded_bytes = data.get("downloaded_bytes") or job.downloaded_bytes
        job.total_bytes = data.get("total_bytes") or job.total_bytes
        self.broadcast({"type": "job", "job": self.snapshot(job)})

    async def _run(self, job_id: int, ctx: JobContext) -> None:
        assert self._loop is not None
        settings = self._settings()
        try:
            result = await self._loop.run_in_executor(self._executor, self._runner, ctx, settings)
        except DownloadCancelled:
            self._finish_interrupted(job_id)
        except AguardandoCorrecao as exc:
            self._adiar(job_id, exc.mensagem, exc.espera)
        except IntegrityError as exc:
            self._fail(job_id, f"Falha na verificação de integridade: {exc}", retryable=False)
        except Exception as exc:  # noqa: BLE001
            if ctx.cancel_event.is_set():
                self._finish_interrupted(job_id)
            else:
                message, retryable = translate_error(exc)
                log.warning("Tarefa %s falhou: %s (%s)", job_id, message, exc)
                self._fail(job_id, message, retryable=retryable)
        else:
            self._complete(job_id, result)
        finally:
            self._running.pop(job_id, None)
            self._live.pop(job_id, None)
            self._actions.pop(job_id, None)
            self.wake()

    def _finish_interrupted(self, job_id: int) -> None:
        action = self._actions.get(job_id, "cancelar")
        if action == "remover":
            with session_scope() as s:
                job = s.get(Job, job_id)
                if job:
                    s.delete(job)
            self.broadcast({"type": "job_removed", "id": job_id})
        elif action == "desligar":
            self._set(job_id, status="aguardando", stage="Retomará ao reiniciar")
        elif action == "pausar":
            live = self._live.get(job_id, {})
            self._set(
                job_id, status="pausado", stage="Pausado (o arquivo .part será retomado)",
                progress=float(live.get("progress") or 0.0),
                downloaded_bytes=live.get("downloaded_bytes"), total_bytes=live.get("total_bytes"),
            )
        else:
            self._set(job_id, status="cancelado", stage="Cancelado")

    def _fail(self, job_id: int, message: str, *, retryable: bool) -> None:
        job = self.get_job(job_id)
        if job is None:
            return
        max_retries = self._settings().max_retries
        if retryable and job.attempts <= max_retries:
            delay = self._backoff_base * (2 ** (job.attempts - 1))
            self._retry_at[job_id] = time.monotonic() + delay
            self._set(
                job_id,
                status="aguardando",
                error=message,
                stage=f"Nova tentativa ({job.attempts}/{max_retries}) em {delay:.0f}s",
            )
            if self._loop:
                self._loop.call_later(delay + 0.05, self.wake)
            return
        self._set(job_id, status="erro", error=message, stage=None, finished_at=utcnow())
        self._notify_finished(job_id)

    def _adiar(self, job_id: int, mensagem: str, espera: float) -> None:
        """Problema temporário em correção (bloqueio, rede): volta a aguardar e tenta depois sozinha.

        Não conta como tentativa — a tarefa espera o tempo que for preciso (pode ser cancelada).
        """
        job = self.get_job(job_id)
        if job is None:
            return
        espera = max(30.0, espera)
        self._retry_at[job_id] = time.monotonic() + espera
        self._set(job_id, status="aguardando", attempts=max(0, job.attempts - 1), error=mensagem,
                  stage=f"Correção automática em andamento — nova tentativa em {round(espera / 60) or 1} min")
        if self._loop:
            self._loop.call_later(espera + 0.05, self.wake)

    def _complete(self, job_id: int, result: DownloadResult) -> None:
        info = result.info or {}
        if result.skipped:
            self._set(job_id, status="ignorado", stage="Já baixado antes (archive.txt)", progress=100.0, finished_at=utcnow())
            self._notify_finished(job_id)
            return
        path = result.filepath
        fields: dict[str, Any] = {
            "status": "concluido",
            "progress": 100.0,
            "stage": "Íntegro ✔" if result.integrity == "ok" else "Concluído",
            "filepath": str(path) if path else None,
            "finished_at": utcnow(),
            "error": None,
        }
        if info.get("title"):
            fields["title"] = info["title"]
        if info.get("channel") or info.get("uploader"):
            fields["channel"] = info.get("channel") or info.get("uploader")
        job = self._set(job_id, **fields)
        if job and path:
            arquivos = result.arquivos or [path]
            trechos = DownloadOptions.model_validate_json(job.options_json or "{}").trechos
            for i, arquivo in enumerate(arquivos):
                rotulo, duracao = None, None
                if trechos and len(arquivos) == len(trechos):
                    rotulo, duracao = f"trecho {trechos[i].rotulo()}", trechos[i].fim - trechos[i].inicio
                elif trechos:
                    rotulo, duracao = f"{len(trechos)} trechos", sum(t.fim - t.inicio for t in trechos)
                self._record_library(job, arquivo, info, result.integrity, rotulo, duracao)
        self._notify_finished(job_id)

    def _record_library(self, job: Job, path: Path, info: dict[str, Any], integrity: str,
                        trecho: str | None = None, duracao: float | None = None) -> None:
        upload = info.get("upload_date")
        try:
            size = os.path.getsize(path)
        except OSError:
            size = None
        audio_only = (info.get("vcodec") or "none") == "none" or path.suffix.lower() in (
            ".mp3", ".m4a", ".opus", ".flac", ".ogg", ".wav", ".aac"
        )
        item = LibraryItem(
            video_id=info.get("id") or job.video_id or "",
            job_id=job.id,
            title=(info.get("title") or job.title or path.stem) + (f" — {trecho}" if trecho else ""),
            channel=info.get("channel") or info.get("uploader") or job.channel,
            channel_url=info.get("channel_url"),
            upload_date=f"{upload[:4]}-{upload[4:6]}-{upload[6:]}" if upload and len(upload) == 8 else upload,
            duration=duracao or info.get("duration"),
            width=None if audio_only else info.get("width"),
            height=None if audio_only else info.get("height"),
            fps=None if audio_only else info.get("fps"),
            vcodec=None if audio_only else info.get("vcodec"),
            acodec=info.get("acodec"),
            dynamic_range=None if audio_only else info.get("dynamic_range"),
            ext=path.suffix.lstrip(".").lower(),
            filesize=size,
            filepath=str(path),
            thumbnail=f"https://i.ytimg.com/vi/{info.get('id') or job.video_id}/mqdefault.jpg",
            integrity=integrity,
            audio_only=audio_only,
        )
        with session_scope() as s:
            old = s.exec(select(LibraryItem).where(LibraryItem.filepath == str(path))).first()
            if old:
                s.delete(old)
            s.add(item)
        self.broadcast({"type": "library_changed"})

    def _notify_finished(self, job_id: int) -> None:
        job = self.get_job(job_id)
        if job is None:
            return
        for callback in self.on_finished:
            try:
                callback(job)
            except Exception:  # noqa: BLE001
                log.exception("Erro em callback de término")
