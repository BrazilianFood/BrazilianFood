# -*- coding: utf-8 -*-
"""Agente RENDERIZADOR.

Papel: desenhar cada capítulo com o Remotion (React → quadros → H.264), um arquivo por capítulo,
com cache: um capítulo só é redesenhado quando a partitura dele ou o código do motor mudam.
Escreve em nome temporário e só renomeia quando o ffmpeg do Remotion termina bem.
Entradas: saida/diretor/capNN.json, pacote do Remotion (bundle)
Saídas: saida/renderizador/capNN.mp4
"""
import glob, hashlib, json, os, subprocess, time
from .base import RAIZ, caminho, Manifesto, log

NOME = "renderizador"
BUNDLE = "/tmp/bundle2"


def hash_motor():
    h = hashlib.sha1()
    for f in sorted(glob.glob(os.path.join(RAIZ, "motion", "src", "**", "*.ts*"), recursive=True)):
        h.update(open(f, "rb").read())
    return h.hexdigest()[:12]


def empacotar():
    subprocess.run(["npx", "remotion", "bundle", "src/index.ts", "--out-dir", BUNDLE], cwd=os.path.join(RAIZ, "motion"), check=True,
                   stdout=subprocess.DEVNULL)


def executar(somente=None, concorrencia=2, **_):
    man = Manifesto()
    motor = hash_motor()
    empacotar()
    for props in sorted(glob.glob(caminho("diretor", "cap*.json"))):
        num = os.path.basename(props)[3:-5]
        if somente and num not in somente:
            continue
        destino = caminho(NOME, f"cap{num}.mp4")
        h = hashlib.sha1((open(props, "rb").read().decode() + motor).encode()).hexdigest()
        if not man.precisa(NOME, num, h, destino):
            log(NOME, f"cap {num}: reaproveitado"); continue
        tmp = destino[:-4] + ".tmp.mp4"
        t0 = time.time()
        r = subprocess.run(["npx", "remotion", "render", BUNDLE, "Capitulo", tmp, f"--props={props}", "--browser-executable=/usr/bin/google-chrome",
                            f"--concurrency={concorrencia}", "--crf=20", "--x264-preset=veryfast", "--log=error"],
                           cwd=os.path.join(RAIZ, "motion"), capture_output=True, text=True)
        if r.returncode != 0:
            log(NOME, f"cap {num}: FALHOU\n{r.stderr[-2000:]}"); continue
        os.replace(tmp, destino)
        man.marcar(NOME, num, h)
        quadros = json.load(open(props))["total"]
        log(NOME, f"cap {num}: {quadros} quadros em {time.time()-t0:.0f}s ({quadros/(time.time()-t0):.1f} q/s)")
