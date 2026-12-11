"""Aplicação FastAPI: rotas REST, WebSocket de progresso e arquivos estáticos."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import ipaddress
import json
import logging
import os
import platform
import subprocess
import shutil
import sys
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import func, or_
from sqlmodel import col, select

from . import __version__
from .config import Settings, detect_js_runtimes, get_settings, is_docker, setup_logging, update_settings
from .downloader import (
    FFMPEG_INSTRUCTIONS,
    DownloadOptions,
    InvalidUrlError,
    analyze_url,
    classify_url,
    convert_template,
    encerrar_ffmpegs,
    extract_video_id,
    ffmpeg_status,
    installed_ytdlp_version,
    is_newer,
    latest_ytdlp_version,
    translate_error,
    validate_url,
    ytdlp_version,
)
from .models import Job, LibraryItem, SeenVideo, Subscription, init_db, session_scope
from .dicionario import obter as obter_dicionario
from .autocorrecao import AguardandoCorrecao, autocorrecao, instalar_ytdlp, recarregar_ytdlp
from .pastas import (
    PastaError,
    criar_pasta,
    dialogo_nativo,
    listar_pastas,
    localizar_arquivo,
    mostrar_na_pasta,
    pasta_existente_mais_proxima,
    raizes,
)
from .queue import DownloadQueue
from .scheduler import SubscriptionScheduler

log = logging.getLogger("coxinha")
STATIC_DIR = Path(__file__).parent / "static"
SESSION_COOKIE = "coxinha_sessao"


# ---------------------------------------------------------------------------
# Estado global
# ---------------------------------------------------------------------------


class AppState:
    """Objetos compartilhados pela aplicação."""

    queue: DownloadQueue
    scheduler: SubscriptionScheduler
    latest_ytdlp: str | None = None
    ffmpeg: dict[str, Any] = {}
    updating: bool = False
    inicio: float = 0.0


state = AppState()


async def _check_ytdlp_update() -> None:
    state.latest_ytdlp = await asyncio.to_thread(latest_ytdlp_version)
    current = ytdlp_version()
    if is_newer(state.latest_ytdlp, current):
        log.warning("Nova versão do yt-dlp disponível: %s (atual %s).", state.latest_ytdlp, current)
        state.queue.notify(
            f"Nova versão do yt-dlp disponível ({state.latest_ytdlp}). Atualize em Configurações.", "warning"
        )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Inicializa banco, fila e agendador; encerra tudo ao desligar."""
    settings = get_settings()
    setup_logging(settings)
    log.info("🍗 Coxinha de Frango %s — yt-dlp %s", __version__, ytdlp_version())
    init_db(settings.db_path)
    state.ffmpeg = ffmpeg_status(settings)
    if not state.ffmpeg["ok"]:
        log.error(FFMPEG_INSTRUCTIONS)
    if not detect_js_runtimes():
        log.warning("Nenhum runtime JavaScript (deno/node) encontrado: alguns formatos do YouTube podem faltar.")
    if settings.host not in ("127.0.0.1", "localhost", "::1") and not settings.password:
        log.warning("Escutando em %s SEM senha! Defina COXINHA_PASSWORD para acesso pela rede.", settings.host)
    state.inicio = time.time()
    state.queue = DownloadQueue()
    state.scheduler = SubscriptionScheduler(state.queue)
    loop = asyncio.get_running_loop()
    autocorrecao.emitir = lambda msg: loop.call_soon_threadsafe(state.queue.broadcast, msg)
    await state.queue.start()
    await state.scheduler.start()
    if settings.check_ytdlp_update:
        asyncio.create_task(_check_ytdlp_update())
    try:
        yield
    finally:
        await state.scheduler.stop()
        await state.queue.stop()
        encerrar_ffmpegs()


app = FastAPI(title="Coxinha de Frango", version=__version__, lifespan=lifespan, docs_url="/api/docs")
app.add_middleware(GZipMiddleware, minimum_size=2000)  # o Dicionário tem centenas de KB


# ---------------------------------------------------------------------------
# Autenticação opcional
# ---------------------------------------------------------------------------


def _session_token(settings: Settings) -> str:
    return hmac.new(settings.secret_key.encode(), settings.password.encode(), hashlib.sha256).hexdigest()


def _is_loopback(host: str | None) -> bool:
    try:
        return ipaddress.ip_address(host or "").is_loopback
    except ValueError:
        return host in ("localhost", "testclient")


def _is_authorized(host: str | None, cookies: dict[str, str]) -> bool:
    settings = get_settings()
    if not settings.password or _is_loopback(host):
        return True
    return hmac.compare_digest(cookies.get(SESSION_COOKIE, ""), _session_token(settings))


_PUBLIC_PATHS = {"/api/auth", "/api/login", "/api/versao"}


