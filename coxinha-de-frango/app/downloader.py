"""Integração com o yt-dlp e o ffmpeg.

Este módulo concentra tudo o que toca o yt-dlp (como biblioteca, nunca via
subprocess) e o ffmpeg/ffprobe:

* validação e classificação de URLs do YouTube;
* conversão das escolhas do usuário (:class:`DownloadOptions`) em opções do yt-dlp
  (:func:`build_ydl_opts`) — função pura, testável sem rede;
* análise de URLs (:func:`analyze_url`);
* execução de um download com progresso e cancelamento (:func:`run_download`);
* verificação de integridade com ffprobe;
* tradução de erros para português.

Também pode ser usado pela linha de comando::

    python -m app.downloader "https://youtu.be/ID" --qualidade 1080
"""

from __future__ import annotations

import json
import logging
import re
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal
from urllib.parse import parse_qs, urlparse

from pydantic import BaseModel, Field, field_validator, model_validator

from .config import (
    ContainerChoice,
    QualityPreset,
    Settings,
    detect_js_runtimes,
    find_binary,
    get_settings,
)

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Validação de URL
# ---------------------------------------------------------------------------

YOUTUBE_HOSTS: frozenset[str] = frozenset(
    {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "music.youtube.com",
        "youtu.be",
        "www.youtu.be",
        "youtube-nocookie.com",
        "www.youtube-nocookie.com",
    }
)

UrlKind = Literal["video", "playlist", "channel"]

_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
_FORMAT_ID_RE = re.compile(r"^[A-Za-z0-9_.-]{1,40}$")


class InvalidUrlError(ValueError):
    """URL que não é do YouTube ou está malformada."""


def validate_url(url: str) -> str:
    """Valida uma URL do YouTube e devolve a versão normalizada (com ``https://``).

    Aceita youtube.com (e subdomínios www/m/music), youtu.be e youtube-nocookie.com.

    Raises:
        InvalidUrlError: com mensagem em português se a URL não for aceita.
    """
    if not isinstance(url, str) or not url.strip():
        raise InvalidUrlError("Cole uma URL do YouTube.")
    url = url.strip()
    if any(ch.isspace() for ch in url):
        raise InvalidUrlError("A URL não pode conter espaços.")
    if "://" not in url:
        url = "https://" + url
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise InvalidUrlError("A URL deve começar com http:// ou https://.")
    host = (parsed.hostname or "").lower()
    if host not in YOUTUBE_HOSTS:
        raise InvalidUrlError("Essa URL não é do YouTube (youtube.com, youtu.be ou music.youtube.com).")
    if host.endswith("youtu.be"):
        vid = parsed.path.strip("/").split("/")[0]
        if not _VIDEO_ID_RE.match(vid):
            raise InvalidUrlError("Link youtu.be sem um ID de vídeo válido.")
    elif parsed.path in ("", "/") and not parse_qs(parsed.query).get("v") and not parse_qs(parsed.query).get("list"):
        raise InvalidUrlError("Essa URL aponta para a página inicial do YouTube, não para um vídeo, playlist ou canal.")
    return parsed._replace(scheme="https").geturl()


def classify_url(url: str) -> UrlKind:
    """Classifica uma URL (já validada) como vídeo, playlist ou canal."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    query = parse_qs(parsed.query)
    path = parsed.path
    if host.endswith("youtu.be"):
        return "video"
    if query.get("v") or path.startswith(("/shorts/", "/live/", "/embed/", "/v/")):
        return "video"
    if query.get("list") or path.startswith("/playlist"):
        return "playlist"
    return "channel"


def extract_video_id(url: str) -> str | None:
    """Extrai o ID de 11 caracteres de uma URL de vídeo, se houver."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if host.endswith("youtu.be"):
        cand = parsed.path.strip("/").split("/")[0]
    else:
        cand = (parse_qs(parsed.query).get("v") or [""])[0]
        if not cand:
            parts = [p for p in parsed.path.split("/") if p]
            if len(parts) >= 2 and parts[0] in ("shorts", "live", "embed", "v"):
                cand = parts[1]
    return cand if _VIDEO_ID_RE.match(cand or "") else None


def video_url(video_id: str) -> str:
    """URL canônica de um vídeo a partir do ID."""
    return f"https://www.youtube.com/watch?v={video_id}"


# ---------------------------------------------------------------------------
# Opções do usuário -> opções do yt-dlp
# ---------------------------------------------------------------------------


#: Máximo de trechos num mesmo download.
MAX_TRECHOS = 20


class Trecho(BaseModel):
    """Um trecho do vídeo a baixar, em segundos (início incluído, fim excluído)."""

    inicio: float = Field(ge=0)
    fim: float = Field(gt=0)

    @model_validator(mode="after")
    def _check_ordem(self) -> Trecho:
        """O fim precisa vir depois do início (pelo menos 1 s de trecho)."""
        if self.fim - self.inicio < 1:
            raise ValueError("Cada trecho precisa ter pelo menos 1 segundo (o fim deve vir depois do início).")
        return self

    def rotulo(self) -> str:
        """Ex.: ``00:01:05–00:02:10``."""
        return f"{segundos_para_hms(self.inicio)}–{segundos_para_hms(self.fim)}"


def segundos_para_hms(segundos: float) -> str:
    """Formata segundos como HH:MM:SS."""
    s = int(round(segundos))
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


class DownloadOptions(BaseModel):
    """Escolhas do usuário para um download."""

    quality: QualityPreset = "best"
    container: ContainerChoice = "auto"
    audio_format: Literal["original", "mp3", "flac"] = "original"
    video_format_id: str | None = None
    audio_format_id: str | None = None
    subtitles: bool = False
    auto_subtitles: bool = False
    subtitle_langs: list[str] = Field(default_factory=lambda: ["pt", "en"])
    subtitle_mode: Literal["embed", "file", "both"] = "embed"
    subtitle_file_format: Literal["srt", "vtt"] = "srt"
    embed_thumbnail: bool = True
    embed_metadata: bool = True
    write_info_json: bool = True
    filename_template: str | None = None
    recode_video: bool = False
    force: bool = False
    trechos: list[Trecho] = Field(default_factory=list, max_length=MAX_TRECHOS)
    trechos_modo: Literal["separados", "unico"] = "separados"
    corte_preciso: bool = False
    pasta_destino: str | None = None  # None/vazio = pasta de destino das Configurações

    @field_validator("pasta_destino")
    @classmethod
    def _check_pasta(cls, value: str | None) -> str | None:
        """Aceita vazio (usa a pasta padrão) ou um caminho absoluto."""
        value = (value or "").strip()
        if not value:
            return None
        caminho = Path(value).expanduser()
        if not caminho.is_absolute():
            raise ValueError("A pasta de destino precisa ser um caminho completo (ex.: D:\\Vídeos).")
        if caminho.exists() and not caminho.is_dir():
            raise ValueError("O destino escolhido é um arquivo, não uma pasta.")
        return str(caminho)

    @field_validator("video_format_id", "audio_format_id")
    @classmethod
    def _check_format_id(cls, value: str | None) -> str | None:
        if value in (None, ""):
            return None
        if not _FORMAT_ID_RE.match(value):
            raise ValueError("ID de formato inválido.")
        return value

    @field_validator("subtitle_langs")
    @classmethod
    def _check_langs(cls, value: list[str]) -> list[str]:
        clean = [v.strip() for v in value if v and v.strip()]
        for lang in clean:
            if not re.match(r"^[A-Za-z]{2,3}([-_][A-Za-z0-9]{2,8})*$|^all$", lang):
                raise ValueError(f"Código de idioma inválido: {lang}")
        return clean or ["pt", "en"]

    @property
    def is_audio_only(self) -> bool:
        """Verdadeiro quando o resultado final será só áudio."""
        if self.quality == "audio":
            return True
        return self.quality == "advanced" and not self.video_format_id and bool(self.audio_format_id)


#: Placeholders aceitos no template de nome de arquivo -> campo do yt-dlp.
TEMPLATE_FIELDS: dict[str, str] = {
    "canal": "%(channel,uploader,uploader_id|Canal desconhecido)s",
    "data_publicacao": "%(upload_date>%Y-%m-%d|sem-data)s",
    "ano": "%(upload_date>%Y|sem-ano)s",
    "titulo": "%(title|sem-titulo)s",
    "id": "%(id)s",
    "ext": "%(ext)s",
    "playlist": "%(playlist_title,playlist|Avulsos)s",
    "indice": "%(playlist_index|0)03d",
    "resolucao": "%(height|0)sp",
    "fps": "%(fps|0)s",
}

