# -*- coding: utf-8 -*-
"""Agente REVISOR.

Papel: olhar o filme antes da entrega. Para cada capítulo desenha um quadro no meio de cada
trecho e monta uma folha de contato (saida/revisor/folhaNN.jpg) — é nelas que se pegam texto
cortado, cena vazia, foto errada. Também checa o som final (loudness, picos) e junta num
relatório as métricas de estilo do roteirista, a duração e a quantidade de fotos usadas.
Entradas: saida/diretor/*.json, saida/montador/final.mp4, saida/roteirista/relatorio_estilo.json
Saídas: saida/revisor/folhaNN.jpg, saida/revisor/relatorio.json
"""
import glob, json, os, re, shutil, subprocess
from .base import RAIZ, caminho, ler_json, gravar_json, log

NOME = "revisor"


def folhas():
    motion = os.path.join(RAIZ, "motion")
    for props in sorted(glob.glob(caminho("diretor", "cap*.json"))):
        num = os.path.basename(props)[3:-5]
        tmp = f"/tmp/revisor_{num}"
        shutil.rmtree(tmp, ignore_errors=True)
        subprocess.run(["node", "quadros.mjs", props, tmp, "0.4"], cwd=motion, capture_output=True)
        n = len(os.listdir(tmp)) if os.path.isdir(tmp) else 0
        if n:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-pattern_type", "glob", "-i", f"{tmp}/*.jpg",
                            "-vf", f"scale=480:-1,tile=4x{(n + 3) // 4}:padding=4", "-frames:v", "1", "-q:v", "4", caminho(NOME, f"folha{num}.jpg")], check=True)


def som(final):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", final, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    resumo = r.stderr[r.stderr.rfind("Summary:"):]
    pega = lambda rot: (re.search(rot + r":\s+(-?[\d.]+)", resumo) or [None, None])[1]
    return {"lufs_integrado": pega("I"), "lra": pega("LRA"), "pico_dbfs": pega("Peak")}


def executar(**_):
    folhas()
    final = caminho("montador", "final.mp4")
    rel = {"estilo": ler_json(caminho("roteirista", "relatorio_estilo.json"), {}),
           "imagens": len(ler_json(os.path.join(RAIZ, "dados", "imagens.json"), {}))}
    if os.path.exists(final):
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "json", final], capture_output=True, text=True)
        rel["arquivo"] = json.loads(d.stdout)["format"]
        rel["som"] = som(final)
    gravar_json(caminho(NOME, "relatorio.json"), rel)
    log(NOME, f"folhas de contato e relatório prontos; som: {rel.get('som')}")
