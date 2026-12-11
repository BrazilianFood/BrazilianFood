"""Fixtures compartilhadas: configurações e banco isolados em pasta temporária."""

from __future__ import annotations

from pathlib import Path

import pytest

from app import config
from app.config import Settings
from app.models import init_db


@pytest.fixture
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    """Configurações apontando para uma pasta temporária (sem ler .env do projeto)."""
    for var in list(__import__("os").environ):
        if var.startswith("COXINHA_"):
            monkeypatch.delenv(var)
    s = Settings(_env_file=None, data_dir=tmp_path / "data", download_dir=tmp_path / "downloads")  # type: ignore[call-arg]
    s.data_dir.mkdir(parents=True)
    s.download_dir.mkdir(parents=True)
    config.reset_settings_cache()
    monkeypatch.setattr(config, "_settings", s)
    yield s
    config.reset_settings_cache()


@pytest.fixture
def db(settings: Settings) -> None:
    """Banco SQLite em memória."""
    init_db(":memory:")
