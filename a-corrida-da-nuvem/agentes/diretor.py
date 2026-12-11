# -*- coding: utf-8 -*-
"""Agente DIRETOR DE MOVIMENTO (motion designer).

Papel: transformar roteiro + durações da voz em uma "partitura" por capítulo, que o Remotion
desenha. Decide quanto tempo cada trecho fica na tela, qual transição usar, por onde a câmera
do globo entra (continuidade: o voo começa onde o globo anterior parou), quais fotos de lugar
entram atrás dos cartões e em que quadro cada palavra da legenda acende.

Regras de direção (o "livro de estilo" visual):
  * nenhum trecho fica parado menos que o mínimo do seu tipo, nem sem voz por muito tempo;
  * a mesma transição não se repete duas vezes seguidas; globo→globo é corte seco (a câmera
    voa, não precisa de efeito); depois de um ano/capítulo vem flash; pessoa entra de chicote;
    gráficos sobem; fotos entram com zoom;
  * se um lugar citado tem foto livre baixada, ela vira fundo do cartão (pessoa/ano) ou cartão
    no canto do globo — "a imagem acompanha a fala";
  * @foto sem imagem disponível vira voo do globo até o lugar.
Entradas: saida/roteiro.json, saida/narrador/duracoes.json, dados/imagens.json, motion/public/img
Saídas: saida/diretor/capNN.json (props do Remotion) e saida/diretor/cronologia.json
"""
import json, os, re, unicodedata
from .base import RAIZ, caminho, config, ler_json, gravar_json, log

NOME = "diretor"
FPS = 30
MINIMO = {"capitulo": 4.5, "titulo": 5.5, "ano": 3.2, "pessoa": 5.0, "globo": 4.0, "satelite": 5.0, "foto": 4.0, "creditos": 50.0,
          "mosaico": 7.0, "curva": 5.5, "pictograma": 6.0, "linha_tempo": 6.0, "cartoes": 6.0, "camadas": 6.0, "barras": 5.0, "treemap": 5.5}
RESPIRO_ANTES, RESPIRO_DEPOIS = 0.35, 1.2
PREFERIDA = {"pessoa": "chicote", "ano": "flash", "capitulo": "flash", "titulo": "zoom", "foto": "zoom", "satelite": "zoom",
             "barras": "subida", "curva": "subida", "comparar": "subida", "treemap": "subida", "pictograma": "subida", "mapa_regioes": "subida",
             "numero": "zoom", "lista": "subida", "camadas": "subida", "linha_tempo": "subida", "frase": "zoom"}
ROTACAO = ["zoom", "chicote", "subida", "flash"]

# lugar citado (texto do campo "local") -> chave de imagem
LUGARES = {"santa monica": "santa_monica", "teddington": "teddington", "los angeles": "ucla", "ucla": "ucla", "menlo park": "sri", "honolulu": "honolulu",
           "palo alto": "xerox_parc", "genebra": "globo_cern", "cern": "globo_cern", "urbana": "urbana", "illinois": "urbana", "rio de janeiro": "rio",
           "sao paulo": "sao_paulo", "brasilia": "brasilia", "bellevue": "bellevue", "stanford": "stanford", "hangzhou": "hangzhou", "shenzhen": "shenzhen",
           "pequim": "pequim", "moscou": "moscou", "roubaix": "roubaix", "helsinque": "helsinque", "buenos aires": "buenos_aires", "toquio": "toquio",
           "seattle": "seattle", "cidade do cabo": "cidade_do_cabo", "dublin": "irlanda", "san francisco": "san_francisco", "nairobi": "nairobi",
           "mumbai": "mumbai", "cambridge, eua": "harvard", "harvard": "harvard", "san diego": "san_diego_zoo", "hong kong": "hong_kong", "bruxelas": "bruxelas",
           "amsterda": "amsterda", "ithaca": "ithaca", "manila": "manila", "ilfracombe": "ilfracombe", "toronto": "toronto", "hsinchu": "hsinchu",
           "seul": "seul", "abilene": "abilene", "abu dhabi": "abu_dhabi", "johor": "johor", "queretaro": "queretaro", "estrasburgo": "estrasburgo", "sydney": "sydney", "jacarta": "jacarta", "oulu": "oulu", "ann arbor": "ann_arbor", "sergipe": "sergipe", "nairobi": "nairobi"}