@app.middleware("http")
async def auth_middleware(request: Request, call_next: Any) -> Response:
    """Exige login nas rotas /api quando há senha e o acesso não é local."""
    path = request.url.path
    if path.startswith("/api") and path not in _PUBLIC_PATHS:
        if not _is_authorized(request.client.host if request.client else None, dict(request.cookies)):
            return JSONResponse({"detail": "Faça login para continuar."}, status_code=401)
    response = await call_next(request)
    if path.startswith("/static"):
        response.headers["Cache-Control"] = "no-cache"  # revalida após atualizações
    return response


class LoginBody(BaseModel):
    password: str


@app.get("/api/auth")
async def auth_status(request: Request) -> dict[str, bool]:
    """Diz se é preciso login e se o navegador já está autenticado."""
    settings = get_settings()
    host = request.client.host if request.client else None
    return {
        "required": bool(settings.password) and not _is_loopback(host),
        "authenticated": _is_authorized(host, dict(request.cookies)),
    }


def assinatura_do_codigo() -> str:
    """Impressão digital do código Python da Coxinha (caminho, tamanho e data de cada ``app/**/*.py``).

    Calculada ao iniciar e de novo a cada consulta: se mudar, o servidor em execução é mais
    velho que o código no disco (o HTML/JS são lidos do disco na hora, o Python não).
    """
    raiz = Path(__file__).parent
    h = hashlib.sha256()
    for arquivo in sorted(raiz.rglob("*.py")):
        try:
            info = arquivo.stat()
        except OSError:
            continue
        h.update(f"{arquivo.relative_to(raiz).as_posix()}|{info.st_size}|{info.st_mtime_ns}\n".encode())
    return h.hexdigest()[:16]


ASSINATURA_INICIAL = assinatura_do_codigo()


@app.get("/api/versao")
async def versao() -> dict[str, Any]:
    """Versão e assinatura do código em execução; ``desatualizado`` se o código no disco mudou."""
    atual = await asyncio.to_thread(assinatura_do_codigo)
    return {"versao": __version__, "assinatura": ASSINATURA_INICIAL, "assinatura_disco": atual,
            "desatualizado": atual != ASSINATURA_INICIAL, "pid": os.getpid()}


@app.post("/api/desligar")
async def desligar(request: Request) -> dict[str, bool]:
    """Desliga o servidor (só por acesso local). Usado pelo CoxinhadeFrango.exe para trocar uma instância velha."""
    if not _is_loopback(request.client.host if request.client else None):
        raise HTTPException(403, "Só é possível desligar a Coxinha pelo próprio computador.")

    async def _do() -> None:
        await asyncio.sleep(0.3)
        await state.scheduler.stop()
        await state.queue.stop()
        encerrar_ffmpegs()  # senão o ffmpeg de um trecho fica órfão gravando o mesmo .part
        os._exit(0)

    asyncio.create_task(_do())
    return {"ok": True}


@app.post("/api/login")
async def login(body: LoginBody) -> JSONResponse:
    """Valida a senha e grava o cookie de sessão."""
    settings = get_settings()
    if not settings.password:
        return JSONResponse({"ok": True})
    if not hmac.compare_digest(body.password.encode(), settings.password.encode()):
        await asyncio.sleep(1.5)  # dificulta tentativa e erro
        raise HTTPException(401, "Senha incorreta.")
    resp = JSONResponse({"ok": True})
    resp.set_cookie(SESSION_COOKIE, _session_token(settings), httponly=True, samesite="strict", max_age=60 * 60 * 24 * 30)
    return resp


@app.post("/api/logout")
async def logout() -> JSONResponse:
    """Apaga o cookie de sessão."""
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(SESSION_COOKIE)
    return resp


# ---------------------------------------------------------------------------
# Status e análise
# ---------------------------------------------------------------------------


@app.get("/api/status")
async def status() -> dict[str, Any]:
    """Versões, ffmpeg, runtimes JS e se há atualização do yt-dlp."""
    current = ytdlp_version()
    installed = installed_ytdlp_version()
    return {
        "app_version": __version__,
        "ytdlp": {
            "loaded": current,
            "installed": installed,
            "latest": state.latest_ytdlp,
            "update_available": is_newer(state.latest_ytdlp, installed or current),
            "restart_required": bool(installed and installed != current),
            "updating": state.updating,
        },
        "ffmpeg": state.ffmpeg,
        "ffmpeg_instructions": None if state.ffmpeg.get("ok") else FFMPEG_INSTRUCTIONS,
        "js_runtimes": sorted(detect_js_runtimes()),
        "docker": is_docker(),
        "platform": platform.system(),
    }


class AnalyzeBody(BaseModel):
    url: str
    as_playlist: bool = False


