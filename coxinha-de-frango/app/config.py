"""Configurações da aplicação.

As configurações vêm de três camadas (da menor para a maior prioridade):

1. Valores padrão definidos em :class:`Settings`;
2. Variáveis de ambiente com prefixo ``COXINHA_`` (ou arquivo ``.env``);
3. Arquivo ``data/settings.json``, gravado pela aba *Configurações* da interface.

Algumas opções (host, porta, pastas de dados) só fazem sentido no ambiente e
não são editáveis pela interface — ver :data:`EDITABLE_FIELDS`.
"""

from __future__ import annotations

import json
import logging
import logging.handlers
import os
import secrets
import shutil
import threading
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

QualityPreset = Literal[
    "best", "compatible", "4320", "2160", "1440", "1080", "720", "480", "audio", "advanced"
]
ContainerChoice = Literal["auto", "mkv", "mp4"]

#: Campos que podem ser alterados pela interface web e persistidos em settings.json.
EDITABLE_FIELDS: frozenset[str] = frozenset(
    {
        "download_dir",
        "default_quality",
        "default_container",
        "default_audio_format",
        "concurrency",
        "rate_limit",
        "use_cookies",
        "filename_template",
        "subtitle_langs",
        "embed_thumbnail",
        "embed_metadata",
        "write_info_json",
        "verify_integrity",
        "check_ytdlp_update",
        "max_retries",
        "cookies_navegador",
        "proxy",
    }
)


