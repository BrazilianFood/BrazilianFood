# -*- coding: utf-8 -*-
"""Agente ICONÓGRAFO (ferramenta de coleta).

Papel: buscar fotos de LUGARES e OBJETOS (nunca retratos de pessoas, nunca logotipos) com licença
aberta na Wikipedia/Wikimedia Commons, guardar em motion/public/img/<chave>.jpg e registrar
autor, licença e endereço em dados/imagens.json para os créditos.

Como decide
- Entrada: dados/pedidos_imagens.json  {chave: "Título_do_artigo_na_Wikipedia"} ou {chave: "File:Nome.jpg"}
- Pega a imagem principal do artigo (REST summary) e consulta a licença no Commons (imageinfo/extmetadata).
- Aceita só: domínio público, CC0, CC BY, CC BY-SA (qualquer versão). Recusa "fair use"/não livre.
- Recusa arquivos cujo nome ou categorias indiquem retrato/logotipo (portrait, logo, headshot...).
- Respeita a política de uso: user-agent descritivo e uma requisição a cada 1,5 s; repete após 429.
Uso: python3 ferramentas/iconografo.py
"""
import json, os, re, sys, time, urllib.parse, subprocess
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "CorridaDaNuvem/2.0 (documentario educativo sem fins comerciais; github.com/BrazilianFood)"
PED = os.path.join(RAIZ, "dados", "pedidos_imagens.json")
REG = os.path.join(RAIZ, "dados", "imagens.json")
DEST = os.path.join(RAIZ, "motion", "public", "img")
LIVRES = re.compile(r"^(public domain|pd|cc0|cc by(-sa)?( \d\.\d)?|cc-by(-sa)?-\d\.\d)", re.I)
PROIBIDOS = re.compile(r"(portrait|headshot|logo|wordmark|signature|mugshot|selfie)", re.I)


def get(url, binario=False, tentativas=5):
    for k in range(tentativas):
        time.sleep(1.5)
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True)
        corpo, cod = r.stdout.rsplit(b"\n", 1)
        if cod == b"200":
            return corpo if binario else json.loads(corpo)
        if cod in (b"429", b"503"):
            time.sleep(10 * (k + 1)); continue
        return None
    return None


def info_arquivo(titulo_arquivo):
    q = urllib.parse.urlencode({"action": "query", "titles": titulo_arquivo, "prop": "imageinfo|categories",
                                "iiprop": "url|extmetadata|size", "iiurlwidth": 1920, "format": "json", "cllimit": 50})
    d = get("https://commons.wikimedia.org/w/api.php?" + q)
    if not d:
        return None
    pg = next(iter(d["query"]["pages"].values()))
    if "imageinfo" not in pg:
        return None
    ii = pg["imageinfo"][0]; md = ii.get("extmetadata", {})
    val = lambda k: re.sub("<[^>]+>", "", md.get(k, {}).get("value", "")).strip()
    cats = " ".join(c["title"] for c in pg.get("categories", []))
    return {"arquivo": titulo_arquivo, "thumb": ii.get("thumburl") or ii["url"], "pagina": ii.get("descriptionurl"),
            "licenca": val("LicenseShortName"), "autor": val("Artist")[:120], "credito": val("Credit")[:160],
            "largura": ii.get("width"), "altura": ii.get("height"), "categorias": cats}


def main():
    pedidos = json.load(open(PED, encoding="utf-8"))
    reg = json.load(open(REG, encoding="utf-8")) if os.path.exists(REG) else {}
    os.makedirs(DEST, exist_ok=True)
    for chave, alvo in pedidos.items():
        if chave in reg and (os.path.exists(os.path.join(DEST, chave + ".jpg")) or reg[chave].get("erro", "").startswith(("licença", "retrato"))):
            continue
        if alvo.startswith("File:"):
            arq = alvo
        else:
            s = get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(alvo))
            src = (s or {}).get("originalimage", {}).get("source")
            if not src:
                print("sem imagem:", chave, alvo, flush=True); reg[chave] = {"erro": "sem imagem"}; continue
            caminho_url = urllib.parse.urlparse(src).path
            nome = caminho_url.split("/thumb/")[1].split("/")[2] if "/thumb/" in caminho_url else caminho_url.rsplit("/", 1)[1]
            arq = "File:" + urllib.parse.unquote(nome)
        inf = info_arquivo(arq)
        if not inf:
            print("sem info:", chave, arq, flush=True); reg[chave] = {"erro": "sem info", "arquivo": arq}; continue
        if not LIVRES.match(inf["licenca"] or ""):
            print("licença recusada:", chave, inf["licenca"], flush=True); reg[chave] = {"erro": "licença " + inf["licenca"], **inf}; continue
        if PROIBIDOS.search(arq + " " + inf["categorias"]):
            print("recusada (retrato/logo):", chave, arq, flush=True); reg[chave] = {"erro": "retrato ou logotipo", **inf}; continue
        dados = get(inf["thumb"], binario=True)
        if not dados:
            print("falha download:", chave, flush=True); continue
        bruto = os.path.join(DEST, chave + ".orig")
        open(bruto, "wb").write(dados)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", bruto, "-vf", "scale='min(1920,iw)':-2", "-q:v", "3",
                        os.path.join(DEST, chave + ".jpg")], check=False)
        os.remove(bruto)
        inf.pop("categorias", None)
        reg[chave] = inf
        json.dump(reg, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("ok:", chave, inf["licenca"], "|", inf["autor"][:50], flush=True)
    json.dump(reg, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