@app.post("/api/analyze")
async def analyze(body: AnalyzeBody) -> dict[str, Any]:
    """Analisa uma URL (vídeo, playlist ou canal)."""
    try:
        url = validate_url(body.url)
    except InvalidUrlError as exc:
        raise HTTPException(400, str(exc)) from exc
    try:
        settings = get_settings()
        return await asyncio.to_thread(
            autocorrecao.executar,
            lambda extras: analyze_url(url, settings, as_playlist=body.as_playlist, extras=extras),
            "Análise",
        )
    except AguardandoCorrecao as exc:
        raise HTTPException(503, f"{exc.mensagem} Acompanhe no painel de notificações da Home.") from exc
    except Exception as exc:  # noqa: BLE001
        log.info("Falha ao analisar %s: %s", url, exc)
        raise HTTPException(422, translate_error(exc)[0]) from exc


def default_options(settings: Settings) -> DownloadOptions:
    """Opções de download padrão derivadas das configurações."""
    return DownloadOptions(
        quality="best" if settings.default_quality == "advanced" else settings.default_quality,
        container=settings.default_container,
        audio_format=settings.default_audio_format,
        subtitle_langs=settings.subtitle_lang_list or ["pt", "en"],
        embed_thumbnail=settings.embed_thumbnail,
        embed_metadata=settings.embed_metadata,
        write_info_json=settings.write_info_json,
    )


# ---------------------------------------------------------------------------
# Fila
# ---------------------------------------------------------------------------


class DownloadItem(BaseModel):
    url: str
    video_id: str | None = None
    title: str | None = None
    channel: str | None = None
    duration: float | None = None
    thumbnail: str | None = None


class DownloadRequest(BaseModel):
    items: list[DownloadItem] = Field(min_length=1, max_length=5000)
    options: DownloadOptions


@app.post("/api/downloads")
async def create_downloads(body: DownloadRequest) -> dict[str, Any]:
    """Coloca um ou mais vídeos na fila."""
    try:
        if body.options.filename_template:
            convert_template(body.options.filename_template)
        if body.options.quality == "advanced":
            from .downloader import build_format

            build_format(body.options)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    created = []
    for item in body.items:
        try:
            url = validate_url(item.url)
        except InvalidUrlError as exc:
            raise HTTPException(400, f"{item.url}: {exc}") from exc
        if classify_url(url) != "video":
            raise HTTPException(400, "Para playlists e canais, analise a URL e selecione os vídeos.")
        job = state.queue.add(
            url, body.options, title=item.title, channel=item.channel, thumbnail=item.thumbnail,
            duration=item.duration, video_id=item.video_id or extract_video_id(url),
        )
        created.append(job.id)
    return {"ok": True, "created": created}


@app.get("/api/jobs")
async def list_jobs() -> list[dict[str, Any]]:
    """Lista as tarefas da fila."""
    return state.queue.list_jobs()


def _atualizar_caminho(antigo: str, novo: str) -> None:
    """Grava o novo endereço de um arquivo movido na fila e na biblioteca."""
    with session_scope() as s:
        for job in s.exec(select(Job).where(Job.filepath == antigo)).all():
            job.filepath = novo
            s.add(job)
        for item in s.exec(select(LibraryItem).where(LibraryItem.filepath == antigo)).all():
            item.filepath = novo
            s.add(item)


async def _abrir_pasta(path: Path, request: Request, video_id: str | None = None) -> dict[str, Any]:
    """Abre o gerenciador de arquivos do servidor mostrando ``path`` (fila e biblioteca).

    Se o arquivo foi movido ou renomeado depois do download, procura-o pelo nome ou pelo
    ``[id do vídeo]`` perto das pastas de destino, atualiza o endereço guardado e mostra o
    novo lugar. Não encontrando, abre a pasta mais próxima que ainda existe, com um aviso.
    """
    if is_docker():
        raise HTTPException(400, f"Rodando no Docker: abra a pasta no computador hospedeiro ({path.parent.name}).")
    local = _is_loopback(request.client.host if request.client else None)
    onde = "" if local else " (no computador servidor)"
    alvo, aviso, mensagem = path, False, f"Pasta aberta{onde}."
    if not path.exists():
        destinos = await asyncio.to_thread(_pastas_de_destino)
        acima = [p.parent for p in destinos if p.parent != p and p.parent != Path(p.anchor)]
        achado = await asyncio.to_thread(localizar_arquivo, path, [*destinos, *acima], video_id)
        if achado:
            await asyncio.to_thread(_atualizar_caminho, str(path), str(achado))
            alvo, aviso = achado, True
            mensagem = f"O arquivo tinha sido movido. Encontrei em {achado.parent} e atualizei o endereço{onde}."
        else:
            pasta = pasta_existente_mais_proxima(path)
            if pasta is None:
                raise HTTPException(404, "O arquivo não existe mais no disco, nem a pasta onde ele estava.")
            alvo, aviso = pasta, True
            mensagem = (f"O arquivo não está mais em {path.parent} (foi movido, renomeado ou apagado) "
                        f"e não o encontrei perto das pastas de destino. Abri {pasta}{onde}.")
    try:
        mostrar_na_pasta(alvo)
    except PastaError as exc:
        raise HTTPException(500, str(exc)) from exc
    return {"ok": True, "message": mensagem, "aviso": aviso, "caminho": str(alvo)}


