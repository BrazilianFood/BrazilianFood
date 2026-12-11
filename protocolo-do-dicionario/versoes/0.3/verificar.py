#!/usr/bin/env python3
"""Verificador de referência do Protocolo do Dicionário 0.3.

Confere as sete verificações do Núcleo (V1 a V7) e o módulo M-SUC, emite os
avisos, a cobertura do inventário e o relatório de alteração em relação à
linha de base. Usa só a biblioteca padrão do Python 3.8+.

Uso:
    python verificar.py DICIONARIO.json --primeira
    python verificar.py DICIONARIO.json --base BASE.json
    python verificar.py DICIONARIO.json --base BASE.json --gravar-base
    python verificar.py DICIONARIO.json --primeira --base BASE.json --gravar-base
    python verificar.py DICIONARIO.json --json

--base         linha de base: o último export publicado do dicionário (seção 8).
--primeira     declara que é a primeira verificação: não há linha de base (VF3).
--gravar-base  se o dicionário for conforme, grava-o como linha de base em --base.
--json         escreve o resultado em JSON.

Sem --base nem --primeira, a V3 não é executada, e isso aparece como aviso.
Com --base apontando para um arquivo que não existe e sem --primeira, o
resultado é erro (código 2), e não "conforme".

Código de saída (VF4): 0 conforme, 1 não conforme, 2 erro do verificador.
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict

PROTOCOLO = re.compile(r"^dicionario/0\.3(\.[0-9]+)?$")
MODULO = re.compile(r"^[^\s/]+/[^\s/]+$")
RESERVADOS = re.compile(r"[\[\]|:\\\s]")
CAMPOS_A1 = ("id", "nome", "resumo", "alvo")
NORMALIZACOES = {
    "minusculas": lambda s: s.lower(),
    "barras": lambda s: s.replace("\\", "/"),
}
# Módulos conferidos por inteiro por este verificador.
CONFERIDOS = {"M-SUC"}
# Módulos dos quais este verificador só percorre os campos de texto (ligações).
SO_TEXTOS = {"M-PAG", "M-I18N", "M-HIS"}
NOMES = {
    "V1": "Estrutura", "V2": "Identificadores", "V3": "Perenidade", "V4": "Resolução",
    "V5": "Cobertura", "V6": "Órfãos", "V7": "Universo", "M-SUC": "Sucessão",
}


class ErroDoVerificador(Exception):
    """Erro da ferramenta, e não do dicionário (VF4)."""


class Resultado:
    def __init__(self):
        self.falhas = defaultdict(list)
        self.avisos = []
        self.relatorio = {}
        self.cobertura = None
        self.v3_executada = False
        self.verificacoes = ["V1", "V2", "V3", "V4", "V5", "V6", "V7"]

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


def textos_da_entrada(e, modulos):
    """(rótulo, texto) de cada campo em que ligações valem: o resumo e os
    campos de texto dos módulos declarados (A3, VF2)."""
    if isinstance(e.get("resumo"), str):
        yield "resumo", e["resumo"]
    if "M-PAG" in modulos and isinstance(e.get("secoes"), dict):
        for k, v in e["secoes"].items():
            if isinstance(v, str):
                yield "secoes." + k, v
    if "M-I18N" in modulos and isinstance(e.get("traducoes"), dict):
        for lang, t in e["traducoes"].items():
            if isinstance(t, dict):
                for k in ("nome", "resumo"):
                    if isinstance(t.get(k), str):
                        yield "traducoes.%s.%s" % (lang, k), t[k]
    if "M-HIS" in modulos and isinstance(e.get("historico"), list):
        for i, h in enumerate(e["historico"]):
            if isinstance(h, dict) and isinstance(h.get("descricao"), str):
                yield "historico[%d].descricao" % i, h["descricao"]


def extrair_ligacoes(texto):
    """Devolve (alvos, malformadas). `\\[[` é texto literal (S2).
    O alvo é devolvido exatamente como escrito, sem aparar (VF5)."""
    alvos, malformadas = [], 0
    i = 0
    while True:
        j = texto.find("[[", i)
        if j < 0:
            return alvos, malformadas
        if j > 0 and texto[j - 1] == "\\":
            i = j + 2
            continue
        fim = texto.find("]]", j + 2)
        if fim < 0:
            malformadas += 1
            return alvos, malformadas
        dentro = texto[j + 2:fim]
        alvo = dentro.split("|", 1)[0]
        if alvo == "" or "[" in alvo or "]" in alvo:
            malformadas += 1
        else:
            alvos.append(alvo)
        i = fim + 2


def ler_modulos(doc, r):
    """Confere a forma de `conformidade` (S7) e devolve os códigos declarados."""
    if "conformidade" not in doc:
        return set()
    c = doc["conformidade"]
    if not isinstance(c, dict):
        r.falha("V1", "'conformidade' deve ser um objeto")
        return set()
    if "perfil" in c and not eh_texto(c["perfil"]):
        r.falha("V1", "'conformidade.perfil' deve ser um texto não vazio")
    modulos = c.get("modulos", [])
    if not isinstance(modulos, list):
        r.falha("V1", "'conformidade.modulos' deve ser uma lista, e não %s" % type(modulos).__name__)
        return set()
    codigos = set()
    for m in modulos:
        if not isinstance(m, str) or not MODULO.match(m):
            r.falha("V1", "módulo declarado %r não está no formato CÓDIGO/versão" % (m,))
            continue
        codigos.add(m.split("/")[0])
    for m in sorted(codigos):
        if m in SO_TEXTOS:
            r.aviso("módulo %s: só as ligações dos seus campos de texto foram conferidas" % m)
        elif m not in CONFERIDOS and m != "M-FED":
            r.aviso("módulo %s não é conferido por este verificador" % m)
    return codigos


def ler_universo(doc, r):
    """V7. Devolve (inventário ou None, função de normalização)."""
    identidade = lambda s: s
    u = doc.get("universo")
    if not isinstance(u, dict):
        r.falha("V7", "o universo não foi declarado ou não é um objeto")
        return None, identidade
    if not eh_texto(u.get("descricao")):
        r.falha("V7", "o universo não tem descrição")
    if "fonte" in u and u["fonte"] not in ("manual", "gerado"):
        r.falha("V7", "'universo.fonte' deve ser 'manual' ou 'gerado'")
    inventario = u.get("inventario")
    if not isinstance(inventario, list) or not all(eh_texto(x) for x in inventario):
        r.falha("V7", "o inventário não é uma lista concreta de textos não vazios")
        inventario = None
    nomes = u.get("normalizacao", [])
    if not isinstance(nomes, list):
        r.falha("V7", "'universo.normalizacao' deve ser uma lista, e não %s" % type(nomes).__name__)
        return inventario, identidade
    funcs = []
    for n in nomes:
        if not eh_texto(n):
            r.falha("V7", "normalização %r não é um nome" % (n,))
        elif n in NORMALIZACOES:
            funcs.append(NORMALIZACOES[n])
        elif "/" in n:
            r.aviso("normalização de extensão '%s' não é conhecida; foi ignorada" % n)
        else:
            r.falha("V7", "normalização '%s' não existe no protocolo (extensões usam 'dono/nome')" % n)

    def normalizar(s):
        for f in funcs:
            s = f(s)
        return s
    return inventario, normalizar


def verificar(doc, base=None, primeira=False):
    r = Resultado()
    if not isinstance(doc, dict):
        r.falha("V1", "o documento não é um objeto JSON")
        return r
    if not isinstance(doc.get("protocolo"), str) or not PROTOCOLO.match(doc["protocolo"]):
        r.falha("V1", "campo 'protocolo' ausente ou diferente de 'dicionario/0.3'")

    modulos = ler_modulos(doc, r)
    if "M-SUC" in modulos:
        r.verificacoes.append("M-SUC")
    inventario, normalizar = ler_universo(doc, r)

    entradas = doc.get("entradas")
    if not isinstance(entradas, list):
        r.falha("V1", "o campo 'entradas' não é uma lista")
        entradas = []

    # V1 · estrutura das entradas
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
            r.falha("V1", "%s: 'removida' deve ser true ou false" % rotulo)
        if eh_texto(e.get("id")):
            validas.append(e)

    # V2 · identificadores
    for i, c in Counter(e["id"] for e in validas).items():
        if c > 1:
            r.falha("V2", "o id '%s' é usado por %d entradas" % (i, c))
        if RESERVADOS.search(i):
            r.falha("V2", "o id %r contém caractere reservado ([ ] | : \\ ou espaço)" % i)
    por_id = {e["id"]: e for e in validas}

    # V3 · perenidade
    base_por_id = {}
    if base is not None:
        r.v3_executada = True
        b = base.get("entradas") if isinstance(base, dict) else None
        if not isinstance(b, list):
            raise ErroDoVerificador("a linha de base não tem uma lista 'entradas'")
        for e in b:
            if isinstance(e, dict) and eh_texto(e.get("id")):
                base_por_id[e["id"]] = e
        for i in base_por_id:
            if i not in por_id:
                r.falha("V3", "o id '%s' existia na linha de base e sumiu" % i)
    elif primeira:
        r.v3_executada = True
    else:
        r.aviso("V3 não executada: indique a linha de base (--base) ou declare a primeira verificação (--primeira)")

    # M-SUC · sucessão
    if "M-SUC" in modulos:
        for e in validas:
            if "sucessores" not in e:
                continue
            s = e["sucessores"]
            if ativa(e):
                r.falha("M-SUC", "entrada '%s': só entradas removidas têm sucessores" % e["id"])
            elif not isinstance(s, list) or not s or not all(eh_texto(x) for x in s):
                r.falha("M-SUC", "entrada '%s': 'sucessores' deve ser uma lista não vazia de ids" % e["id"])
            else:
                for x in s:
                    if x == e["id"]:
                        r.falha("M-SUC", "entrada '%s' é sucessora de si mesma" % e["id"])
                    elif x not in por_id:
                        r.falha("M-SUC", "entrada '%s': sucessor '%s' não existe" % (e["id"], x))

    # V4 · resolução
    federacao = doc.get("federacao") if isinstance(doc.get("federacao"), dict) else {}
    for e in validas:
        for campo, texto in textos_da_entrada(e, modulos):
            alvos, mal = extrair_ligacoes(texto)
            if mal:
                r.falha("V4", "entrada '%s', %s: %d ligação(ões) malformada(s)" % (e["id"], campo, mal))
            for a in alvos:
                if ":" in a and not re.search(r"[\s\[\]|\\]", a):
                    prefixo = a.split(":", 1)[0]
                    if "M-FED" not in modulos:
                        r.falha("V4", "entrada '%s', %s: ligação externa [[%s]] sem o módulo M-FED" % (e["id"], campo, a))
                    elif prefixo not in federacao:
                        r.falha("V4", "entrada '%s', %s: prefixo '%s' não declarado em 'federacao'" % (e["id"], campo, prefixo))
                    else:
                        r.aviso("entrada '%s': ligação externa [[%s]] não conferida por este verificador" % (e["id"], a))
                    continue
                destino = por_id.get(a)
                if destino is None:
                    motivo = "contém caractere reservado" if RESERVADOS.search(a) else "não existe"
                    r.falha("V4", "entrada '%s', %s: [[%s]] %s" % (e["id"], campo, a, motivo))
                elif not ativa(destino):
                    suc = destino.get("sucessores") if "M-SUC" in modulos else None
                    validos = isinstance(suc, list) and suc and all(isinstance(x, str) for x in suc)
                    extra = "; sucessores: " + ", ".join(suc) if validos else ""
                    r.aviso("entrada '%s' liga para a entrada removida '%s'%s" % (e["id"], a, extra))

    # V5 e V6 · cobertura e órfãos
    if inventario is not None:
        inv_norm = {normalizar(x) for x in inventario}
        alvos_ativos = defaultdict(list)
        for e in validas:
            if ativa(e) and eh_texto(e.get("alvo")):
                alvos_ativos[normalizar(e["alvo"])].append(e["id"])
        cobertos = 0
        for item in inventario:
            if normalizar(item) in alvos_ativos:
                cobertos += 1
            else:
                r.falha("V5", "o item do inventário '%s' não tem entrada ativa" % item)
        r.cobertura = (cobertos, len(inventario))
        for e in validas:
            if ativa(e) and eh_texto(e.get("alvo")) and normalizar(e["alvo"]) not in inv_norm:
                r.falha("V6", "a entrada ativa '%s' tem alvo fora do inventário: '%s'" % (e["id"], e["alvo"]))
        for alvo, ids in alvos_ativos.items():
            if len(ids) > 1:
                r.aviso("o alvo '%s' tem %d entradas ativas: %s" % (alvo, len(ids), ", ".join(ids)))

    # Relatório de alteração
    if base is not None:
        rel = {"criadas": [], "alteradas": [], "removidas": [], "reativadas": []}
        for i, e in por_id.items():
            antes = base_por_id.get(i)
            if antes is None:
                rel["criadas"].append(i)
            elif antes != e:
                if ativa(antes) and not ativa(e):
                    rel["removidas"].append(i)
                elif not ativa(antes) and ativa(e):
                    rel["reativadas"].append(i)
                else:
                    rel["alteradas"].append(i)
        r.relatorio = rel
    return r


def texto_cobertura(r):
    if r.cobertura is None:
        return None
    c, t = r.cobertura
    pct = 100.0 if t == 0 else 100.0 * c / t
    return "%d de %d itens (%.0f%%)" % (c, t, pct)


def imprimir(r):
    for codigo in r.verificacoes:
        msgs = r.falhas.get(codigo, [])
        if codigo == "V3" and not r.v3_executada:
            marca = "–"
        else:
            marca = "✗" if msgs else "✓"
        print("%s %s · %s" % (marca, codigo, NOMES[codigo]))
        for m in msgs:
            print("    - " + m)
    if r.avisos:
        print("\nAvisos:")
        for a in r.avisos:
            print("    - " + a)
    cob = texto_cobertura(r)
    if cob:
        print("\nCobertura do inventário: " + cob)
    if r.relatorio:
        print("\nRelatório de alteração:")
        for k, v in r.relatorio.items():
            print("    %s: %s" % (k, ", ".join(v) if v else "nenhuma"))
    print("\nResultado: %s" % ("CONFORME" if r.conforme else "NÃO CONFORME"))


def carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def erro(msg):
    print("ERRO DO VERIFICADOR: " + msg, file=sys.stderr)
    return 2


def main(argv=None):
    p = argparse.ArgumentParser(description="Verificador do Protocolo do Dicionário 0.3")
    p.add_argument("dicionario")
    p.add_argument("--base")
    p.add_argument("--primeira", action="store_true")
    p.add_argument("--gravar-base", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    if a.gravar_base and not a.base:
        return erro("--gravar-base precisa de --base")
    try:
        doc = carregar(a.dicionario)
    except (OSError, ValueError) as ex:
        return erro("não foi possível ler %s: %s" % (a.dicionario, ex))

    base = None
    if a.base and not a.primeira:
        try:
            base = carregar(a.base)
        except FileNotFoundError:
            return erro("a linha de base %s não existe. Se esta é a primeira verificação, use --primeira (VF3)." % a.base)
        except (OSError, ValueError) as ex:
            return erro("não foi possível ler a linha de base %s: %s" % (a.base, ex))

    try:
        r = verificar(doc, base, primeira=a.primeira)
    except ErroDoVerificador as ex:
        return erro(str(ex))
    except Exception as ex:  # VF4: falha interna nunca vira "não conforme"
        return erro("falha interna (%s: %s)" % (type(ex).__name__, ex))

    if a.json:
        json.dump({
            "conforme": r.conforme,
            "falhas": r.falhas,
            "avisos": r.avisos,
            "v3_executada": r.v3_executada,
            "cobertura": None if r.cobertura is None else {"cobertos": r.cobertura[0], "total": r.cobertura[1]},
            "relatorio": r.relatorio,
        }, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        imprimir(r)

    if a.gravar_base and r.conforme:
        try:
            with open(a.base, "w", encoding="utf-8") as f:
                json.dump(doc, f, ensure_ascii=False, indent=2)
                f.write("\n")
        except OSError as ex:
            return erro("não foi possível gravar a linha de base: %s" % ex)
    return 0 if r.conforme else 1


if __name__ == "__main__":
    sys.exit(main())
