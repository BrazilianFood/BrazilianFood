#!/usr/bin/env python3
"""Verificador de referência do Protocolo do Dicionário Atômico 0.5.

Confere documentos `dicionario-atomico/0.5` e `dicionario-atomico/0.5.N`.
Para documentos 0.4, use o verificador da 0.4.1.

Confere as sete verificações do Núcleo (V1 a V7), as regras de I-JSON de S1,
as normalizações (N1 a N4) e as regras de documento dos módulos oficiais 0.4
que se conferem no próprio arquivo. Emite os avisos, a cobertura do inventário e o relatório de alteração
em relação à linha de base. Usa só a biblioteca padrão do Python 3.8+.

Uso:
    python verificar.py DICIONARIO.json --primeira
    python verificar.py DICIONARIO.json --base BASE.json
    python verificar.py DICIONARIO.json --base BASE.json --gravar-base
    python verificar.py DICIONARIO.json --primeira --base BASE.json --gravar-base
    python verificar.py DICIONARIO.json --base BASE.json --json

--base         linha de base: o último export publicado em que só V5 pode ter
               falhado (seção 9).
--primeira     declara que é a primeira verificação: não há linha de base (VF3).
--gravar-base  se nenhuma verificação além de V5 falhar, grava o dicionário
               como linha de base em --base. Assim a linha de base existe também
               durante a adoção.
--json         escreve o resultado em JSON.

Sem --base nem --primeira, o resultado é erro (código 2), porque a falta de
linha de base precisa ser declarada (VF1, VF3).

Código de saída (VF4): 0 conforme, 1 não conforme, 2 erro do verificador.
Um caractere que o Unicode do Python usado não conhece, num texto que precisa
ser normalizado ou conferido em NFC, também é erro do verificador (VF8).
A saída é sempre em UTF-8, qualquer que seja a codificação do console.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

IDENTIFICADOR = "dicionario-atomico"
VERSAO = "0.5"
VERSAO_MODULOS = "0.4"  # os módulos oficiais continuam na 0.4 (seção 10)
VERSAO_UNICODE = "18.0"  # seção 0
PROTOCOLO = re.compile(r"^dicionario-atomico/0\.5(\.[0-9]+)?$")
FORMA_PROTOCOLO = re.compile(r"^[^\s/]+/[^\s/]+$")
MODULO = re.compile(r"^[^\s/]+/[^\s/]+$")

# Propriedade White_Space do Unicode (seção 0).
ESPACOS = frozenset(
    "\u0009\u000a\u000b\u000c\u000d \u0085  "
    "           "
    "    　"
)
RESERVADOS = frozenset("[]|:\\") | ESPACOS
# Propriedade Default_Ignorable_Code_Point do Unicode (seção 0, "invisível").
# A biblioteca padrão do Python não expõe essa propriedade.
INVISIVEIS = (
    (0x00AD, 0x00AD), (0x034F, 0x034F), (0x061C, 0x061C), (0x115F, 0x1160),
    (0x17B4, 0x17B5), (0x180B, 0x180F), (0x200B, 0x200F), (0x202A, 0x202E),
    (0x2060, 0x206F), (0x3164, 0x3164), (0xFE00, 0xFE0F), (0xFEFF, 0xFEFF),
    (0xFFA0, 0xFFA0), (0xFFF0, 0xFFF8), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A),
    (0xE0000, 0xE0FFF),
)
MAIOR_INTEIRO = 2 ** 53 - 1  # S1: inteiros entre -(2^53-1) e 2^53-1
QUEBRAS = frozenset("\n\r\u0085  ")  # S2
CAMPOS_A1 = ("id", "nome", "resumo", "alvo")
NORMALIZACOES = {  # N1
    "barras": lambda s: s.replace("\\", "/"),
    "minusculas": lambda s: s.lower(),  # mapeamento padrão do Unicode, sem idioma
    "nfc": lambda s: unicodedata.normalize("NFC", s),
}
MODULOS_OFICIAIS = {
    "M-PAG", "M-CAT", "M-IDX", "M-HIS", "M-SUC", "M-COD",
    "M-GLO", "M-NAV", "M-MIN", "M-FLX", "M-I18N", "M-FED",
}
DEPENDENCIAS = {"M-MIN": ("M-NAV",)}  # MOD5
# Módulos cujas regras são todas de exibição: nada a conferir no documento.
SO_EXIBICAO = {"M-IDX", "M-NAV", "M-MIN"}
# Regras de documento que precisam de algo fora do arquivo.
PARCIAIS = {
    "M-COD": "COD2 e COD3 não conferidas (precisam do código e do gerador)",
    "M-GLO": "GLO1 não conferida (precisa do texto da aplicação)",
}
CHAVES_PAG = ("sintaxe", "descricao", "parametros", "estados", "exemplos", "detalhes", "ver_tambem")
PORTADORAS_PAG = ("descricao", "parametros", "estados", "detalhes", "ver_tambem")  # PAG4
TIPOS_HIS = ("criacao", "alteracao", "remocao", "reativacao")
DATA_HIS = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}([Tt ][0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?([Zz]|[+-][0-9]{2}:[0-9]{2}))?$")
BCP47 = re.compile(r"^[A-Za-z]{2,8}(-[A-Za-z0-9]{1,8})*$")
SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")

NOMES = {
    "V1": "Estrutura", "V2": "Identificadores", "V3": "Perenidade", "V4": "Resolução",
    "V5": "Cobertura", "V6": "Órfãos", "V7": "Universo",
    "M-PAG": "Página Padrão", "M-CAT": "Categorias", "M-HIS": "Histórico",
    "M-SUC": "Sucessão", "M-COD": "Vínculo com código", "M-GLO": "Glosas",
    "M-FLX": "Fluxogramas", "M-I18N": "Idiomas", "M-FED": "Federação",
    "M-MIN": "Ligação com Miniabas",
}


class ErroDoVerificador(Exception):
    """Erro da ferramenta, e não do dicionário (VF4)."""


class Resultado:
    def __init__(self):
        self.falhas = defaultdict(list)
        self.avisos = []
        self.relatorio = {}
        self.cobertura = None
        self.nao_executadas = set()
        self.verificacoes = ["V1", "V2", "V3", "V4", "V5", "V6", "V7"]

    def falha(self, codigo, msg):
        self.falhas[codigo].append(msg)

    def aviso(self, msg):
        self.avisos.append(msg)

    @property
    def conforme(self):
        return not self.falhas

    @property
    def so_cobertura(self):
        """Nenhuma falha além de V5: pode virar linha de base (seção 9)."""
        return set(self.falhas) <= {"V5"}


def eh_texto(v):
    """Texto com pelo menos um caractere que não é espaço em branco."""
    return isinstance(v, str) and any(c not in ESPACOS for c in v)


def invisivel(c):
    n = ord(c)
    return any(a <= n <= b for a, b in INVISIVEIS)


def eh_texto_a1(v):
    """Texto com pelo menos um caractere que não é espaço em branco nem invisível (A1)."""
    return isinstance(v, str) and any(c not in ESPACOS and not invisivel(c) for c in v)


def nao_caractere(n):
    """U+FDD0 a U+FDEF e os dois últimos pontos de código de cada plano (S1)."""
    return 0xFDD0 <= n <= 0xFDEF or (n & 0xFFFE) == 0xFFFE


def nao_atribuido(s):
    """Primeiro caractere de `s` que não está atribuído no Unicode do Python (VF8).
    Substitutos isolados e não caracteres já falham em V1 (S1) e não contam aqui."""
    for c in s:
        if unicodedata.category(c) == "Cn" and not nao_caractere(ord(c)):
            return c
    return None


def conferir_atribuidos(s, onde):
    c = nao_atribuido(s)
    if c is not None:
        raise ErroDoVerificador(
            "%s tem o caractere U+%04X, que não está atribuído no Unicode %s, o deste Python. "
            "O protocolo usa o Unicode %s; use um Python mais novo (VF8)"
            % (onde, ord(c), unicodedata.unidata_version, VERSAO_UNICODE))


def tem_reservado(s):
    return any(c in RESERVADOS for c in s)


def ativa(e):
    return e.get("removida") is not True


def sem_historico(e):
    return {k: v for k, v in e.items() if k != "historico"}


# ---------------------------------------------------------------- conformidade

def ler_modulos(doc, r):
    """Confere a forma de `conformidade` (S7). Devolve os códigos declarados
    na versão VERSAO_MODULOS, que este verificador conhece."""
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
    conhecidos, todos = set(), set()
    for m in modulos:
        if not isinstance(m, str) or not MODULO.match(m):
            r.falha("V1", "módulo declarado %r não está no formato CÓDIGO/versão" % (m,))
            continue
        codigo, versao = m.split("/")
        todos.add(codigo)
        if codigo in MODULOS_OFICIAIS and versao == VERSAO_MODULOS:
            conhecidos.add(codigo)
        else:
            r.aviso("módulo %s não é conferido por este verificador" % m)
    for m in sorted(conhecidos):
        for dep in DEPENDENCIAS.get(m, ()):
            if dep not in todos:
                r.falha(m, "%s depende de %s, que não foi declarado (MOD5)" % (m, dep))
        if m in SO_EXIBICAO:
            r.aviso("módulo %s: as regras são de exibição e não se conferem no documento" % m)
        elif m in PARCIAIS:
            r.aviso("módulo %s: %s" % (m, PARCIAIS[m]))
    return conhecidos


# ------------------------------------------------------------- universo, N1-N4

def ler_universo(doc, r):
    """V7 e N1-N3. Devolve (inventário ou None, função de normalização ou None)."""
    u = doc.get("universo")
    if not isinstance(u, dict):
        r.falha("V7", "o universo não foi declarado ou não é um objeto")
        return None, None
    if not eh_texto(u.get("descricao")):
        r.falha("V7", "o universo não tem descrição")
    if "fonte" in u and u["fonte"] not in ("manual", "gerado"):
        r.falha("V7", "'universo.fonte' deve ser 'manual' ou 'gerado'")
    if "gerador" in u and not eh_texto(u["gerador"]):
        r.falha("V7", "'universo.gerador' deve ser um texto")
    inventario = u.get("inventario")
    if not isinstance(inventario, list) or not all(eh_texto(x) for x in inventario):
        r.falha("V7", "o inventário não é uma lista concreta de textos não vazios")
        inventario = None
    nomes = u.get("normalizacao", [])
    if not isinstance(nomes, list):
        r.falha("V7", "'universo.normalizacao' deve ser uma lista, e não %s" % type(nomes).__name__)
        return inventario, None
    funcs, valida, desconhecidas = [], True, []
    for n in nomes:
        if not eh_texto(n):
            r.falha("V7", "normalização %r não é um nome" % (n,))
            valida = False
        elif n in NORMALIZACOES:
            funcs.append(NORMALIZACOES[n])
        elif "/" in n:
            desconhecidas.append(n)
        else:
            r.falha("V7", "normalização '%s' não existe no protocolo (extensões usam 'dono/nome', N2)" % n)
            valida = False
    textos = [x for x in nomes if isinstance(x, str)]
    if len(set(textos)) != len(textos):
        r.falha("V7", "'universo.normalizacao' repete uma normalização")
        valida = False
    if "nfc" in nomes and nomes[-1] != "nfc":
        r.aviso("a normalização 'nfc' deveria vir por último (N1)")
    if desconhecidas and valida and inventario is not None:
        # N3: sem a normalização, V5 e V6 não podem ser executadas.
        raise ErroDoVerificador(
            "normalização desconhecida por este verificador: %s. V5 e V6 não podem ser "
            "executadas sem ela (N3)" % ", ".join(desconhecidas))
    if not valida:
        return inventario, None

    def normalizar(s):
        for f in funcs:
            s = f(s)
        return s
    normalizar.declaradas = bool(funcs)
    return inventario, normalizar


# ------------------------------------------------------------------ ligações

def extrair_ligacoes(texto):
    """S2. Devolve (destinos, malformadas). `\\[[` é texto literal.
    O destino é devolvido exatamente como escrito, sem aparar (VF5).
    Cada malformada é devolvida como (trecho, motivo)."""
    destinos, malformadas = [], []
    i = 0
    while True:
        j = texto.find("[[", i)
        if j < 0:
            return destinos, malformadas
        if j > 0 and texto[j - 1] == "\\":
            i = j + 2
            continue
        fim = texto.find("]]", j + 2)
        quebra = next((k for k in range(j + 2, len(texto) if fim < 0 else fim) if texto[k] in QUEBRAS), None)
        if fim < 0 or quebra is not None:
            ate = quebra if quebra is not None else len(texto)
            malformadas.append((texto[j:ate][:40], "sem ']]' na mesma linha"))
            if quebra is None:
                return destinos, malformadas
            i = quebra + 1
            continue
        dentro = texto[j + 2:fim]
        destino = dentro.split("|", 1)[0]
        prefixo, _, ident = destino.rpartition(":") if ":" in destino else ("", "", destino)
        if destino.count(":") > 1 or ident == "" or (":" in destino and prefixo == ""):
            malformadas.append(("[[%s]]" % dentro, "destino vazio ou mal formado"))
        elif tem_reservado(ident) or tem_reservado(prefixo):
            malformadas.append(("[[%s]]" % dentro, "o destino contém caractere reservado"))
        else:
            destinos.append((prefixo or None, ident))
        i = fim + 2


def textos_portadores(e, modulos):
    """(rótulo, texto) dos campos portadores de texto (S7, PAG4, HIS4, I18N3)."""
    if isinstance(e.get("resumo"), str):
        yield "resumo", e["resumo"]
    if "M-PAG" in modulos and isinstance(e.get("secoes"), dict):
        for k in PORTADORAS_PAG:
            if isinstance(e["secoes"].get(k), str):
                yield "secoes." + k, e["secoes"][k]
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


def ids_portadores(e, modulos):
    """(rótulo, id) dos campos portadores na forma `id` (S7, SUC3, FLX3)."""
    if "M-SUC" in modulos and not ativa(e) and isinstance(e.get("sucessores"), list):
        for x in e["sucessores"]:
            if eh_texto(x):
                yield "sucessores", x
    if "M-FLX" in modulos and isinstance(e.get("diagrama"), dict):
        els = e["diagrama"].get("elementos")
        if isinstance(els, list):
            for k, el in enumerate(els):
                if isinstance(el, dict) and eh_texto(el.get("entrada")):
                    yield "diagrama.elementos[%d].entrada" % k, el["entrada"]


# --------------------------------------------------------------------- M-FED

def ler_federacao(doc, modulos, pasta, r):
    """FED2 e FED4. Devolve {prefixo: conjunto de ids do export fixado}."""
    if "M-FED" not in modulos:
        return {}
    f = doc.get("federacao")
    if not isinstance(f, dict):
        r.falha("M-FED", "'federacao' deve ser um objeto (FED2)")
        return {}
    exports = {}
    for prefixo, decl in f.items():
        if prefixo == "" or tem_reservado(prefixo):
            r.falha("M-FED", "prefixo %r contém caractere reservado (S2)" % prefixo)
            continue
        if not isinstance(decl, dict) or not eh_texto(decl.get("local")) or \
                not isinstance(decl.get("sha256"), str) or not SHA256.match(decl["sha256"]):
            r.falha("M-FED", "prefixo '%s': a declaração precisa de 'local' e 'sha256' (FED2)" % prefixo)
            continue
        local = decl["local"]
        if "://" in local:
            raise ErroDoVerificador(
                "prefixo '%s': este verificador lê só arquivos locais, e não %s (FED4)" % (prefixo, local))
        caminho = local if os.path.isabs(local) else os.path.join(pasta or ".", local)
        try:
            with open(caminho, "rb") as arq:
                dados = arq.read()
        except OSError as ex:
            raise ErroDoVerificador("prefixo '%s': não foi possível ler o export %s: %s (FED4)" % (prefixo, local, ex))
        if hashlib.sha256(dados).hexdigest() != decl["sha256"].lower():
            raise ErroDoVerificador(
                "prefixo '%s': o arquivo %s não tem o hash declarado; não é o export fixado (FED4)" % (prefixo, local))
        try:
            outro = json.loads(dados.decode("utf-8"))
            entradas = outro["entradas"]
            exports[prefixo] = {e["id"] for e in entradas if isinstance(e, dict) and isinstance(e.get("id"), str)}
        except (ValueError, KeyError, TypeError) as ex:
            raise ErroDoVerificador("prefixo '%s': o export %s não tem uma lista 'entradas' legível (%s)" % (prefixo, local, ex))
    return exports


# ------------------------------------------------------------------- módulos

def conferir_pag(validas, r):
    for e in validas:
        if "secoes" not in e:
            continue
        s = e["secoes"]
        if not isinstance(s, dict):
            r.falha("M-PAG", "entrada '%s': 'secoes' deve ser um objeto (PAG1)" % e["id"])
            continue
        for k in CHAVES_PAG:
            if k in s and not isinstance(s[k], str):
                r.falha("M-PAG", "entrada '%s': 'secoes.%s' deve ser um texto (PAG1)" % (e["id"], k))


def conferir_cat(doc, validas, r):
    t = doc.get("taxonomia")
    if not isinstance(t, dict) or not all(isinstance(v, dict) for v in t.values()):
        r.falha("M-CAT", "'taxonomia' deve ser um objeto de categorias, cada uma um objeto (CAT1)")
        return
    for nome, cat in t.items():
        if "pai" in cat and (not isinstance(cat["pai"], str) or cat["pai"] not in t):
            r.falha("M-CAT", "a categoria '%s' tem pai '%s', que não existe na taxonomia (CAT3)" % (nome, cat["pai"]))
    for nome in t:
        vistos, atual = {nome}, t[nome]
        while isinstance(atual.get("pai"), str) and atual["pai"] in t:
            if atual["pai"] in vistos:
                r.falha("M-CAT", "a hierarquia de categorias tem um ciclo a partir de '%s' (CAT3)" % nome)
                break
            vistos.add(atual["pai"])
            atual = t[atual["pai"]]
    for e in validas:
        if ativa(e) and (not isinstance(e.get("categoria"), str) or e["categoria"] not in t):
            r.falha("M-CAT", "entrada ativa '%s' sem categoria da taxonomia (CAT2)" % e["id"])


def conferir_his(validas, base_por_id, base, r):
    for e in validas:
        if "historico" not in e:
            continue
        h = e["historico"]
        if not isinstance(h, list):
            r.falha("M-HIS", "entrada '%s': 'historico' deve ser uma lista (HIS1)" % e["id"])
            continue
        for k, reg in enumerate(h):
            ok = (isinstance(reg, dict) and isinstance(reg.get("data"), str) and DATA_HIS.match(reg["data"])
                  and eh_texto(reg.get("versao")) and eh_texto(reg.get("descricao")))
            if not ok:
                r.falha("M-HIS", "entrada '%s', historico[%d]: precisa de data, versao e descricao (HIS1)" % (e["id"], k))
            elif reg.get("tipo") not in TIPOS_HIS:
                r.falha("M-HIS", "entrada '%s', historico[%d]: tipo %r não existe (HIS2)" % (e["id"], k, reg.get("tipo")))
    if base is None:
        return
    for e in validas:
        antes = base_por_id.get(e["id"])
        if antes is not None and sem_historico(antes) == sem_historico(e):
            continue
        n_antes = len(antes["historico"]) if antes is not None and isinstance(antes.get("historico"), list) else 0
        n_agora = len(e["historico"]) if isinstance(e.get("historico"), list) else 0
        if n_agora <= n_antes:
            o_que = "criada" if antes is None else "mudou"
            r.falha("M-HIS", "entrada '%s' %s em relação à linha de base sem registro novo em 'historico' (HIS3)" % (e["id"], o_que))


def conferir_suc(validas, por_id, r):
    grafo = {}
    for e in validas:
        if "sucessores" not in e:
            continue
        s = e["sucessores"]
        if ativa(e):
            r.falha("M-SUC", "entrada '%s': só entradas removidas têm sucessores (SUC1)" % e["id"])
        elif not isinstance(s, list) or not s or not all(eh_texto(x) for x in s):
            r.falha("M-SUC", "entrada '%s': 'sucessores' deve ser uma lista não vazia de ids (SUC2)" % e["id"])
        elif e["id"] in s:
            r.falha("M-SUC", "entrada '%s' é sucessora de si mesma (SUC3)" % e["id"])
        else:
            grafo[e["id"]] = [x for x in s if x in por_id]
    # SUC4: ciclos. Só removidas têm sucessores, então um ciclo é todo de removidas.
    estado = {}
    for inicio in grafo:
        pilha = [(inicio, iter(grafo[inicio]))]
        if estado.get(inicio):
            continue
        estado[inicio] = 1
        while pilha:
            no, it = pilha[-1]
            prox = next(it, None)
            if prox is None:
                estado[no] = 2
                pilha.pop()
            elif estado.get(prox) == 1:
                r.falha("M-SUC", "a sucessão tem um ciclo que passa por '%s' (SUC4)" % prox)
                estado[prox] = 2
            elif prox in grafo and not estado.get(prox):
                estado[prox] = 1
                pilha.append((prox, iter(grafo[prox])))
    # SUC6: nenhuma ativa alcançada.
    for inicio in grafo:
        vistos, fila, achou = {inicio}, list(grafo[inicio]), False
        while fila:
            x = fila.pop()
            if x in vistos:
                continue
            vistos.add(x)
            if ativa(por_id[x]):
                achou = True
                break
            fila.extend(grafo.get(x, []))
        if not achou:
            r.aviso("seguindo os sucessores de '%s', nenhuma entrada ativa é alcançada (SUC6)" % inicio)


def conferir_cod(doc, r):
    u = doc.get("universo")
    if isinstance(u, dict) and u.get("fonte") != "gerado":
        r.falha("M-COD", "com M-COD, 'universo.fonte' deve ser 'gerado' (COD1)")


def conferir_glo(doc, validas, r):
    if "glosas" not in doc:
        return
    g = doc["glosas"]
    if not isinstance(g, dict):
        r.falha("M-GLO", "'glosas' deve ser um objeto (GLO3)")
        return
    if "limite_resumo" in g:
        lim = g["limite_resumo"]
        if not isinstance(lim, int) or isinstance(lim, bool) or lim < 1:
            r.falha("M-GLO", "'glosas.limite_resumo' deve ser um inteiro positivo (GLO3)")
            return
        for e in validas:
            if ativa(e) and isinstance(e.get("resumo"), str) and len(e["resumo"]) > lim:
                r.aviso("o resumo de '%s' tem %d caracteres, mais que o limite de glosa (%d) (GLO4)"
                        % (e["id"], len(e["resumo"]), lim))


def conferir_flx(validas, r):
    for e in validas:
        if "diagrama" not in e:
            continue
        d = e["diagrama"]
        els = d.get("elementos") if isinstance(d, dict) else None
        if not isinstance(els, list) or not all(isinstance(x, dict) and eh_texto(x.get("entrada")) for x in els):
            r.falha("M-FLX", "entrada '%s': 'diagrama.elementos' deve ser uma lista de objetos com 'entrada' (FLX2)" % e["id"])


def conferir_i18n(doc, validas, r):
    if not isinstance(doc.get("idioma"), str) or not BCP47.match(doc["idioma"]):
        r.falha("M-I18N", "'idioma' deve ser uma etiqueta BCP 47, como 'pt-BR' (I18N1)")
    idiomas = set()
    for e in validas:
        if "traducoes" not in e:
            continue
        t = e["traducoes"]
        if not isinstance(t, dict):
            r.falha("M-I18N", "entrada '%s': 'traducoes' deve ser um objeto (I18N2)" % e["id"])
            continue
        for lang, tr in t.items():
            if not BCP47.match(lang) or not isinstance(tr, dict) or \
                    not eh_texto(tr.get("nome")) or not eh_texto(tr.get("resumo")):
                r.falha("M-I18N", "entrada '%s': tradução '%s' precisa de etiqueta BCP 47, nome e resumo (I18N2)" % (e["id"], lang))
            elif ativa(e):
                idiomas.add(lang)
    for e in validas:
        if ativa(e):
            tem = set(e["traducoes"]) if isinstance(e.get("traducoes"), dict) else set()
            faltam = sorted(idiomas - tem)
            if faltam:
                r.aviso("entrada '%s' sem tradução para: %s (I18N4)" % (e["id"], ", ".join(faltam)))


# ----------------------------------------------------------------- verificar

def verificar(doc, base=None, primeira=False, pasta=None, leitura=()):
    """`leitura`: problemas de I-JSON encontrados ao ler o arquivo (S1), que
    falham em V1. Ver ler_ijson."""
    r = Resultado()
    if base is None and not primeira:
        raise ErroDoVerificador(
            "não há linha de base: indique --base, ou declare a primeira verificação com --primeira (VF3)")
    for problema in leitura:
        r.falha("V1", problema)
    if not isinstance(doc, dict):
        r.falha("V1", "o documento não é um objeto JSON")
        return r
    p = doc.get("protocolo")
    if isinstance(p, str) and FORMA_PROTOCOLO.match(p) and not PROTOCOLO.match(p):
        dica = ""
        if p.startswith("dicionario/0.3"):
            dica = " Para a 0.3, use versoes/0.3/verificar.py."
        elif re.match(r"^dicionario-atomico/0\.4(\.[0-9]+)?$", p):
            dica = " Para a 0.4, use versoes/0.4.1/verificar.py."
        raise ErroDoVerificador("este verificador confere %s/%s, e o documento declara '%s' (VF7).%s"
                                % (IDENTIFICADOR, VERSAO, p, dica))
    if not isinstance(p, str) or not PROTOCOLO.match(p):
        r.falha("V1", "campo 'protocolo' ausente ou fora do formato '%s/%s'" % (IDENTIFICADOR, VERSAO))

    modulos = ler_modulos(doc, r)
    for m in sorted(modulos - SO_EXIBICAO):
        r.verificacoes.append(m)
    inventario, normalizar = ler_universo(doc, r)
    exports = ler_federacao(doc, modulos, pasta, r)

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
        if eh_texto_a1(e.get("id")):
            rotulo = "entrada '%s'" % e["id"]
        faltam = [c for c in CAMPOS_A1 if not eh_texto_a1(e.get(c))]
        if faltam:
            r.falha("V1", "%s: campo ausente, não textual ou só com espaço em branco e invisíveis: %s"
                    % (rotulo, ", ".join(faltam)))
        if "removida" in e and not isinstance(e["removida"], bool):
            r.falha("V1", "%s: 'removida' deve ser true ou false (S3)" % rotulo)
        if eh_texto_a1(e.get("id")):
            validas.append(e)

    # V2 · identificadores
    for i, c in Counter(e["id"] for e in validas).items():
        if c > 1:
            r.falha("V2", "o id '%s' é usado por %d entradas" % (i, c))
        if tem_reservado(i):
            r.falha("V2", "o id %r contém caractere reservado ([ ] | : \\ ou espaço em branco)" % i)
        elif not i.isascii():
            conferir_atribuidos(i, "o id %r" % i)  # VF8
            if unicodedata.normalize("NFC", i) != i:
                r.falha("V2", "o id %r tem caracteres fora do ASCII e não está em NFC (S2)" % i)
    por_id = {e["id"]: e for e in validas}

    # V3 · perenidade
    base_por_id = {}
    if base is not None:
        b = base.get("entradas") if isinstance(base, dict) else None
        if not isinstance(b, list):
            raise ErroDoVerificador("a linha de base não tem uma lista 'entradas'")
        for e in b:
            if isinstance(e, dict) and eh_texto_a1(e.get("id")):
                base_por_id[e["id"]] = e
        for i in base_por_id:
            if i not in por_id:
                r.falha("V3", "o id '%s' existia na linha de base e sumiu" % i)
    else:
        r.nao_executadas.add("V3")
        r.aviso("V3 não executada: primeira verificação declarada")

    # V4 · resolução, nos campos portadores
    def resolver(e, campo, prefixo, ident, escrito):
        if prefixo is not None:
            if "M-FED" not in modulos:
                r.falha("V4", "entrada '%s', %s: %s tem prefixo, sem o módulo M-FED" % (e["id"], campo, escrito))
            elif prefixo not in exports:
                if not (isinstance(doc.get("federacao"), dict) and prefixo in doc["federacao"]):
                    r.falha("V4", "entrada '%s', %s: prefixo '%s' não declarado em 'federacao' (FED1)" % (e["id"], campo, prefixo))
            elif ident not in exports[prefixo]:
                r.falha("V4", "entrada '%s', %s: %s não existe no export fixado de '%s' (FED3)" % (e["id"], campo, escrito, prefixo))
            return
        destino = por_id.get(ident)
        if destino is None:
            nfc = unicodedata.normalize("NFC", ident)
            motivo = "não está em NFC, e o id em NFC existe" if nfc != ident and nfc in por_id else "não existe"
            r.falha("V4", "entrada '%s', %s: %s %s" % (e["id"], campo, escrito, motivo))
        elif not ativa(destino) and campo != "sucessores":
            suc = destino.get("sucessores") if "M-SUC" in modulos else None
            validos = isinstance(suc, list) and suc and all(isinstance(x, str) for x in suc)
            extra = "; sucessores: " + ", ".join(suc) if validos else ""
            r.aviso("entrada '%s' liga para a entrada removida '%s'%s" % (e["id"], ident, extra))

    for e in validas:
        for campo, texto in textos_portadores(e, modulos):
            destinos, malformadas = extrair_ligacoes(texto)
            for trecho, motivo in malformadas:
                r.falha("V4", "entrada '%s', %s: ligação malformada %r: %s" % (e["id"], campo, trecho, motivo))
            for prefixo, ident in destinos:
                escrito = "[[%s%s]]" % (prefixo + ":" if prefixo else "", ident)
                resolver(e, campo, prefixo, ident, escrito)
        for campo, ident in ids_portadores(e, modulos):
            resolver(e, campo, None, ident, "'%s'" % ident)

    # V5 e V6 · cobertura e órfãos (VF1: só sem como comparar deixam de rodar)
    if inventario is None or normalizar is None:
        r.nao_executadas.update({"V5", "V6"})
    else:
        if normalizar.declaradas:  # VF8: só quando há algo a normalizar
            for x in inventario:
                conferir_atribuidos(x, "o item do inventário %r" % x)
            for e in validas:
                if ativa(e) and eh_texto_a1(e.get("alvo")):
                    conferir_atribuidos(e["alvo"], "o alvo da entrada '%s'" % e["id"])
        grupos = defaultdict(list)
        for x in inventario:
            grupos[normalizar(x)].append(x)
        for chave, itens in grupos.items():
            if len(itens) > 1:
                r.aviso("itens do inventário que ficam iguais depois de normalizados contam como um (N4): %s"
                        % ", ".join(repr(x) for x in itens))
        alvos_ativos = defaultdict(list)
        for e in validas:
            if ativa(e) and eh_texto_a1(e.get("alvo")):
                alvos_ativos[normalizar(e["alvo"])].append(e["id"])
        cobertos = 0
        for chave, itens in grupos.items():
            if chave in alvos_ativos:
                cobertos += 1
            else:
                r.falha("V5", "o item do inventário '%s' não tem entrada ativa" % itens[0])
        r.cobertura = (cobertos, len(grupos))
        for e in validas:
            if ativa(e) and eh_texto_a1(e.get("alvo")) and normalizar(e["alvo"]) not in grupos:
                r.falha("V6", "a entrada ativa '%s' tem alvo fora do inventário: '%s'" % (e["id"], e["alvo"]))
        for alvo, ids in alvos_ativos.items():
            if len(ids) > 1:
                r.aviso("o alvo '%s' tem %d entradas ativas: %s" % (alvo, len(ids), ", ".join(ids)))

    # Módulos
    if "M-PAG" in modulos:
        conferir_pag(validas, r)
    if "M-CAT" in modulos:
        conferir_cat(doc, validas, r)
    if "M-HIS" in modulos:
        conferir_his(validas, base_por_id, base, r)
    if "M-SUC" in modulos:
        conferir_suc(validas, por_id, r)
    if "M-COD" in modulos:
        conferir_cod(doc, r)
    if "M-GLO" in modulos:
        conferir_glo(doc, validas, r)
    if "M-FLX" in modulos:
        conferir_flx(validas, r)
    if "M-I18N" in modulos:
        conferir_i18n(doc, validas, r)

    # Relatório de alteração e VF6
    if base is not None:
        rel = {"criadas": [], "alteradas_alvo": [], "alteradas_outros": [],
               "removidas": [], "reativadas": [], "alvos": {}}
        for i, e in por_id.items():
            antes = base_por_id.get(i)
            if antes is None:
                rel["criadas"].append(i)
                continue
            if antes == e:
                continue
            alvo_mudou = antes.get("alvo") != e.get("alvo")
            if alvo_mudou:
                rel["alvos"][i] = {"antes": antes.get("alvo"), "depois": e.get("alvo")}
            if ativa(antes) and not ativa(e):
                rel["removidas"].append(i)
            elif not ativa(antes) and ativa(e):
                rel["reativadas"].append(i)
                if alvo_mudou:
                    r.aviso("entrada '%s' foi reativada com outro alvo: '%s' → '%s'. É a mesma coisa? (VF6)"
                            % (i, antes.get("alvo"), e.get("alvo")))
            else:
                rel["alteradas_alvo" if alvo_mudou else "alteradas_outros"].append(i)
                if ativa(e) and alvo_mudou and antes.get("nome") != e.get("nome"):
                    r.aviso("entrada '%s' mudou nome e alvo ao mesmo tempo: '%s' → '%s'. É a mesma coisa? (VF6)"
                            % (i, antes.get("nome"), e.get("nome")))
        r.relatorio = rel
    return r


# ------------------------------------------------------------------ saída

def texto_cobertura(r):
    if r.cobertura is None:
        return None
    c, t = r.cobertura
    pct = 100.0 if t == 0 else 100.0 * c / t
    return "%d de %d itens (%.0f%%)" % (c, t, pct)


def imprimir(r):
    extras = sorted(c for c in r.falhas if c not in r.verificacoes)
    for codigo in r.verificacoes + extras:
        msgs = r.falhas.get(codigo, [])
        if codigo in r.nao_executadas:
            marca = "–"
        else:
            marca = "✗" if msgs else "✓"
        print("%s %s · %s" % (marca, codigo, NOMES.get(codigo, codigo)))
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
        rel = r.relatorio
        print("\nRelatório de alteração:")
        rotulos = [("criadas", "criadas"), ("alteradas_alvo", "alteradas, alvo mudou"),
                   ("alteradas_outros", "alteradas, mesmo alvo"), ("removidas", "removidas"),
                   ("reativadas", "reativadas")]
        for k, rotulo in rotulos:
            itens = []
            for i in rel[k]:
                if i in rel["alvos"] and k in ("alteradas_alvo", "reativadas"):
                    a = rel["alvos"][i]
                    itens.append("%s ('%s' → '%s')" % (i, a["antes"], a["depois"]))
                else:
                    itens.append(i)
            print("    %s: %s" % (rotulo, ", ".join(itens) if itens else "nenhuma"))
    print("\nResultado: %s" % ("CONFORME" if r.conforme else "NÃO CONFORME"))


def ler_ijson(caminho):
    """Lê o arquivo e confere as regras de I-JSON de S1 (RFC 7493).

    Devolve (documento, problemas). Cada problema é uma falha de V1. Um arquivo
    que não se lê como JSON continua sendo erro do verificador (VF4)."""
    with open(caminho, "rb") as f:
        dados = f.read()
    problemas = []

    if dados.startswith(b"\xef\xbb\xbf"):
        problemas.append("o arquivo começa com uma marca de ordem de bytes (BOM), que I-JSON não admite (S1)")
        dados = dados[3:]
    try:
        texto = dados.decode("utf-8")
    except UnicodeDecodeError as ex:
        problemas.append("o arquivo não está em UTF-8: byte inválido na posição %d (S1)" % ex.start)
        try:
            texto = dados.decode(json.detect_encoding(dados), "surrogatepass")
        except (UnicodeDecodeError, LookupError):
            texto = dados.decode("utf-8", "replace")

    def objeto(pares):
        vistas, repetidas = set(), []
        for k, _ in pares:
            if k in vistas and k not in repetidas:
                repetidas.append(k)
            vistas.add(k)
        if repetidas:
            d = dict(pares)
            onde = " na entrada '%s'" % d["id"] if isinstance(d.get("id"), str) else ""
            for k in repetidas:
                problemas.append("a chave %r aparece mais de uma vez no mesmo objeto%s (S1)" % (k, onde))
        return dict(pares)

    def constante(nome):
        problemas.append("o valor %s não é um número JSON (S1)" % nome)
        return None

    def inteiro(s):
        v = int(s)
        if abs(v) > MAIOR_INTEIRO:
            problemas.append("o inteiro %s está fora da faixa de S1 (de -(2^53-1) a 2^53-1)" % s)
        return v

    def real(s):
        v = float(s)
        if v in (float("inf"), float("-inf")):
            problemas.append("o número %s não cabe na precisão dupla do IEEE 754 (S1)" % s)
        return v

    doc = json.loads(texto, object_pairs_hook=objeto, parse_constant=constante,
                     parse_int=inteiro, parse_float=real)
    problemas.extend(textos_invalidos(doc))
    return doc, problemas


def textos_invalidos(doc):
    """Substitutos isolados e não caracteres em textos e nomes de membros (S1)."""
    def ruim(s):
        for c in s:
            n = ord(c)
            if 0xD800 <= n <= 0xDFFF:
                return "um substituto isolado (U+%04X)" % n
            if nao_caractere(n):
                return "um não caractere (U+%04X)" % n
        return None

    achados = []
    pilha = [(doc, "o documento")]
    while pilha:
        v, onde = pilha.pop()
        if isinstance(v, str):
            m = ruim(v)
            if m:
                achados.append("%s tem %s, que não é texto Unicode válido (S1)" % (onde, m))
        elif isinstance(v, dict):
            for k, x in v.items():
                m = ruim(k)
                if m:
                    achados.append("um nome de membro em %s tem %s (S1)" % (onde, m))
                pilha.append((x, "%s.%s" % (onde, k) if onde != "o documento" else k))
        elif isinstance(v, list):
            for i, x in enumerate(v):
                pilha.append((x, "%s[%d]" % (onde if onde != "o documento" else "", i)))
    return sorted(achados)


def carregar(caminho):
    """Lê uma linha de base. Ela já passou pela verificação quando foi gravada,
    então os problemas de I-JSON não são repetidos aqui."""
    return ler_ijson(caminho)[0]


def erro(msg):
    print("ERRO DO VERIFICADOR: " + msg, file=sys.stderr)
    return 2


def usar_utf8():
    """Escreve a saída em UTF-8 mesmo num console com outra codificação (#22).

    Sem isso, num console cp1252 a primeira marca (✓) derrubava o verificador
    com código 1, que quer dizer "não conforme" (VF4)."""
    for nome in ("stdout", "stderr"):
        fluxo = getattr(sys, nome, None)
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass  # fluxo ausente ou que não se reconfigura: segue como está


def gravar_base(caminho, doc):
    """Grava a linha de base como cópia fiel do documento.

    Um texto com um substituto isolado (por exemplo, "\\ud800" no JSON) não
    se codifica em UTF-8. Nesse caso, a base é gravada com escapes ASCII, que
    o JSON lê de volta exatamente igual."""
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
    except UnicodeEncodeError:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=True, indent=2)
            f.write("\n")


def main(argv=None):
    usar_utf8()
    p = argparse.ArgumentParser(description="Verificador do Protocolo do Dicionário Atômico 0.5")
    p.add_argument("dicionario")
    p.add_argument("--base")
    p.add_argument("--primeira", action="store_true")
    p.add_argument("--gravar-base", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    if a.gravar_base and not a.base:
        return erro("--gravar-base precisa de --base")
    if not a.base and not a.primeira:
        return erro("não há linha de base: indique --base, ou declare a primeira verificação com --primeira (VF3)")
    try:
        doc, leitura = ler_ijson(a.dicionario)
    except (OSError, ValueError, RecursionError) as ex:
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
        r = verificar(doc, base, primeira=a.primeira, pasta=os.path.dirname(os.path.abspath(a.dicionario)),
                      leitura=leitura)
    except ErroDoVerificador as ex:
        return erro(str(ex))
    except Exception as ex:  # VF4: falha interna nunca vira "não conforme"
        return erro("falha interna (%s: %s)" % (type(ex).__name__, ex))

    try:
        escrever(r, a.json)
    except Exception as ex:  # VF4: falha ao escrever o resultado também é erro
        return erro("não foi possível escrever o resultado (%s: %s)" % (type(ex).__name__, ex))

    if a.gravar_base and r.so_cobertura:
        try:
            gravar_base(a.base, doc)
        except Exception as ex:  # VF4
            return erro("não foi possível gravar a linha de base (%s: %s)" % (type(ex).__name__, ex))
    return 0 if r.conforme else 1


def escrever(r, em_json):
    if em_json:
        json.dump({
            "conforme": r.conforme,
            "falhas": r.falhas,
            "avisos": r.avisos,
            "nao_executadas": sorted(r.nao_executadas),
            "cobertura": None if r.cobertura is None else {"cobertos": r.cobertura[0], "total": r.cobertura[1]},
            "relatorio": r.relatorio,
        }, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        imprimir(r)
    sys.stdout.flush()


if __name__ == "__main__":
    sys.exit(main())
