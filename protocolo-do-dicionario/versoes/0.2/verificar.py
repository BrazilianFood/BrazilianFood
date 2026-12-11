#!/usr/bin/env python3
"""Verificador de referência do Protocolo do Dicionário 0.2.

Confere as sete verificações do Núcleo (V1 a V7), emite os avisos e o
relatório de alteração em relação à linha de base. Usa só a biblioteca
padrão do Python 3.8+.

Uso:
    python verificar.py DICIONARIO.json
    python verificar.py DICIONARIO.json --base BASE.json
    python verificar.py DICIONARIO.json --base BASE.json --gravar-base
    python verificar.py DICIONARIO.json --json

--base         linha de base (último estado conforme). Sem ela, V3 passa sem comparação.
--gravar-base  se o dicionário for conforme, grava-o como nova linha de base em --base.
--json         escreve o resultado em JSON em vez de texto.

Código de saída: 0 conforme, 1 não conforme, 2 erro de leitura.
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict

PROTOCOLO = re.compile(r"^dicionario/0\.2(\.[0-9]+)?$")
RESERVADOS = re.compile(r"[\[\]|:\\\s]")
CAMPOS_A1 = ("id", "nome", "resumo", "alvo")
NORMALIZACOES = {
    "minusculas": lambda s: s.lower(),
    "barras": lambda s: s.replace("\\", "/"),
}
# Módulos cujos campos de texto este verificador sabe percorrer em busca de ligações.
# Ele não confere as demais regras desses módulos.
MODULOS_CONHECIDOS = set()
LIGACAO = re.compile(r"\[\[([^\[\]|]*)(?:\|((?:(?!\]\]).)*))?\]\]", re.S)


class Resultado:
    def __init__(self):
        self.falhas = defaultdict(list)  # código da verificação -> mensagens
        self.avisos = []
        self.relatorio = {}

    def falha(self, codigo, msg):
        self.falhas[codigo].append(msg)

    def aviso(self, msg):
        self.avisos.append(msg)

    @property
    def conforme(self):
        return not self.falhas


def eh_texto(v):
    return isinstance(v, str) and v.strip() != ""


def ativa(e):
    return e.get("removida") is not True


def textos_da_entrada(e):
    """Devolve (rótulo, texto) para cada campo de texto em que ligações valem (A3)."""
    if isinstance(e.get("resumo"), str):
        yield "resumo", e["resumo"]
    secoes = e.get("secoes")  # M-PAG
    if isinstance(secoes, dict):
        for k, v in secoes.items():
            if isinstance(v, str):
                yield "secoes." + k, v
    traducoes = e.get("traducoes")  # M-I18N
    if isinstance(traducoes, dict):
        for lang, t in traducoes.items():
            if isinstance(t, dict):
                for k in ("nome", "resumo"):
                    if isinstance(t.get(k), str):
                        yield "traducoes.%s.%s" % (lang, k), t[k]
    historico = e.get("historico")  # M-HIS
    if isinstance(historico, list):
        for i, h in enumerate(historico):
            if isinstance(h, dict) and isinstance(h.get("descricao"), str):
                yield "historico[%d].descricao" % i, h["descricao"]


def extrair_ligacoes(texto):
    """Devolve (ligações, malformadas). `\\[[` é texto literal (S2)."""
    ligacoes, malformadas = [], 0
    i = 0
    while True:
        j = texto.find("[[", i)
        if j < 0:
            break
        if j > 0 and texto[j - 1] == "\\":
            i = j + 2
            continue
        m = LIGACAO.match(texto, j)
        if m and m.group(1).strip():
            ligacoes.append(m.group(1).strip())
            i = m.end()
        else:
            malformadas += 1
            i = j + 2
    return ligacoes, malformadas


def verificar(doc, base=None):
    r = Resultado()

    if not isinstance(doc, dict):
        r.falha("V1", "o documento não é um objeto JSON")
        return r

    if not PROTOCOLO.match(str(doc.get("protocolo", ""))):
        r.falha("V1", "campo 'protocolo' ausente ou diferente de 'dicionario/0.2'")

    conformidade = doc.get("conformidade") or {}
    modulos = conformidade.get("modulos") or [] if isinstance(conformidade, dict) else []
    codigos = {str(m).split("/")[0] for m in modulos}
    for m in modulos:
        if str(m).split("/")[0] not in MODULOS_CONHECIDOS:
            r.aviso("módulo declarado '%s' não é conferido por este verificador" % m)

    # V7 · inventário concreto
    universo = doc.get("universo")
    inventario = None
    if not isinstance(universo, dict):
        r.falha("V7", "o universo não foi declarado")
    else:
        if not eh_texto(universo.get("descricao")):
            r.falha("V7", "o universo não tem descrição")
        inv = universo.get("inventario")
        if not isinstance(inv, list) or not all(eh_texto(x) for x in inv):
            r.falha("V7", "o inventário não é uma lista concreta de textos não vazios")
        else:
            inventario = inv

    normalizar = lambda s: s
    if isinstance(universo, dict):
        nomes = universo.get("normalizacao") or []
        funcs = []
        for n in nomes:
            if n in NORMALIZACOES:
                funcs.append(NORMALIZACOES[n])
            else:
                r.aviso("normalização '%s' desconhecida; foi ignorada" % n)

        def normalizar(s, funcs=funcs):
            for f in funcs:
                s = f(s)
            return s

    entradas = doc.get("entradas")
    if not isinstance(entradas, list):
        r.falha("V1", "o campo 'entradas' não é uma lista")
        entradas = []

    # V1 · estrutura
    validas = []
    for n, e in enumerate(entradas):
        rotulo = "entrada #%d" % (n + 1)
        if not isinstance(e, dict):
            r.falha("V1", "%s não é um objeto" % rotulo)
            continue
        if eh_texto(e.get("id")):
            rotulo = "entrada '%s'" % e["id"]
        faltam = [c for c in CAMPOS_A1 if not eh_texto(e.get(c))]
        if faltam:
            r.falha("V1", "%s: campo ausente, vazio ou não textual: %s" % (rotulo, ", ".join(faltam)))
        if "removida" in e and not isinstance(e["removida"], bool):
            r.falha("V1", "%s: 'removida' deve ser verdadeiro ou falso" % rotulo)
        if "sucessores" in e:
            if ativa(e):
                r.falha("V1", "%s: entrada ativa não pode indicar sucessores" % rotulo)
            elif not isinstance(e["sucessores"], list) or not all(eh_texto(s) for s in e["sucessores"]):
                r.falha("V1", "%s: 'sucessores' deve ser uma lista de ids" % rotulo)
        if eh_texto(e.get("id")):
            validas.append(e)

    # V2 · identificadores
    contagem = Counter(e["id"] for e in validas)
    for i, c in contagem.items():
        if c > 1:
            r.falha("V2", "o id '%s' é usado por %d entradas" % (i, c))
        if RESERVADOS.search(i):
            r.falha("V2", "o id '%s' contém caractere reservado ([ ] | : \\ ou espaço)" % i)
    por_id = {e["id"]: e for e in validas}

    # V3 · perenidade
    base_por_id = {}
    if base is not None:
        for e in base.get("entradas", []) if isinstance(base, dict) else []:
            if isinstance(e, dict) and eh_texto(e.get("id")):
                base_por_id[e["id"]] = e
        for i in base_por_id:
            if i not in por_id:
                r.falha("V3", "o id '%s' existia na linha de base e sumiu" % i)

    # V4 · resolução
    federacao = doc.get("federacao") if isinstance(doc.get("federacao"), dict) else {}
    for e in validas:
        for campo, texto in textos_da_entrada(e):
            ligs, mal = extrair_ligacoes(texto)
            if mal:
                r.falha("V4", "entrada '%s', %s: %d ligação(ões) malformada(s)" % (e["id"], campo, mal))
            for alvo_id in ligs:
                if ":" in alvo_id:
                    prefixo = alvo_id.split(":", 1)[0]
                    if "M-FED" not in codigos:
                        r.falha("V4", "entrada '%s', %s: ligação externa [[%s]] sem o módulo M-FED" % (e["id"], campo, alvo_id))
                    elif prefixo not in federacao:
                        r.falha("V4", "entrada '%s', %s: prefixo '%s' não declarado em 'federacao'" % (e["id"], campo, prefixo))
                    else:
                        r.aviso("entrada '%s': ligação externa [[%s]] não conferida por este verificador" % (e["id"], alvo_id))
                    continue
                destino = por_id.get(alvo_id)
                if destino is None:
                    r.falha("V4", "entrada '%s', %s: [[%s]] não existe" % (e["id"], campo, alvo_id))
                elif not ativa(destino):
                    suc = destino.get("sucessores") or []
                    extra = "; sucessores: " + ", ".join(suc) if suc else ""
                    r.aviso("entrada '%s' liga para a entrada removida '%s'%s" % (e["id"], alvo_id, extra))
        for s in e.get("sucessores") or []:
            if isinstance(s, str) and s not in por_id:
                r.falha("V4", "entrada '%s': sucessor '%s' não existe" % (e["id"], s))

    # V5 e V6 · cobertura e órfãos
    if inventario is not None:
        inv_norm = {normalizar(x) for x in inventario}
        alvos_ativos = defaultdict(list)
        for e in validas:
            if ativa(e) and eh_texto(e.get("alvo")):
                alvos_ativos[normalizar(e["alvo"])].append(e["id"])
        for item in inventario:
            if normalizar(item) not in alvos_ativos:
                r.falha("V5", "o item do inventário '%s' não tem entrada ativa" % item)
        for e in validas:
            if ativa(e) and eh_texto(e.get("alvo")) and normalizar(e["alvo"]) not in inv_norm:
                r.falha("V6", "a entrada ativa '%s' tem alvo fora do inventário: '%s'" % (e["id"], e["alvo"]))
        for alvo, ids in alvos_ativos.items():
            if len(ids) > 1:
                r.aviso("o alvo '%s' tem %d entradas ativas: %s" % (alvo, len(ids), ", ".join(ids)))

    # Relatório de alteração
    if base is not None:
        criadas, alteradas, removidas, reativadas = [], [], [], []
        for i, e in por_id.items():
            antes = base_por_id.get(i)
            if antes is None:
                criadas.append(i)
            elif antes != e:
                if ativa(antes) and not ativa(e):
                    removidas.append(i)
                elif not ativa(antes) and ativa(e):
                    reativadas.append(i)
                else:
                    alteradas.append(i)
        r.relatorio = {"criadas": criadas, "alteradas": alteradas, "removidas": removidas, "reativadas": reativadas}

    return r


NOMES = {
    "V1": "Estrutura", "V2": "Identificadores", "V3": "Perenidade", "V4": "Resolução",
    "V5": "Cobertura", "V6": "Órfãos", "V7": "Inventário concreto",
}


def imprimir(r, saida=sys.stdout):
    for codigo in sorted(NOMES):
        msgs = r.falhas.get(codigo, [])
        print("%s %s · %s" % ("✗" if msgs else "✓", codigo, NOMES[codigo]), file=saida)
        for m in msgs:
            print("    - " + m, file=saida)
    if r.avisos:
        print("\nAvisos:", file=saida)
        for a in r.avisos:
            print("    - " + a, file=saida)
    if r.relatorio:
        print("\nRelatório de alteração:", file=saida)
        for k, v in r.relatorio.items():
            print("    %s: %s" % (k, ", ".join(v) if v else "nenhuma"), file=saida)
    print("\nResultado: %s" % ("CONFORME" if r.conforme else "NÃO CONFORME"), file=saida)


def carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    p = argparse.ArgumentParser(description="Verificador do Protocolo do Dicionário 0.2")
    p.add_argument("dicionario")
    p.add_argument("--base")
    p.add_argument("--gravar-base", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    try:
        doc = carregar(a.dicionario)
    except (OSError, ValueError) as ex:
        print("Erro ao ler %s: %s" % (a.dicionario, ex), file=sys.stderr)
        return 2
    base = None
    if a.base:
        try:
            base = carregar(a.base)
        except FileNotFoundError:
            base = None  # primeira verificação: ainda não há linha de base
        except (OSError, ValueError) as ex:
            print("Erro ao ler a linha de base %s: %s" % (a.base, ex), file=sys.stderr)
            return 2

    r = verificar(doc, base)

    if a.json:
        json.dump({"conforme": r.conforme, "falhas": r.falhas, "avisos": r.avisos, "relatorio": r.relatorio},
                  sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        imprimir(r)

    if a.gravar_base:
        if not a.base:
            print("--gravar-base precisa de --base", file=sys.stderr)
            return 2
        if r.conforme:
            with open(a.base, "w", encoding="utf-8") as f:
                json.dump(doc, f, ensure_ascii=False, indent=2)
                f.write("\n")
    return 0 if r.conforme else 1


if __name__ == "__main__":
    sys.exit(main())
