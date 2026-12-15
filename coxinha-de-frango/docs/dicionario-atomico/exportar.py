"""Exporta o Dicionário da Coxinha para o Protocolo do Dicionário Atômico 0.5.

Uso (na pasta do projeto):  .venv\\Scripts\\python docs\\dicionario-atomico\\exportar.py
Grava docs/dicionario-atomico/coxinha.json. Só lê o projeto; não muda nada.
"""
import json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from app import dicionario
from app.main import rotas_da_api

d = dicionario.montar(rotas_da_api())
CHAVES = re.compile(r"\{\{([^}|]+)(\|[^}]*)?\}\}")
def lig(t):  # I2: a Coxinha aceita {{id|texto}}; o export usa [[id|texto]]
    return CHAVES.sub(lambda m: f"[[{m.group(1)}{m.group(2) or ''}]]", t or "")
def alvo(e):
    loc = e.get("localizacao") or {}
    return f"{loc['arquivo']}::{loc['simbolo']}" if loc.get("simbolo") else loc.get("arquivo", "")

inventario = sorted({f"{s.arquivo}::{s.simbolo}" for s in d.simbolos} | set(dicionario.arquivos_do_projeto())
                    | {f"app/static/miniabas.js::{o}.{k}" for o in ("MINIABA_CONFIG_PADRAO", "ANIMACOES_ABRIR", "ANIMACOES_MINIMIZAR", "ANIMACOES_MAXIMIZAR", "ANIMACOES_FECHAR")
                       for k in dicionario.chaves_de_objeto_js(RAIZ / "app/static/miniabas.js", o)})
entradas = []
for e in d.entradas:
    x = {"id": e["id"], "nome": e["nome"], "resumo": lig(e["resumo"]), "alvo": alvo(e)}
    if e.get("removida"): x["removida"] = True
    sec = {}
    for de, para in (("sintaxe", "sintaxe"), ("descricao", "descricao"), ("estados", "estados"), ("exemplos", "exemplos"), ("detalhes", "detalhes")):
        if isinstance(e.get(de), str) and e[de].strip(): sec[para] = lig(e[de]) if para not in ("sintaxe", "exemplos") else e[de]
    if e.get("parametros"): sec["parametros"] = "\n".join(f"{p[0]}: {p[1]}" if isinstance(p, list) else str(p) for p in e["parametros"])
    if e.get("ver"): sec["ver_tambem"] = " · ".join(f"[[{v}]]" for v in e["ver"])
    if sec: x["secoes"] = sec
    x["categoria"] = e["categoria"]
    hist = []
    for i, h in enumerate(e.get("historico") or []):
        nota = h.get("nota", "")
        tipo = "criacao" if i == 0 else ("remocao" if nota.lower().startswith("removida") else "alteracao")
        hist.append({"data": h["data"], "versao": h["versao"], "tipo": tipo, "descricao": lig(nota)})
    x["historico"] = hist
    if e.get("fluxograma"):
        x["diagrama"] = {"elementos": [{"entrada": n["dic"], "rotulo": n.get("rotulo", "")} for n in e["fluxograma"].get("nos", []) if n.get("dic")]}
    entradas.append(x)
cats = sorted({e["categoria"] for e in d.entradas})
doc = {"protocolo": "dicionario-atomico/0.5",
       "universo": {"descricao": "Coxinha de Frango: símbolos do código (Python e JS), chaves das configurações das miniabas e arquivos do projeto.",
                    "inventario": inventario, "normalizacao": ["nfc"], "fonte": "gerado",
                    "gerador": "app.dicionario.varrer_codigo + arquivos_do_projeto + chaves_de_objeto_js"},
       "conformidade": {"modulos": ["M-PAG/0.4", "M-CAT/0.4", "M-HIS/0.4", "M-FLX/0.4", "M-COD/0.4"]},
       "taxonomia": {c: {} for c in cats},
       "entradas": entradas}
out = Path(__file__).resolve().with_name("coxinha.json"); out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print(f"{len(entradas)} entradas, inventário {len(inventario)}, problemas internos {len(d.problemas)}")
