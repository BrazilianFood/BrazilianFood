"""Testes do inicializador (CoxinhadeFrango.exe): instalação portátil e o seletor de pastas sem tkinter."""

from __future__ import annotations

import hashlib
import importlib.util
import sys
import zipfile
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent


def _launcher():
    spec = importlib.util.spec_from_file_location("launcher_teste", RAIZ / "launcher" / "launcher.py")
    modulo = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(modulo)
    return modulo


def test_como_script_usa_a_pasta_do_projeto() -> None:
    lan = _launcher()
    assert lan.PORTATIL is False and lan.ROOT == RAIZ
    assert lan.versao_em(RAIZ / "app")  # lê app/__init__.py


def test_pasta_de_instalacao_fica_no_localappdata(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    lan = _launcher()
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert lan.pasta_instalacao() == tmp_path / "CoxinhaDeFrango"


def test_ajustar_pth_liga_site_e_enxerga_a_coxinha(tmp_path: Path) -> None:
    lan = _launcher()
    pth = tmp_path / "python311._pth"
    pth.write_text("python311.zip\n.\n\n# Uncomment to run site.main() automatically\n#import site\n", encoding="utf-8")
    lan.ajustar_pth(tmp_path)
    lan.ajustar_pth(tmp_path)  # idempotente
    assert pth.read_text(encoding="utf-8").splitlines() == ["python311.zip", ".", "..", "import site"]


def test_download_confere_o_sha256(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Arquivo diferente do esperado é recusado e apagado (nada é instalado)."""
    lan = _launcher()
    origem = tmp_path / "origem.zip"
    with zipfile.ZipFile(origem, "w") as z:
        z.writestr("x.txt", "coxinha")
    bom = hashlib.sha256(origem.read_bytes()).hexdigest()
    url = origem.as_uri()
    destino = lan.baixar(url, tmp_path / "ok" / "a.zip", bom, "teste")
    assert destino.exists()
    with pytest.raises(RuntimeError, match="SHA-256"):
        lan.baixar(url, tmp_path / "ruim" / "a.zip", "0" * 64, "teste")
    assert not any((tmp_path / "ruim").iterdir())


def test_versoes_fixas_tem_hash() -> None:
    lan = _launcher()
    for url, sha in ((lan.PYTHON_URL, lan.PYTHON_SHA256), (lan.PIP_URL, lan.PIP_SHA256), (lan.FFMPEG_URL, lan.FFMPEG_SHA256)):
        assert url.startswith("https://") and len(sha) == 64


def test_seletor_de_pastas_sem_tkinter_usa_o_do_windows(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """O Python portátil não tem tkinter: no Windows a janela vem do PowerShell, com o caminho por variável."""
    import subprocess

    from app import pastas

    chamadas: list[tuple[list[str], dict[str, str]]] = []

    def falso_run(cmd, **kw):  # type: ignore[no-untyped-def]
        chamadas.append((cmd, kw["env"]))
        return subprocess.CompletedProcess(cmd, 0, stdout=str(tmp_path), stderr="")

    monkeypatch.setattr(pastas.subprocess, "run", falso_run)
    monkeypatch.setattr(pastas, "tkinter_disponivel", lambda: False)
    monkeypatch.setattr(pastas.os, "name", "nt")
    inicial = tmp_path / "pasta com espaço; & aspas'"
    assert pastas.dialogo_nativo(inicial) == str(tmp_path)
    cmd, env = chamadas[0]
    assert cmd[0] == "powershell" and str(inicial) not in " ".join(cmd)  # nunca interpolado
    assert env["COXINHA_PASTA_INICIAL"] == str(inicial)
    monkeypatch.setattr(pastas, "tkinter_disponivel", lambda: True)
    pastas.dialogo_nativo(inicial)
    assert chamadas[1][0][0] == sys.executable
