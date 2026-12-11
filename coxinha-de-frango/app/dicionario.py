"""Dicionário da aplicação: carga, enriquecimento automático e verificação de completude.

As entradas são escritas à mão em ``app/dicionario/*.json`` (fonte estruturada). Este módulo:

1. carrega e valida as entradas (IDs únicos, campos obrigatórios, links ``[[ID]]`` válidos);
2. **varre o código** (Python via ``ast``; JavaScript por expressões regulares) e anexa a cada
   entrada a linha e a assinatura atuais — a "Localização no código" nunca fica desatualizada;
3. **verifica a regra de completude**: todo símbolo do código (função, classe, método,
   constante), toda configuração, rota da API, evento, estado, mensagem de erro, arquivo,
   animação e elemento de interface precisa ter entrada. Os problemas encontrados são
   devolvidos em ``problemas`` (e o teste ``tests/test_dicionario.py`` falha se houver algum).
"""

from __future__ import annotations

import ast
import fnmatch
import json
import re
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent
PASTA_ENTRADAS = Path(__file__).resolve().parent / "dicionario"

#: Prefixo do ID → nome da categoria (ordem de exibição no índice por categoria).
CATEGORIAS: dict[str, str] = {
    "CON": "Conceito",
    "INT": "Componente de interface",
    "COM": "Comportamento",
    "EST": "Estado",
    "TIP": "Tipo de conjunto de miniabas",
    "CFG": "Configuração",
    "ANI": "Animação",
    "EVT": "Evento",
    "API": "Rota da API",
    "ERR": "Mensagem de erro",
    "CLA": "Classe",
    "FUN": "Função",
    "MET": "Método",
    "CTE": "Constante",
    "ARQ": "Arquivo",
    "FLX": "Fluxograma",
}

CAMPOS_OBRIGATORIOS = ("id", "nome", "categoria", "resumo", "descricao")
ID_RE = re.compile(r"^DIC-([A-Z]{3})-(\d{4})$")
LINK_RE = re.compile(r"\[\[(DIC-[A-Z]{3}-\d{4})(?:\|[^\]]*)?\]\]|\{\{(DIC-[A-Z]{3}-\d{4})(?:\|[^}]*)?\}\}")
CONSTANTE_RE = re.compile(r"^_?[A-Z][A-Z0-9_]+$")
HISTORICO_PADRAO = [{"versao": "1.0.0", "data": "2026-11-21", "nota": "Entrada criada."}]

#: Pastas/arquivos que precisam ter entrada do tipo Arquivo.
ARQUIVOS_DOCUMENTADOS = ("app/**/*", "launcher/*", "tests/*", "prompts/*", "*")
ARQUIVOS_IGNORADOS = ("**/__pycache__/*", "*.pyc", ".venv/*", "data/*", "downloads/*", ".git/*",
                      ".pytest_cache/*", "launcher/build/*", "*.spec", ".env")


@dataclass
class Simbolo:
    """Um item encontrado no código-fonte."""

    arquivo: str
    simbolo: str
    linha: int
    tipo: str  # classe | função | método | constante | campo
    assinatura: str = ""
    doc: str = ""
    codigo: str = ""
    linha_fim: int = 0


@dataclass
class Dicionario:
    """Resultado da montagem: entradas enriquecidas + problemas de completude."""

    entradas: list[dict[str, Any]]
    problemas: list[str] = field(default_factory=list)
    simbolos: list[Simbolo] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Varredura do código
# ---------------------------------------------------------------------------


def _rel(path: Path) -> str:
    return path.relative_to(RAIZ).as_posix()


