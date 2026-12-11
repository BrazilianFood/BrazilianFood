# -*- coding: utf-8 -*-
"""Agente ROTEIRISTA (com o ESTILISTA e o VERIFICADOR embutidos).

Papel: ler os capítulos em roteiro/*.md, validar cada trecho e preparar o texto de voz.
Também aplica as filosofias do projeto como regras automáticas:

ESTILISTA — "repudia-se metonímia; pessoas fazem acontecimentos":
  * avisa quando uma empresa ou país aparece como sujeito de um verbo de pensamento/decisão
    ("a Amazon decidiu", "a China quer") — o certo é dar nome à pessoa;
  * mede a densidade de cifras de dinheiro por capítulo ("diminuir a importância das cifras");
  * conta quantas pessoas são nomeadas por capítulo (cartões @pessoa + nomes no texto).
VERIFICADOR — todo número dito na narração deve ser ano, data, ou constar nas notas de pesquisa
  (pesquisa/*.md); números que não aparecem lá viram aviso para checagem manual.

Formato do roteiro:
    # 03 | Título | cor: verde | humor: otimista
    ## c03a | Rótulo da cena
    @tipo {json}
    Texto narrado...
Entradas: roteiro/*.md, lexico.json, pesquisa/*.md
Saídas: saida/roteiro.json e saida/roteirista/relatorio_estilo.json
"""
import glob, json, os, re
from num2words import num2words
from .base import RAIZ, caminho, gravar_json, log

NOME = "roteirista"
UNIDADES = {"GW": "gigawatts", "MW": "megawatts", "TWh": "terawatts-hora", "kWh": "quilowatts-hora", "km": "quilômetros", "GB": "gigabyte"}

# tipo: campos obrigatórios
TIPOS = {
    "globo": [], "satelite": ["lon", "lat"], "frase": ["texto"], "ano": ["ano"], "pessoa": ["nome", "papel"], "titulo": ["titulo"],
    "capitulo": ["num", "titulo"], "mosaico": ["nomes"], "creditos": ["blocos"], "terminal": ["linhas"], "navegador": ["url"],
    "documento": ["titulo"], "chat": ["pergunta", "resposta"], "trio": ["itens"], "chip": ["cpu", "gpu"], "feed": ["itens"],
    "links": [], "pacotes": [], "rede_tipos": ["etapa"], "numero": ["valor"], "comparar": ["itens"], "barras": ["itens"],
    "curva": ["x", "y"], "pictograma": [], "mapa_regioes": ["regioes"], "treemap": ["itens"], "lista": ["itens"],
    "cartoes": ["itens"], "camadas": ["itens"], "linha_tempo": ["eventos"], "foto": ["chave"],
}
SUJEITOS = r"(Amazon|AWS|Microsoft|Google|Alibaba|Huawei|Tencent|Meta|Facebook|Nvidia|Oracle|OpenAI|Apple|China|Rússia|Estados Unidos|Europa|Índia|Brasil|Japão|Coreia|empresa|governo)"
VERBOS = r"(decidiu|decidiram|quer|querem|quis|pensou|pensa|acredita|apostou|aposta|sonha|sonhou|resolveu|percebeu|sabia|achou|tentou|planeja|prefere)"
METONIMIA = re.compile(r"\b(a|o|os|as)\s+" + SUJEITOS + r"\s+" + VERBOS + r"\b", re.I)
CIFRA = re.compile(r"\b(dólares|dólar|euros|reais|yuans|rúpias|rublos)\b|US\$|R\$|€|₹", re.I)


def _numero(m):
    inteiro, dec = m.group(1).replace(".", ""), m.group(2)
    s = num2words(int(inteiro), lang="pt_BR")
    if dec:
        s += " vírgula " + (num2words(int(dec), lang="pt_BR") if not dec.startswith("0") else " ".join(num2words(int(c), lang="pt_BR") for c in dec))
    return s


def para_voz(texto, lexico):
    """Texto de legenda -> texto para o sintetizador (números por extenso, siglas, pronúncia)."""
    t = texto
    t = re.sub(r"(\d+)\s?%", r"\1 por cento", t)
    t = re.sub(r"(\d)\s?(GW|MW|TWh|kWh|km|GB)\b", lambda m: m.group(1) + " " + UNIDADES[m.group(2)], t)
    t = re.sub(r"\b(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?\b", _numero, t)
    t = t.replace("—", ", ").replace("–", " a ").replace("→", " para ")
    for chave in sorted(lexico, key=len, reverse=True):
        t = re.sub(r"(?<![\w$])" + re.escape(chave) + r"(?![\w])", lexico[chave], t)
    return re.sub(r"\s+", " ", t).strip()