class Settings(BaseSettings):
    """Todas as configurações da Coxinha de Frango."""

    model_config = SettingsConfigDict(
        env_prefix="COXINHA_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- Servidor (somente via ambiente) ---
    host: str = "127.0.0.1"
    port: int = 8000
    password: str = ""
    data_dir: Path = BASE_DIR / "data"
    log_level: str = "INFO"
    ffmpeg_location: str = ""

    # --- Editáveis pela interface ---
    download_dir: Path = BASE_DIR / "downloads"
    default_quality: QualityPreset = "best"
    default_container: ContainerChoice = "auto"
    default_audio_format: Literal["original", "mp3", "flac"] = "original"
    concurrency: int = Field(default=2, ge=1, le=8)
    rate_limit: str = ""  # ex.: "5M" = 5 MiB/s; vazio = sem limite
    use_cookies: bool = False
    filename_template: str = "{canal}/{data_publicacao} - {titulo} [{id}].{ext}"
    subtitle_langs: str = "pt,en"
    embed_thumbnail: bool = True
    embed_metadata: bool = True
    write_info_json: bool = True
    verify_integrity: bool = True
    check_ytdlp_update: bool = True
    max_retries: int = Field(default=3, ge=0, le=10)
    cookies_navegador: str = ""  # "" = não ler; "auto" ou nome do navegador (autorização do usuário)
    proxy: str = ""  # ex.: http://usuario:senha@host:porta ou socks5://host:porta

    @field_validator("cookies_navegador")
    @classmethod
    def _validate_browser(cls, value: str) -> str:
        """Aceita vazio, ``auto`` ou um navegador suportado pelo yt-dlp."""
        value = value.strip().lower()
        if value not in ("", "auto", "firefox", "edge", "chrome", "brave", "opera", "vivaldi", "chromium", "safari"):
            raise ValueError("Navegador não suportado para leitura de cookies.")
        return value

    @field_validator("proxy")
    @classmethod
    def _validate_proxy(cls, value: str) -> str:
        """Aceita vazio ou uma URL http(s)/socks4/socks5."""
        value = value.strip()
        if value and not value.split("://", 1)[0] in ("http", "https", "socks4", "socks4a", "socks5", "socks5h"):
            raise ValueError("Proxy inválido. Use, por exemplo, http://host:porta ou socks5://host:porta.")
        return value

    @field_validator("rate_limit")
    @classmethod
    def _validate_rate(cls, value: str) -> str:
        """Aceita vazio ou número com sufixo opcional K/M/G (ex.: ``500K``, ``5M``)."""
        value = value.strip().upper()
        if value and not (value[:-1] if value[-1] in "KMG" else value).replace(".", "", 1).isdigit():
            raise ValueError("Limite de velocidade inválido. Use, por exemplo, 500K ou 5M.")
        return value

    # --- Caminhos derivados ---
    @property
    def db_path(self) -> Path:
        """Caminho do banco SQLite."""
        return self.data_dir / "coxinha.db"

    @property
    def archive_path(self) -> Path:
        """Arquivo ``download_archive`` do yt-dlp (vídeos já baixados)."""
        return self.data_dir / "archive.txt"

    @property
    def cookies_path(self) -> Path:
        """Local do ``cookies.txt`` exportado pelo usuário."""
        return self.data_dir / "cookies.txt"

    @property
    def settings_file(self) -> Path:
        """Arquivo JSON com as alterações feitas pela interface."""
        return self.data_dir / "settings.json"

    @property
    def log_dir(self) -> Path:
        """Pasta de logs."""
        return self.data_dir / "logs"

    @property
    def secret_key(self) -> str:
        """Chave usada para assinar o cookie de sessão (criada na primeira execução)."""
        key_file = self.data_dir / "secret.key"
        if not key_file.exists():
            key_file.write_text(secrets.token_hex(32), encoding="utf-8")
        return key_file.read_text(encoding="utf-8").strip()

    @property
    def subtitle_lang_list(self) -> list[str]:
        """Idiomas de legenda como lista."""
        return [lang.strip() for lang in self.subtitle_langs.split(",") if lang.strip()]

    def public_dict(self) -> dict[str, object]:
        """Configurações editáveis + informações somente leitura, para a interface."""
        data = {name: getattr(self, name) for name in sorted(EDITABLE_FIELDS)}
        data["download_dir"] = str(self.download_dir)
        data["cookies_present"] = self.cookies_path.exists()
        data["password_enabled"] = bool(self.password)
        data["host"] = self.host
        data["port"] = self.port
        return data


_lock = threading.Lock()
_settings: Settings | None = None


def _load_overrides(base: Settings) -> dict[str, object]:
    """Lê ``settings.json`` (se existir) mantendo apenas campos editáveis."""
    path = base.settings_file
    if not path.exists():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logging.getLogger(__name__).warning("settings.json ilegível, ignorando: %s", exc)
        return {}
    return {k: v for k, v in raw.items() if k in EDITABLE_FIELDS}


def get_settings() -> Settings:
    """Retorna a instância única de configurações (carregando na primeira chamada)."""
    global _settings
    with _lock:
        if _settings is None:
            base = Settings()
            base.data_dir.mkdir(parents=True, exist_ok=True)
            overrides = _load_overrides(base)
            _settings = Settings(**{**base.model_dump(), **overrides}) if overrides else base
            _settings.data_dir.mkdir(parents=True, exist_ok=True)
            _settings.download_dir.mkdir(parents=True, exist_ok=True)
        return _settings


def update_settings(changes: dict[str, object]) -> Settings:
    """Valida e aplica alterações vindas da interface, persistindo em ``settings.json``.

    Raises:
        ValueError: se algum campo não for editável ou o valor for inválido.
    """
    global _settings
    current = get_settings()
    invalid = set(changes) - EDITABLE_FIELDS
    if invalid:
        raise ValueError(f"Campos não editáveis: {', '.join(sorted(invalid))}")
    new = Settings(**{**current.model_dump(), **changes})  # valida tudo
    new.download_dir.mkdir(parents=True, exist_ok=True)
    persisted = _load_overrides(current)
    persisted.update({k: getattr(new, k) for k in changes})
    serializable = {k: (str(v) if isinstance(v, Path) else v) for k, v in persisted.items()}
    current.settings_file.write_text(
        json.dumps(serializable, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with _lock:
        _settings = new
    return new


def reset_settings_cache() -> None:
    """Descarta a instância em cache (usado nos testes)."""
    global _settings
    with _lock:
        _settings = None


def setup_logging(settings: Settings) -> None:
    """Configura log no console e em arquivo com rotação (5 arquivos de 2 MB)."""
    settings.log_dir.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    root = logging.getLogger()
    root.setLevel(settings.log_level.upper())
    for handler in list(root.handlers):
        if getattr(handler, "_coxinha", False):
            root.removeHandler(handler)
    file_handler = logging.handlers.RotatingFileHandler(
        settings.log_dir / "coxinha.log", maxBytes=2 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)
    file_handler._coxinha = True  # type: ignore[attr-defined]
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    console._coxinha = True  # type: ignore[attr-defined]
    root.addHandler(file_handler)
    root.addHandler(console)


def find_binary(name: str, settings: Settings | None = None) -> str | None:
    """Localiza ``ffmpeg``/``ffprobe`` no PATH ou em ``COXINHA_FFMPEG_LOCATION``."""
    settings = settings or get_settings()
    if settings.ffmpeg_location:
        loc = Path(settings.ffmpeg_location)
        candidates = [loc] if loc.is_file() and loc.stem == name else []
        folder = loc if loc.is_dir() else loc.parent
        candidates += [folder / name, folder / f"{name}.exe"]
        for cand in candidates:
            if cand.is_file():
                return str(cand)
    found = shutil.which(name)
    if found or os.name != "nt":
        return found
    # Windows: instalado pelo winget mas o PATH deste processo ainda é o antigo
    packages = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for cand in sorted(packages.glob(f"*FFmpeg*/*/bin/{name}.exe"), reverse=True):
        return str(cand)
    return None


def detect_js_runtimes() -> dict[str, dict[str, str | None]]:
    """Detecta runtimes JavaScript (deno/node/bun) usados pelo yt-dlp no YouTube."""
    found: dict[str, dict[str, str | None]] = {}
    for runtime in ("deno", "node", "bun"):
        path = shutil.which(runtime)
        if not path and runtime == "deno":
            try:  # pacote "deno" do PyPI (instalado com yt-dlp[deno])
                import deno  # type: ignore[import-not-found]

                path = deno.find_deno_bin()
            except Exception:  # noqa: BLE001
                path = None
        if path:
            found[runtime] = {"path": str(path)}
    return found


def is_docker() -> bool:
    """Indica se estamos rodando dentro de um contêiner Docker."""
    return Path("/.dockerenv").exists() or os.environ.get("COXINHA_DOCKER") == "1"
