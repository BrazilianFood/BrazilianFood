#!/usr/bin/env python3
"""Testes do verificador de referência 0.3.

Cada caso parte de exemplo.json, aplica uma mudança e confere quais
verificações falham. Inclui os defeitos da 0.2 relatados na issue #5 e na
issue #3. Rodar com:  python testar.py
"""

import copy
import json
import os
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.dont_write_bytecode = True
import verificar as v  # noqa: E402

with open(os.path.join(AQUI, "exemplo.json"), encoding="utf-8") as f:
    EXEMPLO = json.load(f)

falhou = 0


def caso(nome, mudar, esperado, base=None, primeira=True, aviso=None):
    global falhou
    d = copy.deepcopy(EXEMPLO)
    mudar(d)
    r = v.verificar(d, base, primeira=primeira)
    ok = sorted(r.falhas) == sorted(esperado)
    if aviso is not None:
        ok = ok and any(aviso in a for a in r.avisos)
    print(("ok    " if ok else "FALHA ") + nome + ("" if ok else "  -> %s %s" % (dict(r.falhas), r.avisos)))
    falhou += not ok


def entrada(d, i):
    return [e for e in d["entradas"] if e["id"] == i][0]


nada = lambda d: None

# Núcleo
caso("exemplo é conforme", nada, [], aviso="entrada removida 't9c4k2m6yr'; sucessores")
caso("V1 resumo vazio", lambda d: entrada(d, "r2d8v6n1ja").update(resumo=""), ["V1"])
caso("V1 removida não booleana", lambda d: entrada(d, "r2d8v6n1ja").update(removida="sim"), ["V1"])
caso("V1 protocolo antigo", lambda d: d.update(protocolo="dicionario/0.2"), ["V1"])
caso("V2 id duplicado", lambda d: entrada(d, "h5s1b7e2wq").update(id="p3x9m4c8tz"), ["V2", "M-SUC"])
caso("V2 id com espaço", lambda d: entrada(d, "r2d8v6n1ja").update(id="r2 d8"), ["V2", "V4"])
caso("V3 id sumiu", lambda d: d["entradas"].pop(), ["V3", "V4"], base=copy.deepcopy(EXEMPLO))
caso("V3 sem base e sem --primeira vira aviso", nada, [], primeira=False, aviso="V3 não executada")
caso("V4 id inexistente", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Ver [[zzz]]."), ["V4"])
caso("V4 ligação sem fechar", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Ver [[abc"), ["V4"])
caso("V4 escape é texto", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Sintaxe: \\[[id]]."), [])
caso("V5 item sem entrada", lambda d: d["universo"]["inventario"].append("config#nova"), ["V5"])
caso("V6 alvo fora do inventário", lambda d: entrada(d, "r2d8v6n1ja").update(alvo="src/x.js#f"), ["V5", "V6"])
caso("V7 inventário não é lista", lambda d: d["universo"].update(inventario="gerar"), ["V7"])

# Defeitos da issue #5
caso("#5 sucessores vazios", lambda d: entrada(d, "t9c4k2m6yr").update(sucessores=[]), ["M-SUC"])
caso("#5 sucessora de si mesma", lambda d: entrada(d, "t9c4k2m6yr").update(sucessores=["t9c4k2m6yr"]), ["M-SUC"])
caso("#5 [[ id ]] com espaços não é aparado",
     lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Ver [[ k7f2q9w3mx ]]."), ["V4"])
caso("#5 normalizacao como texto", lambda d: d["universo"].update(normalizacao="barras"), ["V5", "V6", "V7"])
caso("#5 modulos como texto", lambda d: d["conformidade"].update(modulos="M-FED"), ["V1"])
caso("#5 normalizacao com objeto", lambda d: d["universo"].update(normalizacao=[{"x": 1}]), ["V5", "V6", "V7"])
caso("#5 módulo sem versão", lambda d: d["conformidade"]["modulos"].append("M-FED"), ["V1"])
caso("#5 secoes sem M-PAG não são conferidas",
     lambda d: entrada(d, "r2d8v6n1ja").update(secoes={"exemplos": "[[nao-existe]]"}), [])


def com_mpag(d):
    d["conformidade"]["modulos"].append("M-PAG/0.3")
    entrada(d, "r2d8v6n1ja")["secoes"] = {"exemplos": "[[nao-existe]]"}


caso("#5 secoes com M-PAG são conferidas", com_mpag, ["V4"])

# M-SUC e M-FED
caso("M-SUC sucessores não textuais com ligação para a removida (achado no teste aleatório)",
     lambda d: entrada(d, "t9c4k2m6yr").update(sucessores=[True]), ["M-SUC"])
caso("M-SUC em entrada ativa", lambda d: entrada(d, "r2d8v6n1ja").update(sucessores=["k7f2q9w3mx"]), ["M-SUC"])
caso("sem M-SUC, sucessores é campo livre",
     lambda d: (d["conformidade"].update(modulos=[]), entrada(d, "r2d8v6n1ja").update(sucessores=[])), [])
caso("ligação externa sem M-FED", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="[[mini:abc]]"), ["V4"])


def fed(d):
    d["conformidade"]["modulos"].append("M-FED/0.3")
    d["federacao"] = {"mini": {"local": "miniabas.json"}}
    entrada(d, "r2d8v6n1ja")["resumo"] = "Ver [[mini:abc]]."


caso("ligação externa com M-FED", fed, [], aviso="não conferida")

# Linha de comando: códigos de saída (VF3, VF4)
tmp = tempfile.mkdtemp()
exemplo = os.path.join(AQUI, "exemplo.json")
script = os.path.join(AQUI, "verificar.py")


def saida(nome, args, esperado):
    global falhou
    p = subprocess.run([sys.executable, "-B", script] + args, capture_output=True, text=True)
    ok = p.returncode == esperado
    print(("ok    " if ok else "FALHA ") + nome + ("" if ok else "  -> código %d: %s" % (p.returncode, p.stderr.strip())))
    falhou += not ok


base = os.path.join(tmp, "base.json")
saida("#3 --base inexistente sem --primeira é erro", [exemplo, "--base", base], 2)
saida("primeira verificação grava a base", [exemplo, "--primeira", "--base", base, "--gravar-base"], 0)
saida("segunda verificação usa a base", [exemplo, "--base", base], 0)
quebrado = os.path.join(tmp, "quebrado.json")
with open(quebrado, "w", encoding="utf-8") as f:
    f.write("{ não é json")
saida("dicionário ilegível é erro", [quebrado, "--primeira"], 2)
ruim = copy.deepcopy(EXEMPLO)
ruim["universo"]["inventario"].append("config#nova")
nao_conforme = os.path.join(tmp, "nao_conforme.json")
with open(nao_conforme, "w", encoding="utf-8") as f:
    json.dump(ruim, f)
saida("não conforme sai com 1", [nao_conforme, "--primeira"], 1)

print("\n%s" % ("TODOS OS TESTES PASSARAM" if not falhou else "%d TESTE(S) FALHARAM" % falhou))
sys.exit(1 if falhou else 0)