@app.post("/api/jobs/{job_id}/open-folder")
async def job_open_folder(job_id: int, request: Request) -> dict[str, Any]:
    """Mostra na pasta o arquivo de uma tarefa concluída da fila."""
    job = state.queue.get_job(job_id)
    if job is None:
        raise HTTPException(404, "Tarefa não encontrada.")
    if not job.filepath:
        raise HTTPException(409, "Esta tarefa ainda não tem arquivo concluído.")
    return await _abrir_pasta(Path(job.filepath), request, job.video_id)


@app.post("/api/jobs/{job_id}/{action}")
async def job_action(job_id: int, action: Literal["pause", "cancel", "retry"]) -> dict[str, bool]:
    """Pausa, cancela ou tenta novamente uma tarefa."""
    fn = {"pause": state.queue.pause, "cancel": state.queue.cancel, "retry": state.queue.retry}[action]
    if not fn(job_id):
        raise HTTPException(409, "Ação não disponível para esta tarefa.")
    return {"ok": True}


@app.delete("/api/jobs/{job_id}")
async def remove_job(job_id: int) -> dict[str, bool]:
    """Remove uma tarefa da lista (o arquivo baixado é mantido)."""
    if not state.queue.remove(job_id):
        raise HTTPException(404, "Tarefa não encontrada.")
    return {"ok": True}


@app.post("/api/jobs-clear")
async def clear_jobs() -> dict[str, int]:
    """Remove da lista as tarefas finalizadas."""
    return {"removed": state.queue.clear_finished()}


# ---------------------------------------------------------------------------
# Biblioteca
# ---------------------------------------------------------------------------


def _item_dict(item: LibraryItem) -> dict[str, Any]:
    data = item.model_dump(mode="json")
    data["exists"] = Path(item.filepath).exists()
    data["folder"] = str(Path(item.filepath).parent)
    return data


@app.get("/api/library")
async def library(
    q: str = "",
    channel: str = "",
    min_height: int | None = None,
    max_height: int | None = None,
    date_from: str = "",
    date_to: str = "",
    media: Literal["", "video", "audio"] = "",
    sort: Literal["recent", "oldest", "title", "size", "published"] = "recent",
    limit: int = 200,
    offset: int = 0,
) -> dict[str, Any]:
    """Lista a biblioteca com busca e filtros."""
    stmt = select(LibraryItem)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(col(LibraryItem.title).ilike(like), col(LibraryItem.channel).ilike(like),
                              col(LibraryItem.video_id) == q))
    if channel:
        stmt = stmt.where(LibraryItem.channel == channel)
    if min_height is not None:
        stmt = stmt.where(col(LibraryItem.height) >= min_height)
    if max_height is not None:
        stmt = stmt.where(col(LibraryItem.height) <= max_height)
    if date_from:
        stmt = stmt.where(col(LibraryItem.upload_date) >= date_from)
    if date_to:
        stmt = stmt.where(col(LibraryItem.upload_date) <= date_to)
    if media:
        stmt = stmt.where(LibraryItem.audio_only == (media == "audio"))
    order = {
        "recent": col(LibraryItem.downloaded_at).desc(),
        "oldest": col(LibraryItem.downloaded_at).asc(),
        "title": col(LibraryItem.title).asc(),
        "size": col(LibraryItem.filesize).desc(),
        "published": col(LibraryItem.upload_date).desc(),
    }[sort]
    with session_scope() as s:
        total = s.exec(select(func.count()).select_from(stmt.subquery())).one()
        items = s.exec(stmt.order_by(order).offset(offset).limit(min(limit, 1000))).all()
        return {"total": total, "items": [_item_dict(i) for i in items]}


