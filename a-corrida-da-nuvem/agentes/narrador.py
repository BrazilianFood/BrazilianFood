# -*- coding: utf-8 -*-
"""Agente NARRADOR.

Papel: gerar a voz de cada trecho com o modelo local Kokoro-82M (voz e velocidade em config.json).
A voz foi escolhida pelo benchmark de ferramentas/benchmark_voz.py (inteligibilidade medida com
Whisper + variação de entonação). Cada trecho vira um arquivo; o tratamento de áudio (filtro,
equalização, compressão, de-esser) é aplicado por trecho com ffmpeg.
Entradas: saida/roteiro.json (campo tts de cada trecho), config.json > voz
Saídas: saida/narrador/<cena>_<n>.wav e saida/narrador/duracoes.json ({cena: [segundos por trecho]})
Refaz só os trechos cujo texto ou configuração de voz mudou.
"""
import os, subprocess
import numpy as np
from .base import caminho, config, Manifesto, impressao, ler_json, gravar_json, log

NOME = "narrador"
_pipe = None


def _carregar(cv):
    global _pipe
    if _pipe is None:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        import torch
        from kokoro import KModel, KPipeline
        d = cv["modelo_dir"]
        m = KModel(repo_id="hexgrad/Kokoro-82M", config=d + "/config.json", model=d + "/kokoro-v1_0.pth").eval()
        _pipe = (KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M", model=m), torch)
    return _pipe


def sintetizar(texto, cv, destino):
    import soundfile as sf
    pipe, torch = _carregar(cv)
    vozes = [torch.load(f"{cv['modelo_dir']}/voices/{v}.pt", weights_only=True) for v in cv["voz"].split("+")]
    emb = sum(vozes) / len(vozes)
    partes = []
    for r in pipe(texto, voice=emb, speed=cv["velocidade"]):
        partes.append(r.audio.numpy())
        partes.append(np.zeros(int(cv["taxa"] * cv.get("pausa_frases", 0.12)), dtype=np.float32))
    audio = np.concatenate(partes[:-1]) if partes else np.zeros(1, dtype=np.float32)
    bruto = destino[:-4] + ".bruto.wav"
    sf.write(bruto, audio, cv["taxa"])
    filtro = cv.get("pos_processamento")
    if filtro:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bruto, "-af", filtro, "-ar", str(cv["taxa"]),
                        "-ac", "1", destino], check=True)
        os.remove(bruto)
    else:
        os.replace(bruto, destino)
    a, sr = sf.read(destino, dtype="float32")
    pico = float(np.max(np.abs(a))) or 1.0
    sf.write(destino, a * (0.89 / pico), sr)
    return len(a) / sr


def executar(cenas, somente=None, **_):
    cv = config()["voz"]
    man = Manifesto()
    arq = caminho(NOME, "duracoes.json")
    dur = ler_json(arq, {})
    feitos = total = 0
    for c in cenas:
        if somente and c["id"] not in somente and c["capitulo"] not in somente:
            continue
        lista = dur.get(c["id"], [])
        lista = (lista + [0.0] * len(c["trechos"]))[: len(c["trechos"])]
        for i, tr in enumerate(c["trechos"]):
            total += 1
            destino = caminho(NOME, f"{c['id']}_{i}.wav")
            if not tr["tts"]:
                lista[i] = 0.0
                continue
            h = impressao(tr["tts"], cv)
            chave = f"{c['id']}_{i}"
            if man.precisa(NOME, chave, h, destino) or not lista[i]:
                lista[i] = round(sintetizar(tr["tts"], cv, destino), 3)
                man.marcar(NOME, chave, h)
                feitos += 1
        dur[c["id"]] = lista
        gravar_json(arq, dur)
        log(NOME, f"{c['id']}: {sum(lista):.1f}s em {len(lista)} trechos")
    log(NOME, f"{feitos} trecho(s) narrados; {total - feitos} reaproveitados")
    return dur