def ler_capitulo(arq):
    cenas, cap, cena, trecho = [], {}, None, None
    for n, ln in enumerate(open(arq, encoding="utf-8").read().splitlines(), 1):
        s = ln.strip()
        if not s or s.startswith("%"):
            continue
        if s.startswith("# "):
            p = [x.strip() for x in s[2:].split("|")]
            cap = {"capitulo": p[0], "cap_titulo": p[1], "cor": "ciano", "humor": "curioso"}
            for x in p[2:]:
                k, v = [y.strip() for y in x.split(":", 1)]
                cap[k] = v
        elif s.startswith("## "):
            cid, rot = [x.strip() for x in s[3:].split("|", 1)]
            cena = dict(cap, id=cid, rotulo=rot, trechos=[], origem=os.path.basename(arq))
            cenas.append(cena)
        elif s.startswith("@"):
            m = re.match(r"@(\w+)\s*(\{.*\})?\s*$", s)
            if not m:
                raise ValueError(f"{arq}:{n}: linha de trecho inválida")
            try:
                v = json.loads(m.group(2)) if m.group(2) else {}
            except json.JSONDecodeError as e:
                raise ValueError(f"{arq}:{n}: JSON inválido ({e})")
            trecho = {"tipo": m.group(1), "v": v, "texto": "", "linha": n}
            cena["trechos"].append(trecho)
        else:
            trecho["texto"] = (trecho["texto"] + " " + s).strip()
    return cenas


def numeros_da_pesquisa():
    txt = " ".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(RAIZ, "pesquisa", "*.md")))
    return set(re.findall(r"\d+(?:[.,]\d+)*", txt))


def executar(**_):
    lexico = json.load(open(os.path.join(RAIZ, "lexico.json"), encoding="utf-8"))
    cenas = []
    for arq in sorted(glob.glob(os.path.join(RAIZ, "roteiro", "*.md"))):
        cenas += ler_capitulo(arq)
    erros, avisos, por_cap = [], [], {}
    conhecidos = numeros_da_pesquisa()
    for c in cenas:
        pc = por_cap.setdefault(c["capitulo"], {"titulo": c["cap_titulo"], "palavras": 0, "cifras": 0, "pessoas": set(), "trechos": 0, "metonimias": []})
        for i, tr in enumerate(c["trechos"]):
            ref = f"{c['id']}_{i} ({c['origem']}:{tr['linha']})"
            if tr["tipo"] not in TIPOS:
                erros.append(f"{ref}: tipo desconhecido '{tr['tipo']}'"); continue
            erros += [f"{ref}: falta '{k}'" for k in TIPOS[tr["tipo"]] if k not in tr["v"]]
            tr["tts"] = para_voz(tr["texto"], lexico) if tr["texto"] else ""
            pc["palavras"] += len(tr["texto"].split()); pc["trechos"] += 1
            pc["cifras"] += len(CIFRA.findall(tr["texto"]))
            if tr["tipo"] == "pessoa":
                pc["pessoas"].add(tr["v"]["nome"])
            for m in METONIMIA.finditer(tr["texto"]):
                pc["metonimias"].append(f"{ref}: \"{m.group(0)}\"")
            for num in re.findall(r"\d+(?:[.,]\d+)*", tr["texto"]):
                limpo = num.rstrip(".,")
                if re.fullmatch(r"(1[89]|20)\d\d", limpo) or len(limpo.replace(".", "").replace(",", "")) <= 2:
                    continue  # anos e números pequenos (datas, contagens)
                if limpo not in conhecidos and limpo.replace(".", "") not in conhecidos:
                    avisos.append(f"{ref}: número {limpo} não encontrado nas notas de pesquisa")
    if erros:
        raise SystemExit("Roteiro com erros:\n  " + "\n  ".join(erros))
    relatorio = {}
    for k, pc in por_cap.items():
        relatorio[k] = {"titulo": pc["titulo"], "palavras": pc["palavras"], "trechos": pc["trechos"], "cifras_dinheiro": pc["cifras"],
                        "cifras_por_mil_palavras": round(pc["cifras"] / max(1, pc["palavras"]) * 1000, 1),
                        "pessoas_com_cartao": sorted(pc["pessoas"]), "metonimias": pc["metonimias"]}
    gravar_json(caminho(NOME, "relatorio_estilo.json"), {"capitulos": relatorio, "numeros_sem_fonte": avisos})
    gravar_json(caminho("roteiro.json"), cenas)
    tot = sum(r["palavras"] for r in relatorio.values())
    met = sum(len(r["metonimias"]) for r in relatorio.values())
    log(NOME, f"{len(cenas)} cenas, {sum(len(c['trechos']) for c in cenas)} trechos, {tot} palavras; "
              f"{sum(len(r['pessoas_com_cartao']) for r in relatorio.values())} cartões de pessoa; {met} possíveis metonímias; "
              f"{sum(r['cifras_dinheiro'] for r in relatorio.values())} cifras; {len(avisos)} números a conferir")
    return cenas