_PLACEHOLDER_RE = re.compile(r"\{([^{}]*)\}")


def convert_template(template: str) -> str:
    """Converte o template amigável (``{canal}/{titulo}.{ext}``) para o formato do yt-dlp.

    Garante que o caminho seja relativo, sem ``..``, e que termine com a extensão.

    Raises:
        ValueError: placeholder desconhecido ou caminho inseguro.
    """
    template = (template or "").strip().replace("\\", "/")
    if not template:
        raise ValueError("O template de nome de arquivo não pode ficar vazio.")
    if template.startswith("/") or re.match(r"^[A-Za-z]:", template):
        raise ValueError("O template deve ser um caminho relativo à pasta de destino.")
    if any(part == ".." for part in template.split("/")):
        raise ValueError("O template não pode conter '..'.")
    unknown = [name for name in _PLACEHOLDER_RE.findall(template) if name not in TEMPLATE_FIELDS]
    if unknown:
        raise ValueError(
            f"Campo desconhecido no template: {{{unknown[0]}}}. "
            f"Disponíveis: {', '.join('{' + k + '}' for k in TEMPLATE_FIELDS)}"
        )
    if "{ext}" not in template:
        template += ".{ext}"
    out: list[str] = []
    pos = 0
    for match in _PLACEHOLDER_RE.finditer(template):
        literal = template[pos : match.start()]
        if "{" in literal or "}" in literal:
            raise ValueError("Chaves { } desbalanceadas no template.")
        out.append(literal.replace("%", "%%"))
        out.append(TEMPLATE_FIELDS[match.group(1)])
        pos = match.end()
    tail = template[pos:]
    if "{" in tail or "}" in tail:
        raise ValueError("Chaves { } desbalanceadas no template.")
    out.append(tail.replace("%", "%%"))
    return "".join(out)


def build_format(options: DownloadOptions) -> tuple[str, list[str]]:
    """Devolve ``(format, format_sort)`` do yt-dlp para as escolhas do usuário."""
    q = options.quality
    if q == "best":
        return "bestvideo*+bestaudio/best", []
    if q == "compatible":
        return (
            "bv*[vcodec^=avc1]+ba[acodec^=mp4a]/b[vcodec^=avc1][acodec^=mp4a]/bv*[vcodec^=avc1]+ba/bv*+ba/b",
            ["vcodec:h264", "acodec:aac", "ext:mp4:m4a"],
        )
    if q.isdigit():
        # "res:N" prefere a maior resolução <= N (menor dimensão, funciona com vídeos verticais)
        return "bestvideo*+bestaudio/best", [f"res:{q}"]
    if q == "audio":
        return "bestaudio/best", []
    # avançado
    v, a = options.video_format_id, options.audio_format_id
    if v and a:
        return f"{v}+{a}", []
    if v or a:
        return str(v or a), []
    raise ValueError("No modo avançado escolha ao menos um formato de vídeo ou de áudio.")


def resolve_container(options: DownloadOptions) -> str | None:
    """Contêiner final do merge (``mkv``/``mp4``), ou ``None`` para áudio.

    ``auto`` usa MP4 para a predefinição compatível e MKV no resto — VP9/AV1 + Opus,
    comuns acima de 1080p, ficam em MKV sem recodificar.
    """
    if options.is_audio_only:
        return None
    if options.container != "auto":
        return options.container
    return "mp4" if options.quality == "compatible" else "mkv"


def subtitle_lang_patterns(langs: list[str]) -> list[str]:
    """Converte códigos simples (``pt``) em regex que aceitam variantes (``pt-BR``)."""
    if "all" in langs:
        return ["all", "-live_chat"]
    return [f"{re.escape(lang)}([-_].+)?" for lang in langs]


def parse_rate_limit(value: str) -> int | None:
    """Converte ``"5M"``/``"500K"`` em bytes por segundo."""
    value = (value or "").strip().upper()
    if not value:
        return None
    mult = {"K": 1024, "M": 1024**2, "G": 1024**3}.get(value[-1], 1)
    number = value[:-1] if value[-1] in "KMG" else value
    return int(float(number) * mult)


#: Tentativas imediatas ao baixar trechos (o ffmpeg desiste rápido de conexões lentas).
TENTATIVAS_TRECHOS = 4

#: Sem recodificar, o corte cai no quadro-chave anterior; no YouTube eles ficam a até ~10 s de distância.
#: Por isso cada trecho pode ter até ~10 s a mais no início (tolerância da verificação de integridade).
FOLGA_TRECHO_SEM_RECODIFICAR = 12.0

#: Opções do ffmpeg para reconectar sozinho em erros de rede (inclusive ao abrir a conexão)
#: e reaproveitar a conexão entre as buscas — essenciais para trechos no meio de vídeos longos.
FFMPEG_ARGS_RECONEXAO = ("-reconnect", "1", "-reconnect_on_network_error", "1", "-reconnect_streamed", "1",
                         "-reconnect_delay_max", "20", "-multiple_requests", "1")

#: Tamanho de cada pedido HTTP do ffmpeg nos trechos (10 MiB, o mesmo que o yt-dlp usa no YouTube).
#: Sem isso o ffmpeg pede o arquivo inteiro numa requisição só e o YouTube a limita a ~12 KB/s —
#: caso real de 21/11/2026: o áudio (itag 251) de uma live de 7 h travou um trecho de 1 h com
#: 0 bytes gravados em 9 min; com pedidos de 10 MiB, 10 min de áudio chegaram em menos de 20 s.
FFMPEG_TAMANHO_PEDIDO = 10 * 1024 * 1024

_suporte_request_size: dict[str, bool] = {}


def ffmpeg_aceita_request_size(ffmpeg_path: str | None) -> bool:
    """Diz se o ffmpeg instalado tem a opção HTTP ``-request_size`` (versões recentes; resultado em cache)."""
    exe = ffmpeg_path or "ffmpeg"
    if Path(exe).is_dir():
        exe = str(Path(exe) / "ffmpeg")
    if exe not in _suporte_request_size:
        try:
            out = subprocess.run([exe, "-hide_banner", "-h", "protocol=http"], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=15, check=False)
            _suporte_request_size[exe] = "-request_size" in (out.stdout + out.stderr)
        except (OSError, subprocess.SubprocessError):
            _suporte_request_size[exe] = False
    return _suporte_request_size[exe]


def ffmpeg_args_trechos(ffmpeg_path: str | None) -> list[str]:
    """Opções de entrada do ffmpeg nos trechos: reconexão e, se suportado, pedidos HTTP em pedaços."""
    args = list(FFMPEG_ARGS_RECONEXAO)
    if ffmpeg_aceita_request_size(ffmpeg_path):
        args += ["-request_size", str(FFMPEG_TAMANHO_PEDIDO)]
    return args

#: Sufixo do nome de arquivo de cada trecho (campos do yt-dlp para o início e o fim da seção).
TRECHO_SUFIXO = " [trecho %(section_start>%H-%M-%S)s a %(section_end>%H-%M-%S)s]"


def _extras_autocorrecao(extras: dict[str, Any] | None) -> dict[str, Any]:
    """Opções extras da autocorreção: as informadas, ou as da estratégia que funcionou por último."""
    if extras is not None:
        return dict(extras)
    from .autocorrecao import autocorrecao

    return autocorrecao.opcoes_atuais()


