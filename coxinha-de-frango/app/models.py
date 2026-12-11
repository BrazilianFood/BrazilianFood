"""Tabelas SQLite (via SQLModel) e acesso ao banco."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlmodel import Field, Session, SQLModel, create_engine

#: Status possíveis de uma tarefa da fila.
JOB_STATUSES = ("aguardando", "baixando", "processando", "concluido", "erro", "pausado", "cancelado", "ignorado")
ACTIVE_STATUSES = ("baixando", "processando")
FINAL_STATUSES = ("concluido", "erro", "cancelado", "ignorado")


def utcnow() -> datetime:
    """Data/hora atual em UTC (com fuso, como o SQLModel exige)."""
    return datetime.now(timezone.utc)


class Job(SQLModel, table=True):
    """Uma tarefa de download (um vídeo)."""

    id: int | None = Field(default=None, primary_key=True)
    url: str
    video_id: str | None = Field(default=None, index=True)
    title: str | None = None
    channel: str | None = None
    thumbnail: str | None = None
    duration: float | None = None
    options_json: str = "{}"
    status: str = Field(default="aguardando", index=True)
    progress: float = 0.0
    stage: str | None = None
    error: str | None = None
    filepath: str | None = None
    downloaded_bytes: int | None = None
    total_bytes: int | None = None
    attempts: int = 0
    subscription_id: int | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
    finished_at: datetime | None = None


class LibraryItem(SQLModel, table=True):
    """Um arquivo baixado com sucesso (biblioteca/histórico)."""

    id: int | None = Field(default=None, primary_key=True)
    video_id: str = Field(index=True)
    job_id: int | None = None
    title: str
    channel: str | None = Field(default=None, index=True)
    channel_url: str | None = None
    upload_date: str | None = Field(default=None, index=True)
    duration: float | None = None
    width: int | None = None
    height: int | None = Field(default=None, index=True)
    fps: float | None = None
    vcodec: str | None = None
    acodec: str | None = None
    dynamic_range: str | None = None
    ext: str | None = None
    filesize: int | None = None
    filepath: str = Field(index=True)
    thumbnail: str | None = None
    integrity: str = "nao_verificado"
    audio_only: bool = False
    downloaded_at: datetime = Field(default_factory=utcnow, index=True)


class Subscription(SQLModel, table=True):
    """Canal ou playlist verificado periodicamente."""

    id: int | None = Field(default=None, primary_key=True)
    url: str
    name: str | None = None
    kind: str = "channel"
    interval_hours: float = 6.0
    options_json: str = "{}"
    enabled: bool = True
    only_new: bool = False  # se verdadeiro, ignora os vídeos existentes na primeira verificação
    scan_limit: int = 0  # 0 = todos os itens
    last_checked: datetime | None = None
    last_result: str | None = None
    created_at: datetime = Field(default_factory=utcnow)


class SeenVideo(SQLModel, table=True):
    """Vídeos marcados como "vistos" por uma assinatura (não serão baixados)."""

    id: int | None = Field(default=None, primary_key=True)
    subscription_id: int = Field(index=True)
    video_id: str = Field(index=True)


_engine: Engine | None = None


@event.listens_for(Engine, "connect")
def _sqlite_pragmas(dbapi_conn: Any, _record: Any) -> None:
    """WAL + busy_timeout para acesso concorrente de várias threads."""
    if dbapi_conn.__class__.__module__.startswith("sqlite3"):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA busy_timeout=10000")
        cur.close()


def init_db(db_path: Path | str) -> Engine:
    """Cria (se preciso) o banco e as tabelas. ``":memory:"`` é aceito nos testes."""
    global _engine
    url = "sqlite://" if str(db_path) == ":memory:" else f"sqlite:///{db_path}"
    kwargs: dict[str, Any] = {"connect_args": {"check_same_thread": False}}
    if str(db_path) == ":memory:":
        from sqlalchemy.pool import StaticPool

        kwargs["poolclass"] = StaticPool
    _engine = create_engine(url, **kwargs)
    SQLModel.metadata.create_all(_engine)
    return _engine


def get_engine() -> Engine:
    """Engine atual (``init_db`` precisa ter sido chamado)."""
    if _engine is None:
        raise RuntimeError("Banco de dados não inicializado.")
    return _engine


@contextmanager
def session_scope() -> Iterator[Session]:
    """Sessão com commit automático ao final."""
    with Session(get_engine(), expire_on_commit=False) as session:
        yield session
        session.commit()