@app.get("/api/library/stats")
async def library_stats() -> dict[str, Any]:
    """Totais: quantidade, espaço e divisão por canal e por resolução."""
    with session_scope() as s:
        count, size = s.exec(select(func.count(), func.coalesce(func.sum(LibraryItem.filesize), 0))).one()
        by_channel = s.exec(
            select(LibraryItem.channel, func.count(), func.coalesce(func.sum(LibraryItem.filesize), 0))
            .group_by(LibraryItem.channel)
            .order_by(func.sum(LibraryItem.filesize).desc())
        ).all()
        by_height = s.exec(
            select(LibraryItem.height, func.count()).group_by(LibraryItem.height).order_by(col(LibraryItem.height).desc())
        ).all()
    return {
        "count": count,
        "size": size,
        "by_channel": [{"channel": c or "—", "count": n, "size": sz} for c, n, sz in by_channel],
        "by_height": [{"height": h, "count": n} for h, n in by_height],
    }


def _library_item(item_id: int) -> LibraryItem:
    with session_scope() as s:
        item = s.get(LibraryItem, item_id)
    if item is None:
        raise HTTPException(404, "Item não encontrado na biblioteca.")
    return item


_MEDIA_TYPES = {
    ".mp4": "video/mp4", ".m4v": "video/mp4", ".webm": "video/webm", ".mkv": "video/x-matroska",
    ".mov": "video/quicktime", ".m4a": "audio/mp4", ".mp3": "audio/mpeg", ".opus": "audio/ogg",
    ".ogg": "audio/ogg", ".flac": "audio/flac", ".wav": "audio/wav",
}


@app.get("/api/library/{item_id}/file")
async def library_file(item_id: int, download: bool = False) -> FileResponse:
    """Entrega o arquivo para reproduzir no navegador (com suporte a Range) ou baixar."""
    item = _library_item(item_id)
    path = Path(item.filepath)
    if not path.is_file():
        raise HTTPException(404, "O arquivo não existe mais no disco.")
    media_type = _MEDIA_TYPES.get(path.suffix.lower(), "application/octet-stream")
    return FileResponse(path, media_type=media_type, filename=path.name if download else None,
                        content_disposition_type="attachment" if download else "inline")


@app.post("/api/library/{item_id}/open-folder")
async def open_folder(item_id: int, request: Request) -> dict[str, Any]:
    """Abre a pasta do arquivo no gerenciador de arquivos da máquina servidora."""
    item = _library_item(item_id)
    return await _abrir_pasta(Path(item.filepath), request, item.video_id)


def _pastas_de_destino() -> list[Path]:
    """Pastas onde a Coxinha gravou downloads: a padrão e as escolhidas na página Baixar."""
    pastas = {get_settings().download_dir.resolve()}
    with session_scope() as s:
        for options_json in s.exec(select(Job.options_json).where(col(Job.options_json).contains("pasta_destino"))):
            destino = json.loads(options_json or "{}").get("pasta_destino")
            if destino:
                pastas.add(Path(destino).resolve())
    return sorted(pastas)


@app.delete("/api/library/{item_id}")
async def delete_library_item(item_id: int, delete_file: bool = False) -> dict[str, Any]:
    """Remove o item da biblioteca e, se pedido, apaga o arquivo do disco."""
    item = _library_item(item_id)
    removed_file = False
    if delete_file:
        path = Path(item.filepath)
        if path.exists():
            if not any(path.resolve().is_relative_to(p) for p in _pastas_de_destino()):
                raise HTTPException(400, "Por segurança, só apago arquivos dentro da pasta de destino.")
            try:
                path.unlink()
                removed_file = True
            except OSError as exc:
                raise HTTPException(500, f"Não foi possível apagar o arquivo: {exc}") from exc
    with session_scope() as s:
        obj = s.get(LibraryItem, item_id)
        if obj:
            s.delete(obj)
    return {"ok": True, "file_deleted": removed_file}


# ---------------------------------------------------------------------------
# Assinaturas
# ---------------------------------------------------------------------------


class SubscriptionBody(BaseModel):
    url: str
    name: str | None = None
    interval_hours: float = Field(default=6.0, ge=0.25, le=24 * 30)
    options: DownloadOptions | None = None
    enabled: bool = True
    only_new: bool = False
    scan_limit: int = Field(default=0, ge=0, le=100000)


class SubscriptionPatch(BaseModel):
    name: str | None = None
    interval_hours: float | None = Field(default=None, ge=0.25, le=24 * 30)
    options: DownloadOptions | None = None
    enabled: bool | None = None
    scan_limit: int | None = Field(default=None, ge=0, le=100000)


def _sub_dict(sub: Subscription) -> dict[str, Any]:
    data = sub.model_dump(mode="json")
    data["options"] = json.loads(sub.options_json or "{}")
    data.pop("options_json", None)
    data["checking"] = state.scheduler.is_checking(sub.id or 0)
    if sub.last_checked:
        from datetime import timedelta

        data["next_check"] = (sub.last_checked + timedelta(hours=sub.interval_hours)).isoformat()
    return data


