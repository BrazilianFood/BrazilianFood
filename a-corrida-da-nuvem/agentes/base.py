# -*- coding: utf-8 -*-
"""Infraestrutura comum dos agentes: caminhos, configuração, cache por hash e registro.

Cada agente lê entradas bem definidas e escreve saídas em saida/<agente>/. O manifesto
(saida/manifesto.json) guarda o hash das entradas de cada cena por agente; um agente só
refaz uma cena quando esse hash muda. Assim, alterar uma frase refaz só aquela cena.
"""
import hashlib, json, os, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "saida")
ROTEIRO = os.path.join(RAIZ, "roteiro")


def caminho(*partes):
    p = os.path.join(SAIDA, *partes)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def config():
    with open(os.path.join(RAIZ, "config.json"), encoding="utf-8") as f:
        return json.load(f)


def ler_json(p, padrao=None):
    if not os.path.exists(p):
        return padrao
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def gravar_json(p, dados):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(tmp, p)


def impressao(*objs):
    """Hash estável das entradas de uma etapa."""
    h = hashlib.sha1()
    for o in objs:
        h.update(json.dumps(o, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return h.hexdigest()[:16]


class Manifesto:
    ARQ = os.path.join(SAIDA, "manifesto.json")

    def __init__(self):
        self.dados = ler_json(self.ARQ, {})

    def precisa(self, agente, chave, hash_atual, arquivo):
        antigo = self.dados.get(agente, {}).get(chave)
        return antigo != hash_atual or not os.path.exists(arquivo)

    def marcar(self, agente, chave, hash_atual):
        self.dados.setdefault(agente, {})[chave] = hash_atual
        gravar_json(self.ARQ, self.dados)


def log(agente, msg):
    print(f"[{time.strftime('%H:%M:%S')}] {agente:>12} | {msg}", flush=True)
