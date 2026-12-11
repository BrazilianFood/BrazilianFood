"""Testes das operações de pasta (listar, criar, mostrar) e das rotas correspondentes."""

from __future__ import annotations

from pathlib import Path

import pytest

from app import pastas
from app.pastas import PastaError, criar_pasta, listar_pastas, mostrar_na_pasta


def test_listar_pastas_omite_ocultas_e_arquivos(tmp_path: Path) -> None:
    (tmp_path / "Videos").mkdir()
    (tmp_path / "abc").mkdir()
    (tmp_path / ".oculta").mkdir()
    (tmp_path / "arquivo.txt").write_text("x")
    d = listar_pastas(str(tmp_path), tmp_path)
    assert [p["nome"] for p in d["pastas"]] == ["abc", "Videos"]
    assert d["caminho"] == str(tmp_path.resolve())
    assert d["pai"] == str(tmp_path.resolve().parent)
    assert d["gravavel"] is True


def test_listar_caminho_inexistente_usa_pai(tmp_path: Path) -> None:
    d = listar_pastas(str(tmp_path / "nao-existe"), tmp_path)
    assert d["caminho"] == str(tmp_path.resolve())


def test_criar_pasta(tmp_path: Path) -> None:
    criado = criar_pasta(str(tmp_path), "Minhas Coxinhas")
    assert Path(criado).is_dir()
    with pytest.raises(PastaError):
        criar_pasta(str(tmp_path), "Minhas Coxinhas")


@pytest.mark.parametrize("nome", ["", "..", "a/b", "a\\b", "x:y", "q?"])
def test_criar_pasta_nome_invalido(tmp_path: Path, nome: str) -> None:
    with pytest.raises(PastaError):
        criar_pasta(str(tmp_path), nome)