@app.get("/api/subscriptions")
async def list_subscriptions() -> list[dict[str, Any]]:
    """Lista as assinaturas."""
    with session_scope() as s:
        return [_sub_dict(x) for x in s.exec(select(Subscription).order_by(col(Subscription.id))).all()]


@app.post("/api/subscriptions")
async def create_subscription(body: SubscriptionBody) -> dict[str, Any]:
    """Cadastra um canal ou playlist para verificação periódica."""
    try:
        url = validate_url(body.url)
    except InvalidUrlError as exc:
        raise HTTPException(400, str(exc)) from exc
    kind = classify_url(url)
    if kind == "video":
        raise HTTPException(400, "Assinaturas são para canais ou playlists, não para um vídeo único.")
    options = body.options or default_options(get_settings())
    sub = Subscription(url=url, name=body.name, kind=kind, interval_hours=body.interval_hours,
                       options_json=options.model_dump_json(), enabled=body.enabled, only_new=body.only_new,
                       scan_limit=body.scan_limit)
    with session_scope() as s:
        s.add(sub)
        s.flush()
        s.refresh(sub)
    asyncio.create_task(state.scheduler.check(sub.id or 0))
    return _sub_dict(sub)


@app.patch("/api/subscriptions/{sub_id}")
async def update_subscription(sub_id: int, body: SubscriptionPatch) -> dict[str, Any]:
    """Altera uma assinatura."""
    with session_scope() as s:
        sub = s.get(Subscription, sub_id)
        if sub is None:
            raise HTTPException(404, "Assinatura não encontrada.")
        changes = body.model_dump(exclude_unset=True)
        if "options" in changes and body.options is not None:
            sub.options_json = body.options.model_dump_json()
        for key in ("name", "interval_hours", "enabled", "scan_limit"):
            if key in changes and changes[key] is not None:
                setattr(sub, key, changes[key])
        s.add(sub)
    return _sub_dict(sub)


@app.delete("/api/subscriptions/{sub_id}")
async def delete_subscription(sub_id: int) -> dict[str, bool]:
    """Remove uma assinatura (os vídeos já baixados ficam)."""
    with session_scope() as s:
        sub = s.get(Subscription, sub_id)
        if sub is None:
            raise HTTPException(404, "Assinatura não encontrada.")
        for seen in s.exec(select(SeenVideo).where(SeenVideo.subscription_id == sub_id)).all():
            s.delete(seen)
        s.delete(sub)
    return {"ok": True}


@app.post("/api/subscriptions/{sub_id}/check")
async def check_subscription(sub_id: int) -> dict[str, Any]:
    """Verifica a assinatura agora."""
    return await state.scheduler.check(sub_id)


# ---------------------------------------------------------------------------
# Configurações
# ---------------------------------------------------------------------------


@app.get("/api/settings")
async def read_settings() -> dict[str, Any]:
    """Configurações atuais e opções padrão de download."""
    settings = get_settings()
    return {"settings": settings.public_dict(), "defaults": default_options(settings).model_dump()}


@app.put("/api/settings")
async def write_settings(changes: dict[str, Any]) -> dict[str, Any]:
    """Altera configurações (somente campos editáveis)."""
    if "filename_template" in changes:
        try:
            convert_template(str(changes["filename_template"]))
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
    try:
        settings = update_settings(changes)
    except (ValueError, OSError) as exc:
        raise HTTPException(400, f"Configuração inválida: {exc}") from exc
    state.queue.wake()  # concorrência pode ter mudado
    return {"settings": settings.public_dict(), "defaults": default_options(settings).model_dump()}


@app.get("/api/pastas")
async def pastas_listar(caminho: str = "") -> dict[str, Any]:
    """Lista subpastas para o seletor de pasta de destino (navegação pelo servidor)."""
    settings = get_settings()
    try:
        data = await asyncio.to_thread(listar_pastas, caminho or None, settings.download_dir)
    except PastaError as exc:
        raise HTTPException(400, str(exc)) from exc
    data["raizes"] = await asyncio.to_thread(raizes, [settings.download_dir])
    return data


class NovaPastaBody(BaseModel):
    pai: str
    nome: str


@app.post("/api/pastas")
async def pastas_criar(body: NovaPastaBody) -> dict[str, str]:
    """Cria uma subpasta a partir do seletor de pasta."""
    try:
        return {"caminho": criar_pasta(body.pai, body.nome)}
    except PastaError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/pastas/dialogo")
async def pastas_dialogo(request: Request, inicial: str = "") -> dict[str, Any]:
    """Abre a janela nativa "Selecionar pasta" do sistema (só para acesso local, fora do Docker)."""
    if is_docker() or not _is_loopback(request.client.host if request.client else None):
        raise HTTPException(400, "A janela do sistema só abre quando o navegador está no mesmo computador da Coxinha.")
    pasta_inicial = Path(inicial) if inicial and Path(inicial).is_dir() else get_settings().download_dir
    try:
        escolhida = await asyncio.to_thread(dialogo_nativo, pasta_inicial)
    except PastaError as exc:
        raise HTTPException(500, str(exc)) from exc
    return {"caminho": escolhida}