def build_ydl_opts(
    options: DownloadOptions,
    settings: Settings,
    *,
    progress_hook: Callable[[dict[str, Any]], None] | None = None,
    postprocessor_hook: Callable[[dict[str, Any]], None] | None = None,
    extras: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Monta o dicionário de opções do ``yt_dlp.YoutubeDL`` (função pura, sem rede).

    ``extras`` são opções da autocorreção (cliente alternativo, cookies…); se ``None``,
    usa a estratégia que funcionou por último.
    """
    fmt, fmt_sort = build_format(options)
    container = resolve_container(options)
    template = options.filename_template or settings.filename_template
    saida = convert_template(template)
    if options.trechos:
        # um arquivo por trecho: o nome ganha o intervalo, ex.: "… [trecho 00-01-05 a 00-02-10].mkv"
        saida = saida.removesuffix(".%(ext)s") + TRECHO_SUFIXO + ".%(ext)s"

    opts: dict[str, Any] = {
        "format": fmt,
        "paths": {"home": options.pasta_destino or str(settings.download_dir)},
        "outtmpl": {"default": saida},
        "windowsfilenames": True,  # nomes seguros em qualquer sistema/compartilhamento
        "trim_file_name": 180,
        "noplaylist": True,
        "continuedl": True,  # retoma arquivos .part
        "nopart": False,
        "overwrites": False,
        "socket_timeout": 30,
        "retries": 10,
        "fragment_retries": 10,
        "file_access_retries": 5,
        "concurrent_fragment_downloads": 4,
        "quiet": True,
        "no_warnings": False,
        "noprogress": True,
        "logger": YtdlLogger(),
        "progress_hooks": [progress_hook] if progress_hook else [],
        "postprocessor_hooks": [postprocessor_hook] if postprocessor_hook else [],
        "postprocessors": [],
    }
    if fmt_sort:
        opts["format_sort"] = fmt_sort
    if container:
        opts["merge_output_format"] = container
    if options.trechos:
        # trechos não contam como “vídeo baixado” no archive (o vídeo inteiro ainda pode ser baixado)
        from yt_dlp.utils import download_range_func

        opts["download_ranges"] = download_range_func(None, [(t.inicio, t.fim) for t in options.trechos])
        opts["force_keyframes_at_cuts"] = options.corte_preciso
        opts["external_downloader_args"] = {
            "ffmpeg_i": ffmpeg_args_trechos(settings.ffmpeg_location or find_binary("ffmpeg", settings))
        }
    elif options.force:
        opts["overwrites"] = True  # baixar de novo substitui o arquivo existente (sem retomar .part)
    else:
        opts["download_archive"] = str(settings.archive_path)
    rate = parse_rate_limit(settings.rate_limit)
    if rate:
        opts["ratelimit"] = rate
    if settings.use_cookies and settings.cookies_path.exists():
        opts["cookiefile"] = str(settings.cookies_path)
    if settings.proxy:
        opts["proxy"] = settings.proxy
    runtimes = detect_js_runtimes()
    if runtimes:
        opts["js_runtimes"] = runtimes
    ffmpeg_path = settings.ffmpeg_location or find_binary("ffmpeg", settings)
    if ffmpeg_path:
        opts["ffmpeg_location"] = ffmpeg_path
    opts.update(_extras_autocorrecao(extras))

    pps: list[dict[str, Any]] = opts["postprocessors"]

    # Legendas
    if options.subtitles or options.auto_subtitles:
        opts["writesubtitles"] = options.subtitles
        opts["writeautomaticsub"] = options.auto_subtitles
        opts["subtitleslangs"] = subtitle_lang_patterns(options.subtitle_langs)
        opts["subtitlesformat"] = "vtt/srt/best"
        mode = "file" if options.is_audio_only else options.subtitle_mode
        if mode in ("file", "both") and options.subtitle_file_format == "srt":
            pps.append({"key": "FFmpegSubtitlesConvertor", "format": "srt", "when": "before_dl"})
    # Miniatura
    if options.embed_thumbnail:
        opts["writethumbnail"] = True
        pps.append({"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"})
    # Info JSON
    if options.write_info_json:
        opts["writeinfojson"] = True
        opts["clean_infojson"] = True
    # Áudio
    if options.is_audio_only:
        codec = {"original": "best", "mp3": "mp3", "flac": "flac"}[options.audio_format]
        pp: dict[str, Any] = {"key": "FFmpegExtractAudio", "preferredcodec": codec, "nopostoverwrites": False}
        if codec == "mp3":
            pp["preferredquality"] = "320"
        pps.append(pp)
    # Recodificação (somente se o usuário pedir)
    if options.recode_video and not options.is_audio_only:
        pps.append({"key": "FFmpegVideoConvertor", "preferedformat": "mp4"})
    # Embutir legendas
    if (options.subtitles or options.auto_subtitles) and not options.is_audio_only:
        if options.subtitle_mode in ("embed", "both"):
            pps.append(
                {"key": "FFmpegEmbedSubtitle", "already_have_subtitle": options.subtitle_mode == "both"}
            )
    # Metadados e capítulos
    if options.embed_metadata:
        pps.append(
            {"key": "FFmpegMetadata", "add_chapters": True, "add_metadata": True, "add_infojson": "if_exists"}
        )
    # Capa (por último, como recomenda o yt-dlp)
    if options.embed_thumbnail:
        pps.append({"key": "EmbedThumbnail", "already_have_thumbnail": False})
    return opts


# ---------------------------------------------------------------------------
# Compatibilidade
# ---------------------------------------------------------------------------


def compat_warnings(vcodec: str | None, acodec: str | None, dynamic_range: str | None, container: str | None) -> list[str]:
    """Avisos sobre formatos que podem não tocar em players comuns."""
    warnings: list[str] = []
    v = (vcodec or "").lower()
    a = (acodec or "").lower()
    if v.startswith("av01"):
        warnings.append("AV1: pode não tocar em TVs, celulares e computadores mais antigos (sem decodificação AV1).")
    elif v.startswith(("vp09", "vp9")):
        warnings.append("VP9: não toca em alguns aparelhos Apple antigos e em TVs/players mais simples.")
    if dynamic_range and dynamic_range.upper() not in ("SDR", ""):
        warnings.append(f"{dynamic_range}: em telas sem HDR as cores podem parecer lavadas.")
    if container == "mkv":
        warnings.append("MKV: ótimo para arquivo, mas iPhone/iPad e alguns navegadores não abrem direto.")
    if container == "mp4" and a.startswith("opus"):
        warnings.append("Opus dentro de MP4: alguns players antigos não reproduzem o áudio.")
    return warnings


# ---------------------------------------------------------------------------
# Logs, erros
# ---------------------------------------------------------------------------


class YtdlLogger:
    """Encaminha as mensagens do yt-dlp para o logging do Python."""

    def __init__(self) -> None:
        self._log = logging.getLogger("yt_dlp")

    def debug(self, msg: str) -> None:
        self._log.debug(msg)

    def info(self, msg: str) -> None:
        self._log.debug(msg)

    def warning(self, msg: str) -> None:
        self._log.warning(msg)

    def error(self, msg: str) -> None:
        self._log.error(msg)


class DownloadCancelled(Exception):
    """Levantada dentro dos hooks quando o usuário cancela ou pausa."""


class IntegrityError(Exception):
    """O arquivo baixado não passou na verificação do ffprobe."""


#: (trecho da mensagem em minúsculas, mensagem em português, pode tentar de novo?)
_ERROR_MAP: list[tuple[tuple[str, ...], str, bool]] = [
    (("not available in your country", "blocked it in your country", "geo restrict", "not made this video available in your country"),
     "Vídeo indisponível na sua região.", False),
    (("confirm your age", "age-restricted", "age restricted", "inappropriate for some users"),
     "Este vídeo tem restrição de idade e exige login: configure seus cookies.", False),
    (("not a bot", "sign in to confirm"),
     "O YouTube pediu login/verificação anti-robô: configure seus cookies ou atualize o yt-dlp.", False),
    (("private video", "this video is private"),
     "Vídeo privado: configure os cookies de uma conta que tenha acesso.", False),
    (("members-only", "join this channel", "members only"),
     "Conteúdo exclusivo para membros do canal: configure os cookies de uma conta membro.", False),
    (("premieres in", "this live event will begin", "will begin in", "is upcoming"),
     "Esta estreia/transmissão ao vivo ainda não começou.", False),
    (("video unavailable", "video is unavailable", "this video has been removed", "account associated with this video has been terminated", "does not exist"),
     "Vídeo indisponível (removido, privado ou inexistente).", False),
    (("requested format is not available", "requested format not available"),
     "O formato solicitado não está disponível para este vídeo.", False),
    (("ffmpeg is not installed", "ffmpeg not found", "ffprobe and ffmpeg not found", "ffprobe not found"),
     "ffmpeg não encontrado. Instale o ffmpeg (veja o README) e reinicie a Coxinha.", False),
    (("no space left", "errno 28", "disk full"),
     "Sem espaço em disco na pasta de destino.", False),
    (("permission denied", "errno 13", "access is denied"),
     "Sem permissão para gravar na pasta de destino.", False),
    (("ffmpeg exited with code", "error number -138"),
     "O servidor de vídeo do YouTube demorou a responder ao ffmpeg (conexão lenta). Vou tentar de novo.", True),
    (("http error 429", "too many requests"),
     "O YouTube limitou as requisições (erro 429). Aguarde um pouco ou use cookies.", True),
    (("http error 403", "forbidden"),
     "Acesso negado pelo YouTube (403). Tente atualizar o yt-dlp nas Configurações.", True),
    (("timed out", "timeout", "connection reset", "connection aborted", "connection refused", "getaddrinfo",
      "name resolution", "network is unreachable", "incompleteread", "remote end closed", "unable to download",
      "temporary failure", "ssl", "http error 5", "errno 11001", "errno 10054", "errno 104"),
     "Erro de rede ao falar com o YouTube.", True),
]

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def translate_error(error: BaseException | str) -> tuple[str, bool]:
    """Traduz um erro do yt-dlp/ffmpeg para ``(mensagem em português, é_temporário)``."""
    raw = _ANSI_RE.sub("", str(error)).strip()
    low = raw.lower()
    for needles, message, retryable in _ERROR_MAP:
        if any(n in low for n in needles):
            return message, retryable
    detail = raw.removeprefix("ERROR:").strip()
    return f"Erro inesperado: {detail[:300]}" if detail else "Erro inesperado.", False


# ---------------------------------------------------------------------------
# ffmpeg / ffprobe
# ---------------------------------------------------------------------------

FFMPEG_INSTRUCTIONS = (
    "ffmpeg não encontrado! Ele é necessário para juntar vídeo+áudio (4K/8K), converter áudio "
    "e embutir metadados.\n"
    "  • Windows: winget install Gyan.FFmpeg   (ou baixe em https://www.gyan.dev/ffmpeg/builds/)\n"
    "  • macOS:   brew install ffmpeg\n"
    "  • Linux:   sudo apt install ffmpeg   (ou dnf/pacman)\n"
    "Depois reinicie a Coxinha. Se instalou em outra pasta, defina COXINHA_FFMPEG_LOCATION."
)


def ffmpeg_status(settings: Settings | None = None) -> dict[str, Any]:
    """Informa se ffmpeg/ffprobe estão disponíveis e suas versões."""
    settings = settings or get_settings()
    status: dict[str, Any] = {}
    for name in ("ffmpeg", "ffprobe"):
        path = find_binary(name, settings)
        version = None
        if path:
            try:
                out = subprocess.run([path, "-version"], capture_output=True, text=True, timeout=10, check=False)
                first = (out.stdout or "").splitlines()[:1]
                version = first[0].split(" version ")[1].split(" ")[0] if first and " version " in first[0] else None
            except (OSError, subprocess.SubprocessError, IndexError):
                version = None
        status[name] = {"path": path, "version": version}
    status["ok"] = bool(status["ffmpeg"]["path"] and status["ffprobe"]["path"])
    return status


def probe_file(path: Path, settings: Settings | None = None) -> dict[str, Any] | None:
    """Roda o ffprobe no arquivo e devolve o JSON (ou ``None`` se o ffprobe faltar).

    Raises:
        IntegrityError: se o ffprobe não conseguir ler o arquivo.
    """
    ffprobe = find_binary("ffprobe", settings)
    if not ffprobe:
        return None
    try:
        result = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries",
             "format=duration,size:stream=codec_type,codec_name,width,height",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=120, check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise IntegrityError(f"Não foi possível executar o ffprobe: {exc}") from exc
    if result.returncode != 0:
        raise IntegrityError(f"O ffprobe não conseguiu abrir o arquivo: {result.stderr.strip()[:200]}")
    try:
        return json.loads(result.stdout or "{}")
    except json.JSONDecodeError as exc:
        raise IntegrityError("Resposta inválida do ffprobe.") from exc


def verify_integrity(path: Path, expected_duration: float | None, settings: Settings | None = None,
                     tolerancia: float | None = None) -> str:
    """Confere que o arquivo abre e tem a duração esperada.

    Returns:
        ``"ok"`` ou ``"nao_verificado"`` (ffprobe ausente / duração desconhecida).

    Raises:
        IntegrityError: arquivo ilegível, sem streams ou com duração muito diferente.
    """
    if not path.exists():
        raise IntegrityError("O arquivo final não foi encontrado no disco.")
    data = probe_file(path, settings)
    if data is None:
        return "nao_verificado"
    streams = data.get("streams") or []
    if not any(s.get("codec_type") in ("video", "audio") for s in streams):
        raise IntegrityError("O arquivo não contém faixas de vídeo nem de áudio.")
    if not expected_duration:
        return "ok"
    try:
        actual = float((data.get("format") or {}).get("duration") or 0)
    except (TypeError, ValueError):
        actual = 0.0
    if actual <= 0:
        return "nao_verificado"
    tolerance = tolerancia if tolerancia is not None else max(3.0, expected_duration * 0.02)
    if abs(actual - expected_duration) > tolerance:
        raise IntegrityError(
            f"Duração inesperada: o arquivo tem {actual:.0f}s, mas o vídeo tem {expected_duration:.0f}s."
        )
    # A duração do cabeçalho (MKV/MP4) não revela arquivo truncado: confere o último pacote real.
    last = last_packet_time(path, settings)
    if last is not None and last < expected_duration - tolerance:
        raise IntegrityError(
            f"Arquivo incompleto: os dados terminam em {last:.0f}s, mas o vídeo tem {expected_duration:.0f}s."
        )
    return "ok"


def last_packet_time(path: Path, settings: Settings | None = None) -> float | None:
    """Maior timestamp entre os últimos pacotes do arquivo (busca direto no final).

    Returns:
        Segundos, ou ``None`` se o ffprobe faltar ou não conseguir ler.
    """
    ffprobe = find_binary("ffprobe", settings)
    if not ffprobe:
        return None
    try:
        result = subprocess.run(
            [ffprobe, "-v", "error", "-read_intervals", "99999999%",
             "-show_entries", "packet=pts_time", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, timeout=120, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    times = []
    for line in (result.stdout or "").splitlines():
        try:
            times.append(float(line.strip().strip(",")))
        except ValueError:
            continue
    return max(times) if times else None


# ---------------------------------------------------------------------------
# Análise de URL
# ---------------------------------------------------------------------------


def _base_info_opts(settings: Settings, extras: dict[str, Any] | None = None) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "logger": YtdlLogger(),
        "format": "bestvideo*+bestaudio/best",
    }
    if settings.use_cookies and settings.cookies_path.exists():
        opts["cookiefile"] = str(settings.cookies_path)
    runtimes = detect_js_runtimes()
    if runtimes:
        opts["js_runtimes"] = runtimes
    if settings.proxy:
        opts["proxy"] = settings.proxy
    opts.update(_extras_autocorrecao(extras))
    return opts


def _format_date(value: str | None) -> str | None:
    if value and len(value) == 8 and value.isdigit():
        return f"{value[:4]}-{value[4:6]}-{value[6:]}"
    return value


def _thumb(video_id: str | None, info: dict[str, Any] | None = None) -> str | None:
    if info and info.get("thumbnail"):
        return str(info["thumbnail"])
    return f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg" if video_id else None


def summarize_format(f: dict[str, Any]) -> dict[str, Any] | None:
    """Resumo de um formato para a tabela do modo avançado (ignora storyboards)."""
    vcodec = f.get("vcodec") or "none"
    acodec = f.get("acodec") or "none"
    if vcodec == "none" and acodec == "none":
        return None
    if f.get("ext") == "mhtml":
        return None
    kind = "both" if vcodec != "none" and acodec != "none" else ("video" if vcodec != "none" else "audio")
    return {
        "format_id": f.get("format_id"),
        "ext": f.get("ext"),
        "kind": kind,
        "width": f.get("width"),
        "height": f.get("height"),
        "resolution": f.get("resolution") or (f"{f.get('width')}x{f.get('height')}" if f.get("height") else "áudio"),
        "fps": f.get("fps"),
        "vcodec": None if vcodec == "none" else vcodec,
        "acodec": None if acodec == "none" else acodec,
        "dynamic_range": f.get("dynamic_range"),
        "filesize": f.get("filesize") or f.get("filesize_approx"),
        "tbr": f.get("tbr"),
        "abr": f.get("abr"),
        "asr": f.get("asr"),
        "audio_channels": f.get("audio_channels"),
        "language": f.get("language"),
        "note": f.get("format_note"),
        "protocol": f.get("protocol"),
    }


def _flatten_entries(ydl: Any, info: dict[str, Any], depth: int = 0) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for entry in info.get("entries") or []:
        if not entry:
            continue
        is_tab = entry.get("_type") in ("url", "playlist") and (
            entry.get("ie_key") == "YoutubeTab" or entry.get("_type") == "playlist"
        )
        if is_tab and depth < 2:
            sub = entry if entry.get("entries") is not None else ydl.extract_info(entry["url"], download=False)
            items.extend(_flatten_entries(ydl, sub or {}, depth + 1))
            continue
        vid = entry.get("id")
        if not vid or not _VIDEO_ID_RE.match(str(vid)):
            continue
        items.append(
            {
                "id": vid,
                "title": entry.get("title") or vid,
                "url": video_url(vid),
                "duration": entry.get("duration"),
                "channel": entry.get("channel") or entry.get("uploader") or info.get("channel") or info.get("uploader"),
                "thumbnail": _thumb(vid),
                "live_status": entry.get("live_status"),
                "upload_date": _format_date(entry.get("upload_date")),
            }
        )
    # remove duplicados (um vídeo pode aparecer em mais de uma aba)
    seen: set[str] = set()
    unique = []
    for item in items:
        if item["id"] not in seen:
            seen.add(item["id"])
            unique.append(item)
    return unique


def list_entries(url: str, settings: Settings | None = None, limit: int | None = None,
                 extras: dict[str, Any] | None = None) -> dict[str, Any]:
    """Lista (de forma rápida, sem formatos) os vídeos de uma playlist ou canal."""
    import yt_dlp

    settings = settings or get_settings()
    opts = _base_info_opts(settings, extras)
    opts.update({"extract_flat": "in_playlist", "noplaylist": False})
    if limit:
        opts["playlistend"] = limit
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        if not info:
            raise RuntimeError("O YouTube não retornou informações para esta URL.")
        if info.get("_type") not in ("playlist", "multi_video"):
            vid = info.get("id")
            return {"kind": "video", "title": info.get("title"), "channel": info.get("channel"),
                    "entries": [{"id": vid, "title": info.get("title"), "url": video_url(vid),
                                 "duration": info.get("duration"), "thumbnail": _thumb(vid)}]}
        entries = _flatten_entries(ydl, info)
    return {
        "kind": "playlist",
        "id": info.get("id"),
        "title": info.get("title"),
        "channel": info.get("channel") or info.get("uploader"),
        "thumbnail": (info.get("thumbnails") or [{}])[-1].get("url") if info.get("thumbnails") else None,
        "entries": entries[:limit] if limit else entries,
    }


def analyze_url(url: str, settings: Settings | None = None, *, as_playlist: bool = False,
                extras: dict[str, Any] | None = None) -> dict[str, Any]:
    """Analisa uma URL e devolve os metadados para a interface.

    Para vídeo: título, canal, duração, data, miniatura, formatos e o melhor formato
    previsto (com avisos de compatibilidade). Para playlist/canal: lista de itens.
    """
    import yt_dlp

    settings = settings or get_settings()
    url = validate_url(url)
    kind = classify_url(url)
    query = parse_qs(urlparse(url).query)
    if kind != "video" or as_playlist:
        if as_playlist and query.get("list"):
            url = f"https://www.youtube.com/playlist?list={query['list'][0]}"
        result = list_entries(url, settings, extras=extras)
        result["kind"] = "channel" if kind == "channel" else result["kind"]
        result["url"] = url
        return result

    opts = _base_info_opts(settings, extras)
    opts["noplaylist"] = True
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    if not info:
        raise RuntimeError("O YouTube não retornou informações para este vídeo.")
    formats = [s for f in info.get("formats") or [] if (s := summarize_format(f))]
    formats.sort(key=lambda f: (f["kind"] != "audio", f["height"] or 0, f["fps"] or 0, f["tbr"] or 0), reverse=True)
    requested = info.get("requested_formats") or ([info] if info.get("format_id") else [])
    best_v = next((f for f in requested if (f.get("vcodec") or "none") != "none"), None)
    best_a = next((f for f in requested if (f.get("acodec") or "none") != "none"), None)
    best = None
    if best_v or best_a:
        size = sum((f.get("filesize") or f.get("filesize_approx") or 0) for f in requested) or None
        best = {
            "format_id": info.get("format_id"),
            "resolution": best_v.get("resolution") if best_v else "áudio",
            "height": best_v.get("height") if best_v else None,
            "fps": best_v.get("fps") if best_v else None,
            "vcodec": best_v.get("vcodec") if best_v else None,
            "acodec": best_a.get("acodec") if best_a else None,
            "dynamic_range": best_v.get("dynamic_range") if best_v else None,
            "filesize": size,
            "warnings": compat_warnings(
                best_v.get("vcodec") if best_v else None,
                best_a.get("acodec") if best_a else None,
                best_v.get("dynamic_range") if best_v else None,
                "mkv",
            ),
        }
    return {
        "kind": "video",
        "url": url,
        "id": info.get("id"),
        "title": info.get("title"),
        "channel": info.get("channel") or info.get("uploader"),
        "channel_url": info.get("channel_url"),
        "duration": info.get("duration"),
        "upload_date": _format_date(info.get("upload_date")),
        "thumbnail": _thumb(info.get("id"), info),
        "description": (info.get("description") or "")[:1000],
        "view_count": info.get("view_count"),
        "live_status": info.get("live_status"),
        "has_playlist": bool(query.get("list")),
        "subtitles": sorted((info.get("subtitles") or {}).keys()),
        "automatic_captions_count": len(info.get("automatic_captions") or {}),
        "chapters": len(info.get("chapters") or []),
        "formats": formats,
        "best": best,
    }


# ---------------------------------------------------------------------------
# Download
# ---------------------------------------------------------------------------

PP_NAMES: dict[str, str] = {
    "Merger": "Juntando vídeo e áudio",
    "FFmpegMerger": "Juntando vídeo e áudio",
    "FFmpegExtractAudio": "Extraindo/convertendo áudio",
    "FFmpegVideoConvertor": "Recodificando vídeo",
    "FFmpegVideoRemuxer": "Trocando contêiner",
    "FFmpegEmbedSubtitle": "Embutindo legendas",
    "FFmpegMetadata": "Gravando metadados e capítulos",
    "EmbedThumbnail": "Embutindo capa",
    "FFmpegThumbnailsConvertor": "Convertendo miniatura",
    "FFmpegSubtitlesConvertor": "Convertendo legendas",
    "FFmpegFixupM3u8": "Corrigindo arquivo",
    "FFmpegFixupM4a": "Corrigindo arquivo",
    "FFmpegFixupStretched": "Corrigindo arquivo",
    "FFmpegFixupDuplicateMoov": "Corrigindo arquivo",
    "FFmpegFixupTimestamp": "Corrigindo arquivo",
    "MoveFiles": "Movendo arquivo",
}
# O yt-dlp reporta os nomes sem o prefixo "FFmpeg" (ex.: "EmbedSubtitle").
PP_NAMES.update({k.removeprefix("FFmpeg"): v for k, v in list(PP_NAMES.items()) if k.startswith("FFmpeg")})

Reporter = Callable[[dict[str, Any]], None]


@dataclass
class JobContext:
    """Estado compartilhado entre a fila e a thread que executa o download."""

    job_id: int
    url: str
    options: DownloadOptions
    video_id: str | None = None
    report: Reporter = lambda data: None
    cancel_event: threading.Event = field(default_factory=threading.Event)


@dataclass
class DownloadResult:
    """Resultado de um download concluído (ou ignorado por já estar no arquivo)."""

    skipped: bool
    filepath: Path | None = None
    info: dict[str, Any] = field(default_factory=dict)
    integrity: str = "nao_verificado"
    arquivos: list[Path] = field(default_factory=list)  # todos os arquivos gerados (trechos)


class _ProgressTracker:
    """Converte os eventos do yt-dlp em progresso agregado (vídeo + áudio)."""

    def __init__(self, ctx: JobContext) -> None:
        self.ctx = ctx
        self.finished: dict[str, int] = {}
        self.last_emit = 0.0
        self.download_done = False
        self.trechos_prontos = 0
        # trechos: preenchidos por inicio_do_trecho e lidos pelo _MonitorTrechos (outra thread)
        self.lock = threading.Lock()
        self.parte: Path | None = None
        self.estimado = 0
        self.faixa: tuple[Any, Any] = (None, None)

    def hook(self, d: dict[str, Any]) -> None:
        if self.ctx.cancel_event.is_set():
            raise DownloadCancelled()
        status = d.get("status")
        info = d.get("info_dict") or {}
        filename = d.get("filename") or ""
        if self.ctx.options.trechos:
            self._hook_trechos(d, info)
            return
        if status == "finished":
            parts = info.get("requested_formats") or [info]
            self.download_done = len(self.finished) + 1 >= len(parts)
            self.finished[filename] = int(d.get("total_bytes") or d.get("downloaded_bytes") or 0)
            return
        if status != "downloading":
            return
        now = time.monotonic()
        if now - self.last_emit < 0.4:
            return
        self.last_emit = now
        parts = info.get("requested_formats") or [info]
        expected = [int(f.get("filesize") or f.get("filesize_approx") or 0) for f in parts]
        current_id = info.get("format_id")
        idx = next((i for i, f in enumerate(parts) if f.get("format_id") == current_id), len(self.finished))
        downloaded = int(d.get("downloaded_bytes") or 0)
        part_total = int(d.get("total_bytes") or d.get("total_bytes_estimate") or 0)
        if part_total:
            expected[min(idx, len(expected) - 1)] = part_total
        done_before = sum(self.finished.values())
        total = sum(expected) if all(expected) else 0
        if total:
            percent = min(99.9, 100.0 * (done_before + downloaded) / max(total, 1))
        else:
            percent = 100.0 * downloaded / part_total if part_total else 0.0
        kind = "vídeo" if (parts[min(idx, len(parts) - 1)].get("vcodec") or "none") != "none" else "áudio"
        self.ctx.report(
            {
                "status": "baixando",
                "progress": round(percent, 1),
                "speed": d.get("speed"),
                "eta": d.get("eta"),
                "downloaded_bytes": done_before + downloaded,
                "total_bytes": total or part_total or None,
                "stage": f"Baixando {kind}" + (f" ({idx + 1}/{len(parts)})" if len(parts) > 1 else ""),
            }
        )

    def _hook_trechos(self, d: dict[str, Any], info: dict[str, Any]) -> None:
        """Progresso de downloads por trechos: o yt-dlp baixa cada trecho com o ffmpeg."""
        total = len(self.ctx.options.trechos)
        inicio, fim = info.get("section_start"), info.get("section_end")
        faixa = f" ({segundos_para_hms(inicio)}–{segundos_para_hms(fim)})" if inicio is not None and fim else ""
        if d.get("status") == "finished":
            self.trechos_prontos += 1
            self.download_done = self.trechos_prontos >= total
        atual = min(self.trechos_prontos + (0 if d.get("status") == "finished" else 1), total)
        self.ctx.report({
            "status": "baixando",
            "progress": round(100.0 * self.trechos_prontos / total, 1),
            "stage": f"Baixando trecho {max(atual, 1)}/{total}{faixa}",
            "downloaded_bytes": d.get("downloaded_bytes"),
            "speed": d.get("speed"),
            "eta": None,
        })

    def inicio_do_trecho(self, info: dict[str, Any]) -> None:
        """Chamado antes de o ffmpeg baixar cada trecho: guarda o arquivo .part e o tamanho estimado."""
        nome = info.get("_filename") or info.get("filepath")
        formatos = info.get("requested_formats") or [info]
        cheio = sum(int(f.get("filesize") or f.get("filesize_approx") or 0) for f in formatos)
        duracao = float(info.get("duration") or 0)
        inicio, fim = info.get("section_start"), info.get("section_end")
        estimado = 0
        if cheio and duracao and fim is not None:
            estimado = int(cheio * max(0.0, float(fim) - float(inicio or 0)) / duracao)
        with self.lock:
            self.parte = Path(f"{nome}.part") if nome else None
            self.estimado = estimado
            self.faixa = (inicio, fim)

    def pp_hook(self, d: dict[str, Any]) -> None:
        if self.ctx.cancel_event.is_set():
            raise DownloadCancelled()
        name = d.get("postprocessor") or ""
        if name.startswith(("_AntesDoTrec", "_ServidorDeMid")):  # etapas internas: não aparecem na tela
            return
        before_dl = not self.download_done and name in (
            "ThumbnailsConvertor", "SubtitlesConvertor", "FFmpegThumbnailsConvertor", "FFmpegSubtitlesConvertor"
        )
        if before_dl:
            # pós-processadores "before_dl": rodam antes de o download começar
            stage = PP_NAMES.get(name, name) if d.get("status") == "started" else "Conectando ao servidor do YouTube…"
            self.ctx.report({"status": "baixando", "stage": stage})
            return
        if d.get("status") == "started":
            self.ctx.report(
                {"status": "processando", "progress": 100.0, "stage": PP_NAMES.get(name, f"Processando ({name})"),
                 "speed": None, "eta": None}
            )


#: Processos do ffmpeg abertos pelo yt-dlp, por thread de download (para cancelar trechos).
_FFMPEG_POR_THREAD: dict[int, subprocess.Popen[Any]] = {}


def _registrar_processos_ffmpeg() -> None:
    """Faz o yt-dlp registrar o ffmpeg que ele abre para baixar trechos.

    O yt-dlp espera o ffmpeg terminar sem chamar nenhum gancho de progresso; sem o registro,
    “Cancelar”/“Pausar” não conseguiriam interromper um trecho em andamento. Reaplicado depois
    de o yt-dlp ser recarregado pela autocorreção (o módulo novo vem sem o registro).
    """
    from yt_dlp.downloader import external

    if getattr(external.Popen, "_coxinha", False):
        return
    original = external.Popen

    class _PopenRegistrado(original):  # type: ignore[misc, valid-type]
        _coxinha = True

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, **kwargs)
            _FFMPEG_POR_THREAD[threading.get_ident()] = self

    external.Popen = _PopenRegistrado


def encerrar_ffmpegs() -> int:
    """Encerra os ffmpeg de trechos ainda abertos (ao reiniciar/desligar a Coxinha).

    Sem isso o ffmpeg sobrevive ao servidor como processo órfão e continua gravando o mesmo
    ``.part`` que a instância nova vai retomar — dois processos no mesmo arquivo o corrompem
    (caso real de 21/11/2026).

    Returns:
        Quantos processos foram encerrados.
    """
    encerrados = 0
    for proc in list(_FFMPEG_POR_THREAD.values()):
        try:
            if proc.poll() is None:
                proc.kill()
                encerrados += 1
        except OSError:
            continue
    _FFMPEG_POR_THREAD.clear()
    return encerrados


class _MonitorTrechos(threading.Thread):
    """Mostra o progresso real dos trechos (o ffmpeg não avisa nada) e atende ao cancelamento.

    A cada segundo lê o tamanho do arquivo ``.part`` que o ffmpeg está gravando e calcula
    velocidade, porcentagem estimada (pelo tamanho proporcional à duração do trecho) e tempo
    restante. Se a tarefa for cancelada/pausada, encerra o ffmpeg daquela download.
    """

    INTERVALO = 1.0

    def __init__(self, ctx: JobContext, tracker: _ProgressTracker, thread_download: int) -> None:
        super().__init__(name=f"coxinha-monitor-trechos-{ctx.job_id}", daemon=True)
        self.ctx, self.tracker, self.thread_download = ctx, tracker, thread_download
        self.parar = threading.Event()

    def run(self) -> None:
        anterior: tuple[Path | None, int, float] = (None, 0, time.monotonic())
        velocidade: float | None = None
        while not self.parar.wait(self.INTERVALO):
            if self.ctx.cancel_event.is_set():
                proc = _FFMPEG_POR_THREAD.get(self.thread_download)
                if proc is not None and proc.poll() is None:
                    proc.kill()
                continue
            with self.tracker.lock:
                parte, estimado, (inicio, fim) = self.tracker.parte, self.tracker.estimado, self.tracker.faixa
            if parte is None:
                continue
            try:
                tamanho = parte.stat().st_size
            except OSError:
                continue
            agora = time.monotonic()
            if parte == anterior[0] and agora > anterior[2]:
                instantanea = max(0, tamanho - anterior[1]) / (agora - anterior[2])
                velocidade = instantanea if velocidade is None else 0.7 * velocidade + 0.3 * instantanea
            anterior = (parte, tamanho, agora)
            total = len(self.ctx.options.trechos)
            prontos = self.tracker.trechos_prontos
            fracao = min(0.99, tamanho / estimado) if estimado else 0.0
            faixa = f" ({segundos_para_hms(inicio)}–{segundos_para_hms(fim)})" if fim else ""
            eta = (estimado - tamanho) / velocidade if estimado and velocidade and estimado > tamanho else None
            self.ctx.report({
                "status": "baixando",
                "progress": round(min(99.0, 100.0 * (prontos + fracao) / total), 1),
                "stage": f"Baixando trecho {min(prontos + 1, total)}/{total}{faixa}"
                         + ("" if estimado else " — tamanho desconhecido"),
                "downloaded_bytes": tamanho,
                "total_bytes": estimado or None,
                "speed": velocidade,
                "eta": eta,
            })


def _pp_antes_do_trecho(tracker: _ProgressTracker) -> Any:
    """Pós-processador “before_dl” que avisa o tracker qual arquivo o ffmpeg vai gravar."""
    from yt_dlp.postprocessor.common import PostProcessor

    class _AntesDoTrecho(PostProcessor):  # type: ignore[misc]
        def run(self, info: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
            tracker.inicio_do_trecho(info)
            return [], info

    return _AntesDoTrecho()


#: Servidor de mídia (host googlevideo) → (alcançável?, quando foi testado). Evita testar a cada formato.
_ALCANCE_SERVIDOR: dict[tuple[str, str | None], tuple[bool, float]] = {}
ALCANCE_VALIDADE = 10 * 60  # segundos


def servidor_alcancavel(host: str, origem: str | None = None, timeout: float = 4.0) -> bool:
    """Testa (TCP na porta 443) se um servidor de mídia do YouTube responde, pela rota em uso.

    ``origem`` é o ``source_address`` da autocorreção: ``0.0.0.0`` testa só IPv4, ``::`` só IPv6.
    """
    import socket

    chave = (host, origem)
    salvo = _ALCANCE_SERVIDOR.get(chave)
    if salvo and time.time() - salvo[1] < ALCANCE_VALIDADE:
        return salvo[0]
    familia = {"0.0.0.0": socket.AF_INET, "::": socket.AF_INET6}.get(origem or "", socket.AF_UNSPEC)
    ok = False
    try:
        enderecos = socket.getaddrinfo(host, 443, familia, socket.SOCK_STREAM)
    except OSError:
        enderecos = []
    for fam, tipo, proto, _nome, endereco in enderecos[:3]:
        try:
            with socket.socket(fam, tipo, proto) as s:
                s.settimeout(timeout)
                s.connect(endereco)
            ok = True
            break
        except OSError:
            continue
    _ALCANCE_SERVIDOR[chave] = (ok, time.time())
    return ok


def servidores_alternativos(url: str) -> list[str]:
    """Hosts alternativos de um link do googlevideo (parâmetro ``mn``), sem o próprio host do link."""
    partes = urlparse(url)
    host = partes.hostname or ""
    if not host.endswith(".googlevideo.com"):
        return []
    q = parse_qs(partes.query)
    fvip = (q.get("fvip") or ["1"])[0]
    nos = [n for n in (q.get("mn") or [""])[0].split(",") if n]
    candidatos = [f"rr{fvip}---{n}.googlevideo.com" for n in nos]
    return [h for h in candidatos if h != host]


def escolher_servidor(url: str, origem: str | None = None) -> str:
    """Se o servidor de mídia do link não responde, troca pelo primeiro alternativo que responde.

    Caso real (21/11/2026): com a rota IPv4 pela VPN, o YouTube indicou um servidor que não aceita
    conexões por esse caminho; o download ficava em “Iniciando” para sempre. O mesmo link no servidor
    alternativo do parâmetro ``mn`` baixou 1 MB em 0,6 s.
    """
    partes = urlparse(url)
    host = partes.hostname or ""
    if not host.endswith(".googlevideo.com") or servidor_alcancavel(host, origem):
        return url
    for alternativo in servidores_alternativos(url):
        if servidor_alcancavel(alternativo, origem):
            log.info("Servidor de mídia %s não responde; usando %s.", host, alternativo)
            return partes._replace(netloc=alternativo).geturl()
    return url


def _pp_servidor_de_midia(origem: str | None) -> Any:
    """Pós-processador “before_dl” que troca servidores de mídia que não respondem (:func:`escolher_servidor`)."""
    from yt_dlp.postprocessor.common import PostProcessor

    class _ServidorDeMidia(PostProcessor):  # type: ignore[misc]
        def run(self, info: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
            for f in [info, *(info.get("requested_formats") or [])]:
                for campo in ("url", "fragment_base_url"):
                    if isinstance(f.get(campo), str):
                        f[campo] = escolher_servidor(f[campo], origem)
            return [], info

    return _ServidorDeMidia()


def _final_path(info: dict[str, Any]) -> Path | None:
    for dl in reversed(info.get("requested_downloads") or []):
        if dl.get("filepath"):
            return Path(dl["filepath"])
    if info.get("filepath"):
        return Path(info["filepath"])
    return None


def juntar_trechos(arquivos: list[Path], destino: Path, settings: Settings | None = None) -> Path:
    """Junta os arquivos dos trechos num único arquivo, sem recodificar (concat do ffmpeg).

    Tenta primeiro com todas as faixas; se o contêiner recusar (ex.: anexos do MKV), junta só
    vídeo, áudio e legendas. Os arquivos dos trechos são apagados depois.

    Raises:
        RuntimeError: ffmpeg ausente ou junção impossível.
    """
    ffmpeg = find_binary("ffmpeg", settings)
    if not ffmpeg:
        raise RuntimeError("ffmpeg não encontrado para juntar os trechos.")
    lista = destino.with_name(destino.stem + ".trechos.txt")
    aspas = "'\\''"
    linhas = [f"file '{str(a).replace(chr(39), aspas)}'" for a in arquivos]
    lista.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    erro = ""
    try:
        for mapas in (["-map", "0"], ["-map", "0:v?", "-map", "0:a?", "-map", "0:s?"]):
            r = subprocess.run(
                [ffmpeg, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), *mapas,
                 "-c", "copy", str(destino)],
                capture_output=True, text=True, timeout=3600, check=False,
            )
            if r.returncode == 0 and destino.exists() and destino.stat().st_size > 0:
                break
            erro = r.stderr.strip()[-300:]
        else:
            raise RuntimeError(f"Não foi possível juntar os trechos: {erro}")
    finally:
        lista.unlink(missing_ok=True)
    for a in arquivos:
        if a != destino:
            a.unlink(missing_ok=True)
    return destino


def _nome_unico(arquivos: list[Path]) -> Path:
    """Nome do arquivo único dos trechos: o nome do 1º trecho sem o intervalo + “[N trechos]”."""
    primeiro = arquivos[0]
    base = re.sub(r" \[trecho [^\]]*\]$", "", primeiro.stem)
    return primeiro.with_name(f"{base} [{len(arquivos)} trechos]{primeiro.suffix}")


def run_download(ctx: JobContext, settings: Settings | None = None,
                 extras: dict[str, Any] | None = None) -> DownloadResult:
    """Executa um download (bloqueante — rodar numa thread).

    Com ``options.trechos``, baixa só os intervalos escolhidos (um arquivo por trecho) e, no
    modo “único”, junta-os num só arquivo.

    Raises:
        DownloadCancelled: se ``ctx.cancel_event`` for acionado.
        IntegrityError: se a verificação do ffprobe falhar.
        Exception: erros do yt-dlp (use :func:`translate_error`).
    """
    import yt_dlp

    if ctx.cancel_event.is_set():
        raise DownloadCancelled()
    settings = settings or get_settings()
    tracker = _ProgressTracker(ctx)
    opts = build_ydl_opts(ctx.options, settings, progress_hook=tracker.hook, postprocessor_hook=tracker.pp_hook,
                          extras=extras)
    trechos = ctx.options.trechos
    monitor: _MonitorTrechos | None = None

    with yt_dlp.YoutubeDL(opts) as ydl:
        if not trechos and not ctx.options.force and ctx.video_id and ydl.in_download_archive(
            {"id": ctx.video_id, "extractor_key": "Youtube", "ie_key": "Youtube"}
        ):
            return DownloadResult(skipped=True)
        ydl.add_post_processor(_pp_servidor_de_midia(opts.get("source_address")), when="before_dl")
        if trechos:
            _registrar_processos_ffmpeg()
            ydl.add_post_processor(_pp_antes_do_trecho(tracker), when="before_dl")
            monitor = _MonitorTrechos(ctx, tracker, threading.get_ident())
            monitor.start()
        ctx.report({"status": "baixando", "stage": "Obtendo informações do vídeo"})
        tentativas = TENTATIVAS_TRECHOS if trechos else 1
        try:
            for tentativa in range(1, tentativas + 1):
                try:
                    info = ydl.extract_info(ctx.url, download=True)
                    break
                except Exception as exc:
                    if ctx.cancel_event.is_set():
                        raise DownloadCancelled() from None
                    # Trechos são baixados pelo ffmpeg, que desiste rápido se o servidor de vídeo demora a
                    # aceitar a conexão; tentar de novo costuma resolver (trechos já prontos são reaproveitados).
                    if tentativa < tentativas and "ffmpeg exited with code" in str(exc):
                        ctx.report({"status": "baixando",
                                    "stage": f"Conexão lenta com o YouTube — tentando de novo ({tentativa + 1}/{tentativas})"})
                        time.sleep(2 * tentativa)
                        continue
                    raise
        finally:
            if monitor is not None:
                monitor.parar.set()
            _FFMPEG_POR_THREAD.pop(threading.get_ident(), None)
        if ctx.cancel_event.is_set():
            raise DownloadCancelled()
    if not info:
        raise RuntimeError("O yt-dlp não retornou informações do vídeo.")

    if trechos:
        return _finalizar_trechos(ctx, settings, info)

    path = _final_path(info)
    if path is None:
        # Sem requested_downloads: já constava no arquivo de downloads.
        return DownloadResult(skipped=True, info=info)

    integrity = "nao_verificado"
    if settings.verify_integrity:
        ctx.report({"status": "processando", "progress": 100.0, "stage": "Verificando integridade (ffprobe)"})
        integrity = verify_integrity(path, info.get("duration"), settings)
    return DownloadResult(skipped=False, filepath=path, info=info, integrity=integrity, arquivos=[path])


def _finalizar_trechos(ctx: JobContext, settings: Settings, info: dict[str, Any]) -> DownloadResult:
    """Depois de baixar os trechos: junta (modo único) e verifica cada arquivo."""
    trechos = ctx.options.trechos
    arquivos = [Path(d["filepath"]) for d in info.get("requested_downloads") or [] if d.get("filepath")]
    if not arquivos:
        raise RuntimeError("Nenhum trecho foi baixado.")
    duracoes = [t.fim - t.inicio for t in trechos][: len(arquivos)]
    # cortes sem recodificar caem no keyframe anterior: a duração pode crescer alguns segundos por trecho
    folga = 1.5 if ctx.options.corte_preciso else FOLGA_TRECHO_SEM_RECODIFICAR
    folgas = [folga] * len(arquivos)
    if ctx.options.trechos_modo == "unico" and len(arquivos) > 1:
        ctx.report({"status": "processando", "progress": 100.0, "stage": f"Juntando {len(arquivos)} trechos"})
        n = len(arquivos)
        arquivos = [juntar_trechos(arquivos, _nome_unico(arquivos), settings)]
        duracoes, folgas = [sum(duracoes)], [folga * n]
    integrity = "nao_verificado"
    if settings.verify_integrity:
        ctx.report({"status": "processando", "progress": 100.0, "stage": "Verificando integridade (ffprobe)"})
        resultados = [verify_integrity(a, d, settings, tolerancia=f) for a, d, f in zip(arquivos, duracoes, folgas)]
        integrity = "ok" if all(r == "ok" for r in resultados) else "nao_verificado"
    return DownloadResult(skipped=False, filepath=arquivos[0], info=info, integrity=integrity, arquivos=arquivos)


def run_download_auto(ctx: JobContext, settings: Settings | None = None) -> DownloadResult:
    """:func:`run_download` com autocorreção (estratégias alternativas, atualização, espera)."""
    from .autocorrecao import autocorrecao

    return autocorrecao.executar(lambda extras: run_download(ctx, settings, extras), f"Download de {ctx.url}")


# ---------------------------------------------------------------------------
# yt-dlp: versão e atualização
# ---------------------------------------------------------------------------


def ytdlp_version() -> str:
    """Versão do yt-dlp carregada neste processo."""
    from yt_dlp.version import __version__

    return __version__


def installed_ytdlp_version() -> str | None:
    """Versão instalada no disco (pode ser mais nova que a carregada após atualizar)."""
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version("yt-dlp")
    except PackageNotFoundError:
        return None


def latest_ytdlp_version(timeout: float = 10.0) -> str | None:
    """Consulta o PyPI pela versão mais recente do yt-dlp (``None`` se offline)."""
    import httpx

    try:
        resp = httpx.get("https://pypi.org/pypi/yt-dlp/json", timeout=timeout)
        resp.raise_for_status()
        return str(resp.json()["info"]["version"])
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        log.info("Não foi possível consultar a versão mais recente do yt-dlp: %s", exc)
        return None


def _version_tuple(v: str) -> tuple[int, ...]:
    return tuple(int(p) for p in re.findall(r"\d+", v))


def is_newer(latest: str | None, current: str | None) -> bool:
    """Compara versões no formato AAAA.MM.DD(.n)."""
    if not latest or not current:
        return False
    return _version_tuple(latest) > _version_tuple(current)


# ---------------------------------------------------------------------------
# Linha de comando
# ---------------------------------------------------------------------------


def _cli(argv: list[str] | None = None) -> int:
    """Interface mínima de linha de comando (etapa 1 do projeto)."""
    import argparse

    from .config import setup_logging

    parser = argparse.ArgumentParser(prog="python -m app.downloader", description="Coxinha de Frango 🍗 (CLI)")
    parser.add_argument("url")
    parser.add_argument("--qualidade", default="best",
                        choices=["best", "compatible", "4320", "2160", "1440", "1080", "720", "480", "audio"])
    parser.add_argument("--conteiner", default="auto", choices=["auto", "mkv", "mp4"])
    parser.add_argument("--audio", default="original", choices=["original", "mp3", "flac"])
    parser.add_argument("--legendas", action="store_true")
    parser.add_argument("--info", action="store_true", help="apenas analisa, sem baixar")
    parser.add_argument("--forcar", action="store_true", help="ignora o arquivo de vídeos já baixados")
    args = parser.parse_args(argv)

    settings = get_settings()
    setup_logging(settings)
    try:
        url = validate_url(args.url)
    except InvalidUrlError as exc:
        print(f"❌ {exc}")
        return 2
    if args.info:
        try:
            data = analyze_url(url, settings)
        except Exception as exc:  # noqa: BLE001
            print("❌", translate_error(exc)[0])
            return 1
        data.pop("formats", None)
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    if not ffmpeg_status(settings)["ok"]:
        print("⚠️ ", FFMPEG_INSTRUCTIONS)

    def report(data: dict[str, Any]) -> None:
        pct = data.get("progress")
        speed = data.get("speed")
        sp = f" {speed / 1024 / 1024:.1f} MiB/s" if speed else ""
        print(f"\r{data.get('stage', '')}: {pct or 0:.1f}%{sp}      ", end="", flush=True)

    options = DownloadOptions(quality=args.qualidade, container=args.conteiner, audio_format=args.audio,
                              subtitles=args.legendas, force=args.forcar)
    ctx = JobContext(job_id=0, url=url, options=options, video_id=extract_video_id(url), report=report)
    try:
        result = run_download(ctx, settings)
    except Exception as exc:  # noqa: BLE001
        print("\n❌", translate_error(exc)[0])
        return 1
    if result.skipped:
        print("\n⏭️  Já baixado anteriormente (consta em archive.txt). Use --forcar para baixar de novo.")
    else:
        print(f"\n✅ Concluído: {result.filepath} (integridade: {result.integrity})")
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