def test_mostrar_na_pasta_usa_argumentos_sem_shell(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    chamados: list[list[str]] = []

    class FakePopen:
        def __init__(self, cmd: list[str] | str, **kw: object) -> None:
            assert "shell" not in kw
            chamados.append(cmd)

    monkeypatch.setattr(pastas.subprocess, "Popen", FakePopen)
    pasta = tmp_path / "pasta com espaços"
    pasta.mkdir()
    f = pasta / "video [abc].mkv"
    f.write_text("x")
    mostrar_na_pasta(f)
    assert chamados
    if pastas.platform.system() == "Windows":
        # regressão: com o caminho inteiro entre aspas junto do /select, o Explorer abria "Documentos"
        assert chamados[0] == f'explorer /select,"{f.resolve()}"'
    else:
        assert str(f.resolve()) in " ".join(chamados[0])
    with pytest.raises(PastaError):
        mostrar_na_pasta(tmp_path / "sumiu.mkv")


def test_rotas_de_pasta(settings, db, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:  # type: ignore[no-untyped-def]
    from fastapi.testclient import TestClient

    from app import main
    from app.models import Job, session_scope

    abertos: list[Path] = []
    monkeypatch.setattr(main, "mostrar_na_pasta", lambda p: abertos.append(Path(p)))
    monkeypatch.setattr(main, "is_docker", lambda: False)

    class FilaFalsa:
        def get_job(self, job_id: int) -> Job | None:
            with session_scope() as s:
                return s.get(Job, job_id)

    monkeypatch.setattr(main.state, "queue", FilaFalsa(), raising=False)
    arquivo = settings.download_dir / "x.mkv"
    arquivo.write_text("x")
    with session_scope() as s:
        s.add(Job(url="u", status="concluido", filepath=str(arquivo)))
        s.add(Job(url="u2", status="baixando"))

    cliente = TestClient(main.app)  # sem "with": não dispara o lifespan
    r = cliente.post("/api/jobs/1/open-folder")
    assert r.status_code == 200 and abertos == [arquivo]
    assert cliente.post("/api/jobs/2/open-folder").status_code == 409
    assert cliente.post("/api/jobs/99/open-folder").status_code == 404

    (settings.download_dir / "sub").mkdir()
    r = cliente.get("/api/pastas", params={"caminho": str(settings.download_dir)})
    assert r.status_code == 200 and [p["nome"] for p in r.json()["pastas"]] == ["sub"]
    assert r.json()["raizes"]
    r = cliente.post("/api/pastas", json={"pai": str(settings.download_dir), "nome": "nova"})
    assert r.status_code == 200 and Path(r.json()["caminho"]).is_dir()
    assert cliente.post("/api/pastas", json={"pai": str(settings.download_dir), "nome": "a/b"}).status_code == 400


def test_pasta_destino_por_download(settings, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    """A pasta escolhida na página Baixar substitui a padrão só naquele download."""
    from pydantic import ValidationError

    from app.downloader import DownloadOptions, build_ydl_opts

    padrao = build_ydl_opts(DownloadOptions(), settings)
    assert padrao["paths"]["home"] == str(settings.download_dir)
    assert DownloadOptions(pasta_destino="  ").pasta_destino is None
    outra = tmp_path / "Outra pasta"
    opts = build_ydl_opts(DownloadOptions(pasta_destino=str(outra)), settings)
    assert opts["paths"]["home"] == str(outra)
    with pytest.raises(ValidationError):
        DownloadOptions(pasta_destino="relativa/pasta")
    arquivo = tmp_path / "x.txt"
    arquivo.write_text("x")
    with pytest.raises(ValidationError):
        DownloadOptions(pasta_destino=str(arquivo))


def test_rota_versao_detecta_codigo_novo(settings, monkeypatch: pytest.MonkeyPatch) -> None:  # type: ignore[no-untyped-def]
    """/api/versao é pública e acusa quando o código no disco mudou depois de o servidor iniciar."""
    from fastapi.testclient import TestClient

    from app import __version__, main

    client = TestClient(main.app)
    r = client.get("/api/versao").json()
    assert r["versao"] == __version__ and r["desatualizado"] is False
    monkeypatch.setattr(main, "assinatura_do_codigo", lambda: "outra")
    assert client.get("/api/versao").json()["desatualizado"] is True


def test_localizar_arquivo_movido_ou_renomeado(tmp_path: Path) -> None:
    r"""Caso real: o vídeo foi movido de Bistecones\alanzoka para Alanzoka\AlanzokaLives."""
    from app.pastas import localizar_arquivo, pasta_existente_mais_proxima

    destino = tmp_path / "Gameplay" / "Bistecones"
    (destino / "alanzoka").mkdir(parents=True)
    original = destino / "alanzoka" / "Parte 1 [kVy8zSfuRc0].mkv"
    nova = tmp_path / "Gameplay" / "Alanzoka" / "AlanzokaLives"
    nova.mkdir(parents=True)
    (nova / "Parte 1 [kVy8zSfuRc0].mkv.part").write_text("x")
    (nova / "Parte 1 [kVy8zSfuRc0].info.json").write_text("x")
    (nova / "Parte 1 [kVy8zSfuRc0].mkv").write_text("x")
    # só na pasta de destino: não acha; incluindo a pasta acima: acha pelo nome
    assert localizar_arquivo(original, [destino]) is None
    assert localizar_arquivo(original, [destino, destino.parent]) == nova / "Parte 1 [kVy8zSfuRc0].mkv"
    # renomeado mantendo o [id] e a extensão
    (nova / "Parte 1 [kVy8zSfuRc0].mkv").rename(nova / "Minha live [kVy8zSfuRc0].mkv")
    assert localizar_arquivo(original, [destino.parent], "kVy8zSfuRc0") == nova / "Minha live [kVy8zSfuRc0].mkv"
    assert localizar_arquivo(original, [destino.parent], None) is None
    assert pasta_existente_mais_proxima(destino / "sumiu" / "x" / "v.mkv") == destino


def test_rota_mostrar_na_pasta_acha_arquivo_movido(settings, db, monkeypatch: pytest.MonkeyPatch) -> None:  # type: ignore[no-untyped-def]
    from fastapi.testclient import TestClient

    from app import main
    from app.models import LibraryItem, session_scope

    abertos: list[Path] = []
    monkeypatch.setattr(main, "mostrar_na_pasta", lambda p: abertos.append(Path(p)))
    monkeypatch.setattr(main, "is_docker", lambda: False)
    antigo = settings.download_dir / "canal" / "v [abc123def45].mkv"
    novo = settings.download_dir / "movido" / "v [abc123def45].mkv"
    novo.parent.mkdir(parents=True)
    novo.write_text("x")
    with session_scope() as s:
        item = LibraryItem(video_id="abc123def45", title="v", filepath=str(antigo))
        s.add(item)
        s.flush()
        item_id = item.id
    r = TestClient(main.app).post(f"/api/library/{item_id}/open-folder").json()
    assert r["aviso"] is True and abertos == [novo]
    with session_scope() as s:
        assert s.get(LibraryItem, item_id).filepath == str(novo)  # endereço atualizado
    novo.unlink()
    r = TestClient(main.app).post(f"/api/library/{item_id}/open-folder").json()
    assert r["aviso"] is True and abertos[-1] == novo.parent  # abre a pasta mais próxima que existe
