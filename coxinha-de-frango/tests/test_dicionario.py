"""Testes do Dicionário: regra de completude, links, marcação e varredura de código."""

from __future__ import annotations

from pathlib import Path

import pytest

from app import dicionario
from app.dicionario import chaves_de_objeto_js, montar, normalizar_entrada, varrer_js, varrer_python


@pytest.fixture(scope="module")
def montado() -> dicionario.Dicionario:
    from app.main import rotas_da_api

    return montar(rotas_da_api())


def test_regra_de_completude_sem_pendencias(montado: dicionario.Dicionario) -> None:
    """Nada no código, na interface, na API ou nos arquivos pode ficar sem entrada."""
    assert montado.problemas == [], "\n".join(montado.problemas[:50])


def test_todo_simbolo_tem_linha_no_codigo(montado: dicionario.Dicionario) -> None:
    com_simbolo = [e for e in montado.entradas if (e.get("localizacao") or {}).get("simbolo")
                   and not dicionario._simbolo_virtual(e["localizacao"]["simbolo"]) and not e.get("removida")]
    assert com_simbolo
    assert all(e["localizacao"].get("linha") for e in com_simbolo)


def test_nenhuma_descricao_vazia(montado: dicionario.Dicionario) -> None:
    """O Dicionário não pode ter entradas “vazias” (descrição só com travessão)."""
    vazias = [e["id"] for e in montado.entradas if e.get("descricao", "").strip() in ("", "—", "-")]
    assert vazias == []


def test_codigo_fonte_e_usado_por(montado: dicionario.Dicionario) -> None:
    por_id = {e["id"]: e for e in montado.entradas}
    assert "def run_download(" in por_id["DIC-FUN-0044"]["codigo"]
    assert "DIC-FUN-0366" in por_id["DIC-FUN-0044"]["usado_por"]  # run_download_auto chama run_download
    assert "function esc(" in por_id["DIC-FUN-0200"]["codigo"]


def test_ids_unicos_e_validos(montado: dicionario.Dicionario) -> None:
    ids = [e["id"] for e in montado.entradas]
    assert len(ids) == len(set(ids))
    assert all(dicionario.ID_RE.match(i) for i in ids)


def test_ha_fluxogramas_em_varios_niveis(montado: dicionario.Dicionario) -> None:
    fluxos = [e for e in montado.entradas if e.get("fluxograma")]
    assert len(fluxos) >= 5
    nomes = " ".join(e["nome"] for e in fluxos)
    assert "Visão geral" in nomes and "Execução técnica" in nomes and "miniabas" in nomes


def test_forma_abreviada() -> None:
    e = normalizar_entrada({"id": "DIC-FUN-9999", "nome": "x", "res": "r", "desc": "d",
                            "loc": "app/x.py::Classe.metodo", "p": [["a", "b"]], "h": ["1.1.0|Nota"]})
    assert e["resumo"] == "r" and e["descricao"] == "d" and e["categoria"] == "Função"
    assert e["localizacao"] == {"arquivo": "app/x.py", "simbolo": "Classe.metodo"}
    assert e["parametros"] == [{"nome": "a", "descricao": "b"}]
    assert e["historico"][0]["versao"] == "1.1.0" and e["historico"][0]["nota"] == "Nota"


def test_varredura_python_inclui_aninhadas_e_constantes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dicionario, "RAIZ", tmp_path)
    f = tmp_path / "m.py"
    f.write_text("LIMITE = 3\nclass A:\n    def b(self):\n        def c():\n            pass\n", encoding="utf-8")
    nomes = {s.simbolo: s.tipo for s in varrer_python(f)}
    assert nomes == {"LIMITE": "constante", "A": "classe", "A.b": "método", "A.b.c": "função"}


def test_varredura_js(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dicionario, "RAIZ", tmp_path)
    f = tmp_path / "a.js"
    f.write_text("const LIMITE = 1;\nfunction ola(x) {}\nclass Caixa {\n  abrir(a) {\n    if (a) {}\n  }\n}\n"
                 "const CFG = Object.freeze({\n  um: 1,\n  dois: { tres: 3 },\n});\n", encoding="utf-8")
    nomes = {s.simbolo for s in varrer_js(f)}
    assert nomes == {"LIMITE", "ola", "Caixa", "Caixa.abrir", "CFG"}
    assert chaves_de_objeto_js(f, "CFG") == ["um", "dois"]


def test_link_quebrado_vira_pendencia(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "a.json").write_text(
        '[{"id":"DIC-CON-0001","nome":"x","res":"r","desc":"veja [[DIC-CON-0999]]"}]', encoding="utf-8")
    entradas, _ = dicionario.carregar_entradas(tmp_path)
    monkeypatch.setattr(dicionario, "carregar_entradas", lambda: (entradas, []))
    d = montar([])
    assert any("DIC-CON-0999" in p for p in d.problemas)