@app.post("/api/cookies")
async def upload_cookies(file: UploadFile) -> dict[str, Any]:
    """Recebe o cookies.txt (formato Netscape) exportado do navegador."""
    content = await file.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(400, "Arquivo grande demais para um cookies.txt.")
    text = content.decode("utf-8", errors="replace")
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    if not lines or not any(len(ln.split("\t")) >= 7 for ln in lines):
        raise HTTPException(400, "Isso não parece um cookies.txt no formato Netscape (use a extensão indicada no README).")
    if "youtube.com" not in text:
        raise HTTPException(400, "O arquivo não contém cookies do youtube.com.")
    settings = get_settings()
    settings.cookies_path.write_text(text, encoding="utf-8")
    try:
        os.chmod(settings.cookies_path, 0o600)
    except OSError:
        pass
    if not settings.use_cookies:
        update_settings({"use_cookies": True})
    return {"ok": True, "lines": len(lines)}


@app.delete("/api/cookies")
async def delete_cookies() -> dict[str, bool]:
    """Apaga o cookies.txt salvo."""
    path = get_settings().cookies_path
    if path.exists():
        path.unlink()
    update_settings({"use_cookies": False})
    return {"ok": True}


@app.post("/api/ytdlp/update")
async def ytdlp_update(canal: Literal["estavel", "nightly"] = "estavel") -> dict[str, Any]:
    """Atualiza o yt-dlp via pip (estável ou nightly) e o recarrega na hora, sem reiniciar."""
    if state.updating:
        raise HTTPException(409, "Atualização já em andamento.")
    state.updating = True
    try:
        antes = ytdlp_version()
        ok, output = await asyncio.to_thread(instalar_ytdlp, canal == "nightly")
        installed = installed_ytdlp_version()
        if ok and installed and installed != antes:
            await asyncio.to_thread(recarregar_ytdlp)
            autocorrecao.liberar_agora()
            autocorrecao.notificar("yt-dlp atualizado", f"Versão {ytdlp_version()} ({canal}) carregada sem reiniciar.",
                                   "resolvido")
            state.queue.wake()
        state.latest_ytdlp = await asyncio.to_thread(latest_ytdlp_version) or state.latest_ytdlp
    finally:
        state.updating = False
    return {
        "ok": ok,
        "installed": installed,
        "loaded": ytdlp_version(),
        "restart_required": bool(installed and installed != ytdlp_version()),
        "output": output,
    }


class AcaoBody(BaseModel):
    tipo: Literal["cookies_navegador", "tentar_agora", "limpar"]
    navegador: str = "auto"


@app.post("/api/autocorrecao/acao")
async def autocorrecao_acao(body: AcaoBody) -> dict[str, Any]:
    """Ações do painel de notificações: autorizar cookies do navegador, tentar agora, limpar."""
    if body.tipo == "cookies_navegador":
        try:
            update_settings({"cookies_navegador": body.navegador})
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        autocorrecao.notificar("Cookies do navegador autorizados",
                               "Vou usar a sessão do YouTube do seu navegador nas próximas tentativas.", "info")
    if body.tipo == "limpar":
        autocorrecao.notificacoes.clear()
        return {"ok": True}
    autocorrecao.liberar_agora()
    state.queue.retry_waiting_now()
    return {"ok": True}


def _uso_disco(pasta: Path) -> dict[str, Any]:
    try:
        uso = shutil.disk_usage(pasta)
    except OSError:
        return {"pasta": str(pasta), "total": None, "livre": None, "usado": None}
    return {"pasta": str(pasta), "total": uso.total, "livre": uso.free, "usado": uso.used}