def _sem_acento(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()


def silabas(p):
    p = _sem_acento(p)
    if re.fullmatch(r"\d+", p):
        return 2 * len(p)
    return max(1, len(re.findall(r"[aeiouy]+", p)))


def palavras_cronometradas(texto, ini, dur, base_i, grupo0):
    """Distribui as palavras do trecho no tempo da voz, por sílabas, com pausas na pontuação.
    Agrupa em blocos de legenda curtos (até ~34 caracteres, quebrando na pontuação)."""
    ws = texto.split()
    if not ws or dur <= 0:
        return [], grupo0
    pesos = []
    for w in ws:
        pz = silabas(w) + (1.6 if re.search(r"[.!?…]$", w) else 0.8 if re.search(r"[,;:—]$", w) else 0)
        pesos.append(pz)
    tot = sum(pesos)
    t, out, g, larg = 0.0, [], grupo0, 0
    for k, w in enumerate(ws):
        if larg + len(w) > 34 and larg > 0:
            g += 1; larg = 0
        out.append({"i": base_i + k, "f": int(round((ini + t) * FPS)), "w": w, "g": g})
        larg += len(w) + 1
        if re.search(r"[.!?…:;]$", w):
            g += 1; larg = 0
        t += dur * pesos[k] / tot
    return out, g + 1


def local_para_imagem(texto, disponiveis):
    s = _sem_acento(texto or "")
    for k, chave in LUGARES.items():
        if k in s and chave in disponiveis:
            return chave
    return None


def executar(cenas, **_):
    dur_voz = ler_json(caminho("narrador", "duracoes.json"), {})
    pasta_img = os.path.join(RAIZ, "motion", "public", "img")
    disponiveis = {f[:-4] for f in os.listdir(pasta_img) if f.endswith(".jpg")} if os.path.isdir(pasta_img) else set()
    caps = {}
    for c in cenas:
        caps.setdefault(c["capitulo"], []).append(c)
    total_geral = 0
    cronologia = []
    # primeira passada: durações
    plano = {}
    for num, lista in caps.items():
        beats = []
        for c in lista:
            for i, tr in enumerate(c["trechos"]):
                voz = (dur_voz.get(c["id"], []) + [0.0] * 99)[i]
                d = max(MINIMO.get(tr["tipo"], 3.2), (RESPIRO_ANTES + voz + RESPIRO_DEPOIS) if voz else 0)
                if tr["tipo"] == "creditos":
                    d = max(d, MINIMO["creditos"])
                beats.append((c, i, tr, voz, d))
        plano[num] = beats
        total_geral += sum(b[4] for b in plano[num])
    acumulado = 0.0
    usadas = set()
    for num, beats in plano.items():
        cap0 = beats[0][0]
        props_beats, palavras, t, ult_trans, cam, gi, wi = [], [], 0.0, None, None, 0, 0
        marcos = []
        for c, i, tr, voz, d in beats:
            tipo, v = tr["tipo"], dict(tr["v"])
            # foto pedida sem imagem -> voo do globo até o lugar
            if tipo == "foto" and v.get("chave") not in disponiveis:
                tipo = "globo"; v = {"foco": [v.get("lon", 0), v.get("lat", 20)], "zoom": 5, "pinos": [[v.get("legenda", ""), v.get("lon", 0), v.get("lat", 20)]]}
            if tipo == "satelite":
                tipo = "globo"
                chave = local_para_imagem(v.get("nome", ""), disponiveis)
                v = {"foco": [v["lon"], v["lat"]], "zoom": 9, "pinos": [[v.get("nome", ""), v["lon"], v["lat"]]], "titulo": v.get("nota"), **({"foto": chave, "foto_legenda": v.get("nome")} if chave else {})}
            if tipo == "pessoa" and "layout" not in v:
                n_pessoa = sum(1 for x in props_beats if x["tipo"] == "pessoa")
                v["layout"] = ["lado", "centro", "lado", "ficha"][n_pessoa % 4]
            if tipo in ("pessoa", "ano") and not v.get("foto"):
                ch = local_para_imagem(v.get("local", ""), disponiveis)
                if ch:
                    v["foto"] = ch
            if tipo == "globo" and not v.get("foto"):
                for p in v.get("pinos", [])[:1]:
                    ch = local_para_imagem(str(p[0]), disponiveis)
                    if ch:
                        v["foto"], v["foto_legenda"] = ch, p[0]
            if tipo == "creditos":
                cred = ler_json(os.path.join(RAIZ, "dados", "imagens.json"), {})
                linhas = [f"{k.replace('_', ' ')}: {cred[k].get('autor', '?')} · {cred[k].get('licenca', '')}" for k in sorted(usadas) if k in cred and cred[k].get("licenca")]
                if linhas:
                    v["blocos"] = v["blocos"] + [["Fotos (Wikimedia Commons)", linhas]]
            for chave_usada in (v.get("foto"), v.get("chave") if tipo == "foto" else None):
                if chave_usada:
                    usadas.add(chave_usada)
            # transição
            if tipo == "globo" and props_beats and props_beats[-1]["tipo"] == "globo":
                trans = "corte"
            else:
                trans = PREFERIDA.get(tipo) or ROTACAO[(len(props_beats)) % 4]
                if trans == ult_trans:
                    trans = ROTACAO[(ROTACAO.index(trans) + 1) % 4]
            b = {"tipo": tipo, "v": v, "ini": int(round(t * FPS)), "dur": int(round(d * FPS)), "trans": trans,
                 "temImagem": tipo == "foto" and v.get("chave") in disponiveis}
            if tipo == "globo":
                if cam:
                    b["camIni"] = cam
                cam = [v.get("foco", [0, 20])[0], v.get("foco", [0, 20])[1], v.get("zoom", 1)]
            if i == 0:
                marcos.append(t)
            props_beats.append(b)
            ult_trans = trans
            if tr["texto"]:
                ws, gi = palavras_cronometradas(tr["texto"], t + RESPIRO_ANTES, voz, wi, gi)
                palavras += ws; wi += len(ws)
            cronologia.append({"cap": num, "cena": c["id"], "trecho": i, "tipo": tipo, "ini_global": round(acumulado + t, 2), "dur": round(d, 2), "voz": voz, "trans": trans})
            t += d
        total = int(round(t * FPS))
        props = {"beats": props_beats, "palavras": palavras,
                 "cap": {"num": num, "titulo": cap0["cap_titulo"], "cor": cap0.get("cor", "ciano")},
                 "prog0": 0, "prog1": 1,  # progresso dentro do capítulo (independe dos outros capítulos)
                 "marcos": [], "total": total,
                 "audio": [{"arq": f"{c['id']}_{i}.wav", "ini": b["ini"] / FPS + RESPIRO_ANTES} for (c, i, tr, voz, d), b in zip(beats, props_beats) if voz]}
        gravar_json(caminho(NOME, f"cap{num}.json"), props)
        log(NOME, f"cap {num}: {t/60:.1f} min, {len(props_beats)} trechos, {len(palavras)} palavras na legenda")
        acumulado += t
    gravar_json(caminho(NOME, "cronologia.json"), cronologia)
    log(NOME, f"total {acumulado/60:.1f} min; imagens usadas de {len(disponiveis)} disponíveis")
    return acumulado
