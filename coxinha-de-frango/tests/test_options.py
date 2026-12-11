"""Testes da montagem das opções do yt-dlp a partir das escolhas do usuário."""

from __future__ import annotations

import pytest

from app.config import Settings
from app.downloader import (
    DownloadOptions,
    build_format,
    build_ydl_opts,
    compat_warnings,
    convert_template,
    parse_rate_limit,
    resolve_container,
)


def _keys(opts: dict) -> list[str]:
    return [pp["key"] for pp in opts["postprocessors"]]


def test_padrao_maxima_qualidade_mkv(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(), settings)
    assert opts["format"] == "bestvideo*+bestaudio/best"
    assert "format_sort" not in opts  # sem limite de resolução
    assert opts["merge_output_format"] == "mkv"
    assert opts["download_archive"] == str(settings.archive_path)
    assert opts["continuedl"] is True and opts["nopart"] is False
    assert opts["writeinfojson"] is True
    assert opts["noplaylist"] is True
    # nunca recodifica por padrão
    assert "FFmpegVideoConvertor" not in _keys(opts)
    assert _keys(opts)[-1] == "EmbedThumbnail"


def test_compativel_usa_mp4_h264(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(quality="compatible"), settings)
    assert "avc1" in opts["format"] and "mp4a" in opts["format"]
    assert opts["merge_output_format"] == "mp4"
    assert opts["format_sort"][0] == "vcodec:h264"


@pytest.mark.parametrize("res", ["4320", "2160", "1440", "1080", "720", "480"])
def test_limites_de_resolucao(settings: Settings, res: str) -> None:
    opts = build_ydl_opts(DownloadOptions(quality=res), settings)  # type: ignore[arg-type]
    assert opts["format_sort"] == [f"res:{res}"]
    assert opts["format"] == "bestvideo*+bestaudio/best"


def test_conteiner_mp4_explicito(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(quality="2160", container="mp4"), settings)
    assert opts["merge_output_format"] == "mp4"


@pytest.mark.parametrize(
    ("fmt", "codec", "quality"),
    [("original", "best", None), ("mp3", "mp3", "320"), ("flac", "flac", None)],
)
def test_somente_audio(settings: Settings, fmt: str, codec: str, quality: str | None) -> None:
    opts = build_ydl_opts(DownloadOptions(quality="audio", audio_format=fmt), settings)  # type: ignore[arg-type]
    assert opts["format"] == "bestaudio/best"
    assert "merge_output_format" not in opts
    pp = next(p for p in opts["postprocessors"] if p["key"] == "FFmpegExtractAudio")
    assert pp["preferredcodec"] == codec
    assert pp.get("preferredquality") == quality


def test_modo_avancado(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(quality="advanced", video_format_id="401", audio_format_id="251"), settings)
    assert opts["format"] == "401+251"
    only_audio = DownloadOptions(quality="advanced", audio_format_id="251")
    assert only_audio.is_audio_only
    assert build_format(only_audio)[0] == "251"
    with pytest.raises(ValueError):
        build_format(DownloadOptions(quality="advanced"))


def test_id_de_formato_malicioso_rejeitado() -> None:
    with pytest.raises(ValueError):
        DownloadOptions(quality="advanced", video_format_id="137/best;rm -rf")


def test_legendas_embutidas(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(subtitles=True, auto_subtitles=True, subtitle_langs=["pt", "en"]), settings)
    assert opts["writesubtitles"] and opts["writeautomaticsub"]
    assert len(opts["subtitleslangs"]) == 2 and opts["subtitleslangs"][0].startswith("pt")
    embed = next(p for p in opts["postprocessors"] if p["key"] == "FFmpegEmbedSubtitle")
    assert embed["already_have_subtitle"] is False
    assert "FFmpegSubtitlesConvertor" not in _keys(opts)


def test_legendas_em_arquivo_srt(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(subtitles=True, subtitle_mode="file", subtitle_file_format="srt"), settings)
    assert "FFmpegEmbedSubtitle" not in _keys(opts)
    assert "FFmpegSubtitlesConvertor" in _keys(opts)


def test_sem_extras(settings: Settings) -> None:
    opts = build_ydl_opts(
        DownloadOptions(embed_thumbnail=False, embed_metadata=False, write_info_json=False, force=True), settings
    )
    assert opts["postprocessors"] == []
    assert "writethumbnail" not in opts and "writeinfojson" not in opts
    assert "download_archive" not in opts  # forçar ignora o archive
    assert opts["overwrites"] is True  # e substitui o arquivo existente


def test_recodificar_somente_quando_pedido(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(recode_video=True), settings)
    assert "FFmpegVideoConvertor" in _keys(opts)


def test_cookies_e_limite_de_velocidade(settings: Settings) -> None:
    settings.cookies_path.write_text("# Netscape\n", encoding="utf-8")
    settings.use_cookies = True
    settings.rate_limit = "5M"
    opts = build_ydl_opts(DownloadOptions(), settings)
    assert opts["cookiefile"] == str(settings.cookies_path)
    assert opts["ratelimit"] == 5 * 1024 * 1024


def test_cookies_desativados(settings: Settings) -> None:
    settings.cookies_path.write_text("# Netscape\n", encoding="utf-8")
    assert "cookiefile" not in build_ydl_opts(DownloadOptions(), settings)


def test_template_padrao() -> None:
    out = convert_template("{canal}/{data_publicacao} - {titulo} [{id}].{ext}")
    assert out == "%(channel,uploader,uploader_id|Canal desconhecido)s/%(upload_date>%Y-%m-%d|sem-data)s - %(title|sem-titulo)s [%(id)s].%(ext)s"


def test_template_escapa_porcentagem_e_adiciona_ext() -> None:
    assert convert_template("100% {titulo}") == "100%% %(title|sem-titulo)s.%(ext)s"


@pytest.mark.parametrize("bad", ["", "/abs/{titulo}", "C:/x/{titulo}", "../{titulo}", "{canal}/../../{id}", "{desconhecido}", "{titulo"])
def test_template_invalido(bad: str) -> None:
    with pytest.raises(ValueError):
        convert_template(bad)


def test_template_do_usuario_aplicado(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(filename_template="{playlist}/{indice} - {titulo}.{ext}"), settings)
    assert opts["outtmpl"]["default"].startswith("%(playlist_title,playlist|Avulsos)s/")
    assert opts["paths"]["home"] == str(settings.download_dir)
    assert opts["windowsfilenames"] is True


def test_resolve_container() -> None:
    assert resolve_container(DownloadOptions()) == "mkv"
    assert resolve_container(DownloadOptions(quality="compatible")) == "mp4"
    assert resolve_container(DownloadOptions(quality="audio")) is None


def test_rate_limit() -> None:
    assert parse_rate_limit("") is None
    assert parse_rate_limit("500K") == 500 * 1024
    assert parse_rate_limit("1.5M") == int(1.5 * 1024 * 1024)
    with pytest.raises(ValueError):
        Settings(_env_file=None, rate_limit="rápido")  # type: ignore[call-arg]


def test_avisos_de_compatibilidade() -> None:
    w = compat_warnings("av01.0.12M.10", "opus", "HDR10", "mkv")
    assert any("AV1" in x for x in w) and any("HDR10" in x for x in w) and any("MKV" in x for x in w)
    assert compat_warnings("avc1.640028", "mp4a.40.2", "SDR", "mp4") == []