def _assinatura_py(no: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    prefixo = "async def" if isinstance(no, ast.AsyncFunctionDef) else "def"
    retorno = f" -> {ast.unparse(no.returns)}" if no.returns else ""
    return f"{prefixo} {no.name}({ast.unparse(no.args)}){retorno}"


def varrer_python(arquivo: Path) -> list[Simbolo]:
    """Classes, funções, métodos (inclusive aninhados), constantes e campos de ``Settings``."""
    rel = _rel(arquivo)
    texto = arquivo.read_text(encoding="utf-8")
    arvore = ast.parse(texto)
    achados: list[Simbolo] = []

    def fonte(no: ast.AST) -> str:
        return _limitar(ast.get_source_segment(texto, no) or "")

    def visitar(nos: list[ast.stmt], prefixo: str, dentro_de_classe: str | None) -> None:
        for no in nos:
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nome = f"{prefixo}{no.name}"
                tipo = "método" if dentro_de_classe else "função"
                achados.append(Simbolo(rel, nome, no.lineno, tipo, _assinatura_py(no), ast.get_docstring(no) or "",
                                       fonte(no), no.end_lineno or no.lineno))
                visitar(no.body, f"{nome}.", None)
            elif isinstance(no, ast.ClassDef):
                nome = f"{prefixo}{no.name}"
                bases = ", ".join(ast.unparse(b) for b in no.bases)
                achados.append(Simbolo(rel, nome, no.lineno, "classe", f"class {no.name}({bases})" if bases else f"class {no.name}",
                                       ast.get_docstring(no) or "", fonte(no), no.end_lineno or no.lineno))
                visitar(no.body, f"{nome}.", nome)
                if no.name == "Settings" and not prefixo:
                    for item in no.body:
                        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                            achados.append(Simbolo(rel, f"Settings.{item.target.id}", item.lineno, "campo",
                                                   ast.unparse(item), "", fonte(item), item.end_lineno or item.lineno))
            elif not prefixo and isinstance(no, (ast.Assign, ast.AnnAssign)):
                alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
                for alvo in alvos:
                    if isinstance(alvo, ast.Name) and CONSTANTE_RE.match(alvo.id):
                        achados.append(Simbolo(rel, alvo.id, no.lineno, "constante", "", "", fonte(no),
                                               no.end_lineno or no.lineno))

    visitar(arvore.body, "", None)
    return achados


_JS_FUNCAO = re.compile(r"^(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(([^)]*)\)")
_JS_CLASSE = re.compile(r"^class\s+([A-Za-z_$][\w$]*)")
_JS_METODO = re.compile(r"^  (?:async\s+|static\s+)*([A-Za-z_$][\w$]*)\s*\(([^)]*)\)\s*\{")
_JS_CONSTANTE = re.compile(r"^const\s+([A-Z][A-Z0-9_]+)\s*=")
_JS_PALAVRAS = {"if", "for", "while", "switch", "catch", "function", "return"}


#: Máximo de linhas de código-fonte anexadas a uma entrada (o resto vira “…”).
MAX_LINHAS_CODIGO = 120


def _limitar(codigo: str) -> str:
    """Corta o código-fonte em :data:`MAX_LINHAS_CODIGO` linhas."""
    linhas = codigo.splitlines()
    if len(linhas) <= MAX_LINHAS_CODIGO:
        return codigo
    return "\n".join(linhas[:MAX_LINHAS_CODIGO]) + f"\n… (+{len(linhas) - MAX_LINHAS_CODIGO} linhas)"


def _bloco_js(linhas: list[str], inicio: int) -> tuple[str, int, str]:
    """Código de uma definição JS (da linha ``inicio``, 0-based, até a chave que a fecha) e o JSDoc acima.

    A contagem de chaves ignora o conteúdo de strings e comentários de linha (aproximação suficiente
    para o código do projeto).
    """
    nivel, aberto, fim = 0, False, inicio
    for i in range(inicio, len(linhas)):
        limpa = re.sub(r"//.*$|\\.|'[^']*'|\"[^\"]*\"|`[^`]*`", "", linhas[i])
        for ch in limpa:
            if ch in "{[(":
                nivel += 1
                aberto = True
            elif ch in "}])":
                nivel -= 1
        fim = i
        if aberto and nivel <= 0 or (not aberto and limpa.rstrip().endswith(";")):
            break
    doc: list[str] = []
    j = inicio - 1
    if j >= 0 and linhas[j].strip().endswith("*/"):
        while j >= 0:
            doc.insert(0, linhas[j].strip().lstrip("/*").rstrip("*/").strip())
            if linhas[j].strip().startswith("/**") or linhas[j].strip().startswith("/*"):
                break
            j -= 1
    return _limitar("\n".join(linhas[inicio : fim + 1])), fim + 1, " ".join(x for x in doc if x)


def varrer_js(arquivo: Path) -> list[Simbolo]:
    """Funções de nível superior, classes com seus métodos e constantes MAIÚSCULAS."""
    rel = _rel(arquivo)
    achados: list[Simbolo] = []
    classe: str | None = None
    todas = arquivo.read_text(encoding="utf-8").splitlines()
    for n, linha in enumerate(todas, start=1):
        if classe and linha.startswith("}"):
            classe = None
            continue
        if m := _JS_CLASSE.match(linha):
            classe = m.group(1)
            _c, fim, doc = _bloco_js(todas, n - 1)
            achados.append(Simbolo(rel, classe, n, "classe", f"class {classe}", doc,
                                   _limitar("\n".join(todas[n - 1 : n + 2]) + "\n  …"), fim))
        elif classe and (m := _JS_METODO.match(linha)) and m.group(1) not in _JS_PALAVRAS:
            codigo, fim, doc = _bloco_js(todas, n - 1)
            achados.append(Simbolo(rel, f"{classe}.{m.group(1)}", n, "método", f"{m.group(1)}({m.group(2)})", doc,
                                   codigo, fim))
        elif m := _JS_FUNCAO.match(linha):
            codigo, fim, doc = _bloco_js(todas, n - 1)
            achados.append(Simbolo(rel, m.group(1), n, "função", f"function {m.group(1)}({m.group(2)})", doc, codigo, fim))
        elif m := _JS_CONSTANTE.match(linha):
            codigo, fim, doc = _bloco_js(todas, n - 1)
            achados.append(Simbolo(rel, m.group(1), n, "constante", "", doc, codigo, fim))
    return achados


def chaves_de_objeto_js(arquivo: Path, nome: str) -> list[str]:
    """Chaves de primeiro nível de um objeto literal ``const NOME = {...}`` (ou Object.freeze)."""
    texto = arquivo.read_text(encoding="utf-8")
    m = re.search(rf"const {nome} = (?:Object\.freeze\()?\{{", texto)
    if not m:
        return []
    i, nivel, inicio = m.end(), 1, m.end()
    while i < len(texto) and nivel:
        nivel += {"{": 1, "}": -1}.get(texto[i], 0)
        i += 1
    corpo = texto[inicio : i - 1]
    chaves, nivel = [], 0
    for linha in corpo.splitlines():
        if nivel == 0 and (k := re.match(r"\s*([A-Za-z_]\w*)\s*:", linha)):
            chaves.append(k.group(1))
        for ch in re.findall(r"[{}\[\]]", linha):
            nivel += 1 if ch in "{[" else -1
    return chaves


def varrer_codigo() -> list[Simbolo]:
    """Todos os símbolos de ``app/*.py``, ``launcher/*.py`` e ``app/static/*.js``."""
    simbolos: list[Simbolo] = []
    for py in sorted([*RAIZ.glob("app/*.py"), *RAIZ.glob("launcher/*.py")]):
        simbolos += varrer_python(py)
    for js in sorted(RAIZ.glob("app/static/*.js")):
        simbolos += varrer_js(js)
    return simbolos


def arquivos_do_projeto() -> list[str]:
    """Arquivos que precisam de entrada (exclui ambiente, dados e artefatos de build)."""
    achados = set()
    for padrao in ARQUIVOS_DOCUMENTADOS:
        for p in RAIZ.glob(padrao):
            if p.is_file():
                rel = _rel(p)
                if not any(fnmatch.fnmatch(rel, ig) for ig in ARQUIVOS_IGNORADOS):
                    achados.add(rel)
    return sorted(achados)


# ---------------------------------------------------------------------------
# Carga e montagem
# ---------------------------------------------------------------------------


def carregar_entradas(pasta: Path = PASTA_ENTRADAS) -> tuple[list[dict[str, Any]], list[str]]:
    """Lê todos os ``*.json`` da pasta (cada um é uma lista de entradas)."""
    entradas: list[dict[str, Any]] = []
    problemas: list[str] = []
    for arq in sorted(pasta.glob("*.json")):
        try:
            dados = json.loads(arq.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            problemas.append(f"{arq.name}: JSON inválido ({exc})")
            continue
        for e in dados:
            e = normalizar_entrada(e)
            e["_fonte"] = arq.name
            entradas.append(e)
    return entradas, problemas


#: Forma abreviada aceita nos arquivos JSON → nome completo do campo.
ABREVIACOES = {"res": "resumo", "desc": "descricao", "det": "detalhes", "est": "estados", "ret": "retorno",
               "ex": "exemplos", "cat": "categoria", "sint": "sintaxe"}


def normalizar_entrada(e: dict[str, Any]) -> dict[str, Any]:
    """Expande a forma abreviada de uma entrada para os campos da Página Padrão.

    - ``loc: "arquivo::simbolo"`` e ``arq: "arquivo"`` → ``localizacao``;
    - ``p: [[nome, descrição], ...]`` → ``parametros``;
    - ``h: ["versão|nota", ...]`` → ``historico`` (data 2026-11-21);
    - ``res``/``desc``/``det``/``est``/``ret``/``ex``/``cat``/``sint`` → nomes completos;
    - ``categoria`` ausente → nome da categoria do prefixo do ID.
    """
    for curto, longo in ABREVIACOES.items():
        if curto in e:
            e[longo] = e.pop(curto)
    if "loc" in e:
        arquivo, _, simbolo = e.pop("loc").partition("::")
        e["localizacao"] = {"arquivo": arquivo, **({"simbolo": simbolo} if simbolo else {})}
    if "arq" in e:
        e["localizacao"] = {"arquivo": e.pop("arq")}
    if "p" in e:
        e["parametros"] = [{"nome": n, "descricao": d} for n, d in e.pop("p")]
    if "h" in e:
        e["historico"] = [dict(zip(("versao", "nota"), item.split("|", 1)), data="2026-11-21") for item in e.pop("h")]
    if not e.get("categoria") and (m := ID_RE.match(str(e.get("id", "")))):
        e["categoria"] = CATEGORIAS.get(m.group(1), "Outros")
    return e


def _textos(e: dict[str, Any]) -> str:
    partes: list[str] = []

    def juntar(v: Any) -> None:
        if isinstance(v, str):
            partes.append(v)
        elif isinstance(v, list):
            for x in v:
                juntar(x)
        elif isinstance(v, dict):
            for x in v.values():
                juntar(x)

    for k, v in e.items():
        if k not in ("_fonte", "fluxograma"):
            juntar(v)
    return "\n".join(partes)


def montar(rotas: list[tuple[str, str]] | None = None, eventos_extra: list[str] | None = None) -> Dicionario:
    """Carrega, enriquece com dados do código e verifica a completude.

    Args:
        rotas: pares ``("GET /api/x", "nome_da_funcao")`` da aplicação FastAPI.
        eventos_extra: tipos de evento WebSocket adicionais a exigir.
    """
    entradas, problemas = carregar_entradas()
    simbolos = varrer_codigo()
    por_id: dict[str, dict[str, Any]] = {}

    # --- estrutura básica
    for e in entradas:
        faltam = [c for c in CAMPOS_OBRIGATORIOS if not e.get(c)]
        if faltam:
            problemas.append(f"{e.get('id', '?')} ({e['_fonte']}): faltam campos {', '.join(faltam)}")
        m = ID_RE.match(str(e.get("id", "")))
        if not m:
            problemas.append(f"ID inválido: {e.get('id')!r} ({e['_fonte']})")
            continue
        if m.group(1) not in CATEGORIAS:
            problemas.append(f"{e['id']}: prefixo de categoria desconhecido")
        if e["id"] in por_id:
            problemas.append(f"ID duplicado: {e['id']}")
        por_id[e["id"]] = e
        e.setdefault("historico", HISTORICO_PADRAO)
        e["grupo"] = CATEGORIAS.get(m.group(1), "Outros")

    # --- links e "ver também"
    for e in entradas:
        for alvo in {a or b for a, b in LINK_RE.findall(_textos(e))} | set(e.get("ver", [])):
            if alvo not in por_id:
                problemas.append(f"{e.get('id')}: link para entrada inexistente {alvo}")
        for no in (e.get("fluxograma") or {}).get("nos", []):
            if no.get("dic") and no["dic"] not in por_id:
                problemas.append(f"{e.get('id')}: nó '{no.get('id')}' aponta para {no['dic']} inexistente")

    # --- símbolos do código ↔ entradas
    por_simbolo: dict[tuple[str, str], dict[str, Any]] = {}
    for e in entradas:
        loc = e.get("localizacao") or {}
        if loc.get("simbolo"):
            por_simbolo[(loc.get("arquivo", ""), loc["simbolo"])] = e
    encontrados = {(s.arquivo, s.simbolo): s for s in simbolos}
    for chave, s in encontrados.items():
        e = por_simbolo.get(chave)
        if e is None:
            problemas.append(f"Sem entrada no Dicionário: {s.tipo} {s.simbolo} ({s.arquivo}:{s.linha})")
            continue
        e["localizacao"]["linha"] = s.linha
        e["localizacao"]["linha_fim"] = s.linha_fim
        e.setdefault("sintaxe", s.assinatura or None)
        e["_tipo_codigo"] = s.tipo
        if s.doc:
            e["doc_codigo"] = s.doc
        if s.codigo:
            e["codigo"] = s.codigo
    _usado_por(simbolos, por_simbolo)
    for chave, e in por_simbolo.items():
        if chave not in encontrados and not e.get("removida") and not _simbolo_virtual(chave[1]):
            problemas.append(f"{e['id']}: símbolo {chave[1]} não existe mais em {chave[0]} (marque como removida)")

    # --- chaves de objetos JS (configurações e animações das miniabas)
    js = RAIZ / "app/static/miniabas.js"
    for objeto in ("MINIABA_CONFIG_PADRAO", "ANIMACOES_ABRIR", "ANIMACOES_MINIMIZAR", "ANIMACOES_MAXIMIZAR", "ANIMACOES_FECHAR"):
        for chave in chaves_de_objeto_js(js, objeto):
            if ("app/static/miniabas.js", f"{objeto}.{chave}") not in por_simbolo:
                problemas.append(f"Sem entrada no Dicionário: opção {objeto}.{chave}")

    # --- rotas da API
    for rota, funcao in rotas or []:
        e = next((x for x in entradas if (x.get("localizacao") or {}).get("simbolo") == funcao
                  and (x.get("localizacao") or {}).get("arquivo") == "app/main.py"), None)
        if e is None or rota not in (e.get("rotas") or []):
            problemas.append(f"Rota sem entrada (campo 'rotas'): {rota} → {funcao}")

    # --- eventos WebSocket ("type": "...") emitidos pelo backend
    eventos = set(eventos_extra or [])
    for py in RAIZ.glob("app/*.py"):
        eventos |= set(re.findall(r'"type":\s*"(\w+)"', py.read_text(encoding="utf-8")))
    documentados = {e.get("evento") for e in entradas if e.get("evento")}
    for ev in sorted(eventos - documentados):
        problemas.append(f"Evento WebSocket sem entrada: {ev}")

    # --- estados de tarefa
    estados = _literal_de("app/models.py", "JOB_STATUSES") or []
    doc_estados = {e.get("estado_tarefa") for e in entradas}
    for st in estados:
        if st not in doc_estados:
            problemas.append(f"Estado de tarefa sem entrada: {st}")

    # --- mensagens de erro traduzidas
    texto_total = "\n".join(_textos(e) for e in entradas)
    for msg in _mensagens_de_erro():
        if msg not in texto_total:
            problemas.append(f"Mensagem de erro sem entrada: {msg}")

    # --- arquivos do projeto
    padroes = [(e.get("localizacao") or {}).get("arquivo", "") for e in entradas if e["id"].startswith("DIC-ARQ")]
    for arq in arquivos_do_projeto():
        if not any(p and fnmatch.fnmatch(arq, p) for p in padroes):
            problemas.append(f"Arquivo sem entrada: {arq}")

    # --- elementos de interface com id no index.html
    html = (RAIZ / "app/static/index.html").read_text(encoding="utf-8")
    ids_html = set(re.findall(r'\bid="([\w-]+)"', html))
    cobertos = {el.lstrip("#") for e in entradas for el in e.get("elementos", [])}
    for el in sorted(ids_html - cobertos):
        problemas.append(f"Elemento de interface sem entrada: #{el}")

    # --- estados/tipos das miniabas
    for codigo in ("0", "1", "2", "3"):
        if not any(e.get("estado_miniaba") == codigo for e in entradas):
            problemas.append(f"Estado de miniaba sem entrada: {codigo}")
    for codigo in ("0", "1", "2", "2.1", "2.2", "3", "4", "5", "6", "7", "7.1", "7.2"):
        if not any(e.get("tipo_miniaba") == codigo for e in entradas):
            problemas.append(f"Tipo de miniaba sem entrada: {codigo}")

    for e in entradas:
        e.pop("_fonte", None)
    entradas.sort(key=lambda x: x.get("nome", "").lower())
    return Dicionario(entradas=entradas, problemas=problemas, simbolos=simbolos)


_CHAMADA_RE = re.compile(r"(?<![\w$])([A-Za-z_$][\w$]*)\s*\(")


def _usado_por(simbolos: list[Simbolo], por_simbolo: dict[tuple[str, str], dict[str, Any]]) -> None:
    """Preenche ``usado_por`` de cada função/método: quais outros símbolos a chamam no código.

    Nomes curtos repetidos em vários arquivos (ex.: ``main``) só são ligados dentro do mesmo arquivo.
    """
    por_nome: dict[str, list[Simbolo]] = {}
    for s in simbolos:
        if s.tipo in ("função", "método", "classe"):
            por_nome.setdefault(s.simbolo.split(".")[-1], []).append(s)
    for chamador in simbolos:
        if not chamador.codigo or chamador.tipo == "classe":
            continue
        e_chamador = por_simbolo.get((chamador.arquivo, chamador.simbolo))
        if e_chamador is None:
            continue
        corpo = chamador.codigo.split("\n", 1)[1] if "\n" in chamador.codigo else ""
        for nome in set(_CHAMADA_RE.findall(corpo)):
            candidatos = [c for c in por_nome.get(nome, []) if c is not chamador]
            if len(candidatos) > 1:
                candidatos = [c for c in candidatos if c.arquivo == chamador.arquivo]
            if len(candidatos) != 1:
                continue
            alvo = por_simbolo.get((candidatos[0].arquivo, candidatos[0].simbolo))
            if alvo is not None and e_chamador["id"] not in alvo.setdefault("usado_por", []):
                alvo["usado_por"].append(e_chamador["id"])


def _simbolo_virtual(simbolo: str) -> bool:
    """Símbolos documentados que não são definições varridas (chaves de objetos JS)."""
    return simbolo.split(".")[0] in {"MINIABA_CONFIG_PADRAO", "ANIMACOES_ABRIR", "ANIMACOES_MINIMIZAR",
                                     "ANIMACOES_MAXIMIZAR", "ANIMACOES_FECHAR"}


def _literal_de(arquivo: str, nome: str) -> Any:
    """Valor literal de uma constante de módulo Python (sem importar o módulo)."""
    arvore = ast.parse((RAIZ / arquivo).read_text(encoding="utf-8"))
    for no in arvore.body:
        if isinstance(no, ast.Assign) and any(isinstance(t, ast.Name) and t.id == nome for t in no.targets):
            return ast.literal_eval(no.value)
    return None


def _mensagens_de_erro() -> list[str]:
    """Mensagens em português de ``_ERROR_MAP`` (app/downloader.py)."""
    arvore = ast.parse((RAIZ / "app/downloader.py").read_text(encoding="utf-8"))
    for no in arvore.body:
        if isinstance(no, ast.AnnAssign) and isinstance(no.target, ast.Name) and no.target.id == "_ERROR_MAP":
            return [item.elts[1].value for item in no.value.elts]  # type: ignore[union-attr, attr-defined]
    return []


# ---------------------------------------------------------------------------
# Cache para a API
# ---------------------------------------------------------------------------

_cache: dict[str, Any] = {}
_cache_lock = threading.Lock()


def _assinatura_arquivos() -> float:
    caminhos = [*PASTA_ENTRADAS.glob("*.json"), *RAIZ.glob("app/*.py"), *RAIZ.glob("app/static/*"),
                *RAIZ.glob("launcher/*.py")]
    return max((p.stat().st_mtime for p in caminhos), default=0.0)


def obter(rotas: list[tuple[str, str]]) -> dict[str, Any]:
    """Dicionário pronto para a interface (recalcula só quando algum arquivo muda)."""
    marca = _assinatura_arquivos()
    with _cache_lock:
        if _cache.get("marca") != marca:
            d = montar(rotas)
            _cache.update(
                marca=marca,
                dados={
                    "entradas": d.entradas,
                    "categorias": [{"prefixo": k, "nome": v} for k, v in CATEGORIAS.items()],
                    "problemas": d.problemas,
                    "total_simbolos": len(d.simbolos),
                },
            )
        return _cache["dados"]
