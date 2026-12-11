"""Testes da verificação de integridade (ffprobe simulado)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app import downloader
from app.downloader import IntegrityError, verify_integrity

GOOD = {"format": {"duration": "313.0"}, "streams": [{"codec_type": "video"}, {"codec_type": "audio"}]}


@pytest.fixture
def media(tmp_path: Path) -> Path:
    f = tmp_path / "video.mkv"
    f.write_bytes(b"x")
    return f


def _fake(monkeypatch: pytest.MonkeyPatch, probe: dict | None, last: float | None) -> None:
    monkeypatch.setattr(downloader, "probe_file", lambda path, settings=None: probe)
    monkeypatch.setattr(downloader, "last_packet_time", lambda path, settings=None: last)


def test_arquivo_bom(monkeypatch: pytest.MonkeyPatch, media: Path) -> None:
    _fake(monkeypatch, GOOD, 312.9)
    assert verify_integrity(media, 313.0) == "ok"


def test_truncado_com_cabecalho_correto(monkeypatch: pytest.MonkeyPatch, media: Path) -> None:
    """MKV/MP4 truncado mantém a duração no cabeçalho; o último pacote denuncia."""
    _fake(monkeypatch, GOOD, 101.9)
    with pytest.raises(IntegrityError, match="incompleto"):
        verify_integrity(media, 313.0)


def test_duracao_do_cabecalho_errada(monkeypatch: pytest.MonkeyPatch, media: Path) -> None:
    _fake(monkeypatch, {**GOOD, "format": {"duration": "100"}}, None)
    with pytest.raises(IntegrityError, match="Duração inesperada"):
        verify_integrity(media, 313.0)


def test_sem_faixas(monkeypatch: pytest.MonkeyPatch, media: Path) -> None:
    _fake(monkeypatch, {"format": {"duration": "313"}, "streams": [{"codec_type": "attachment"}]}, None)
    with pytest.raises(IntegrityError, match="faixas"):
        verify_integrity(media, 313.0)


def test_sem_ffprobe_nao_verifica(monkeypatch: pytest.MonkeyPatch, media: Path) -> None:
    _fake(monkeypatch, None, None)
    assert verify_integrity(media, 313.0) == "nao_verificado"


def test_arquivo_inexistente(tmp_path: Path) -> None:
    with pytest.raises(IntegrityError, match="não foi encontrado"):
        verify_integrity(tmp_path / "nada.mkv", 10)