@app.get("/api/painel")
async def painel(request: Request) -> dict[str, Any]:
    """Tudo o que a Home (dashboard) mostra: sessão, fila, biblioteca, disco, saúde e notificações."""
    settings = get_settings()
    host = request.client.host if request.client else None
    with session_scope() as s:
        contagem = dict(s.exec(select(Job.status, func.count()).group_by(Job.status)).all())
        recentes_jobs = s.exec(select(Job).where(col(Job.finished_at).is_not(None))
                               .order_by(col(Job.finished_at).desc()).limit(8)).all()
        total, tamanho = s.exec(select(func.count(), func.coalesce(func.sum(LibraryItem.filesize), 0))).one()
        alta = s.exec(select(func.count()).where(col(LibraryItem.height) >= 2160)).one()
        recentes = s.exec(select(LibraryItem).order_by(col(LibraryItem.downloaded_at).desc()).limit(6)).all()
        subs = s.exec(select(Subscription).where(Subscription.enabled == True)).all()  # noqa: E712
    proximas = []
    for sub in subs:
        proxima = (sub.last_checked + timedelta(hours=sub.interval_hours)).isoformat() if sub.last_checked else None
        proximas.append({"id": sub.id, "nome": sub.name or sub.url, "proxima": proxima, "resultado": sub.last_result})
    proximas.sort(key=lambda x: x["proxima"] or "")
    return {
        "sessao": {
            "inicio": datetime.fromtimestamp(state.inicio, timezone.utc).isoformat() if state.inicio else None,
            "uptime": round(time.time() - state.inicio) if state.inicio else 0,
            "versao": __version__,
            "ytdlp": ytdlp_version(),
            "host": settings.host,
            "port": settings.port,
            "acesso": "local" if _is_loopback(host) else "rede",
            "senha": bool(settings.password),
            "pid": os.getpid(),
            "python": platform.python_version(),
            "sistema": f"{platform.system()} {platform.release()}",
        },
        "fila": contagem,
        "atividade": [{"id": j.id, "titulo": j.title or j.url, "status": j.status, "fim": j.finished_at.isoformat()
                       if j.finished_at else None, "erro": j.error} for j in recentes_jobs],
        "biblioteca": {"total": total, "tamanho": tamanho, "alta": alta,
                       "recentes": [_item_dict(i) for i in recentes]},
        "disco": _uso_disco(settings.download_dir),
        "assinaturas": proximas[:5],
        "saude": {"ffmpeg": state.ffmpeg.get("ok", False), "js": sorted(detect_js_runtimes()),
                  "ytdlp_atualizado": not is_newer(state.latest_ytdlp, installed_ytdlp_version() or ytdlp_version()),
                  "cookies": settings.use_cookies and settings.cookies_path.exists(),
                  "proxy": bool(settings.proxy)},
        "autocorrecao": autocorrecao.resumo(),
    }


@app.post("/api/restart")
async def restart() -> dict[str, bool]:
    """Reinicia o processo (útil após atualizar o yt-dlp)."""
    async def _do() -> None:
        await asyncio.sleep(0.5)
        await state.scheduler.stop()
        await state.queue.stop()
        if not is_docker():  # no Docker, "restart: unless-stopped" sobe o contêiner de novo
            env = {**os.environ, "COXINHA_RESTART_DELAY": "2"}
            subprocess.Popen([sys.executable, "-m", "app"], cwd=str(Path(__file__).parent.parent), env=env)  # noqa: S603
        encerrar_ffmpegs()  # senão o ffmpeg de um trecho fica órfão gravando o mesmo .part
        os._exit(0)

    asyncio.create_task(_do())
    return {"ok": True}


# ---------------------------------------------------------------------------
# WebSocket
# ---------------------------------------------------------------------------


@app.websocket("/ws")
async def websocket(ws: WebSocket) -> None:
    """Envia eventos da fila em tempo real (progresso, mudanças, avisos)."""
    if not _is_authorized(ws.client.host if ws.client else None, dict(ws.cookies)):
        await ws.close(code=4401)
        return
    await ws.accept()
    q = state.queue.subscribe()
    try:
        await ws.send_json({"type": "hello", "time": datetime.now().isoformat()})
        while True:
            try:
                msg = await asyncio.wait_for(q.get(), timeout=25)
            except asyncio.TimeoutError:
                msg = {"type": "ping"}
            await ws.send_json(msg)
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        state.queue.unsubscribe(q)


# ---------------------------------------------------------------------------
# Frontend
# ---------------------------------------------------------------------------


def rotas_da_api() -> list[tuple[str, str]]:
    """Pares ``("MÉTODO /caminho", "função")`` de todas as rotas, para o Dicionário."""
    pares: list[tuple[str, str]] = []
    for rota in app.routes:
        caminho = getattr(rota, "path", "")
        funcao = getattr(getattr(rota, "endpoint", None), "__name__", "")
        if not funcao or caminho.startswith(("/static", "/api/docs", "/openapi", "/docs", "/redoc")):
            continue
        metodos = sorted(getattr(rota, "methods", None) or {"WS"})
        pares += [(f"{m} {caminho}", funcao) for m in metodos if m != "HEAD"]
    return pares


@app.get("/api/dicionario")
async def dicionario() -> dict[str, Any]:
    """Entradas do Dicionário, enriquecidas com a localização atual no código."""
    dados = await asyncio.to_thread(obter_dicionario, rotas_da_api())
    return {**dados, "versao_app": __version__}


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    """Página única da interface."""
    return FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-cache"})


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
