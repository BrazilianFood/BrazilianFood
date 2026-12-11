# -*- coding: utf-8 -*-
"""Agente SONOPLASTA.

Papel: fazer o som de cada capítulo, sincronizado à partitura do diretor:
  * voz: os trechos narrados nos quadros exatos em que o diretor os colocou;
  * trilha: composta para o "humor" do capítulo (agentes/sonoplasta_trilha.py, síntese própria,
    sem amostras de terceiros), com "ducking" — a música abaixa quando a voz fala e sobe nas pausas;
  * efeitos: sopro (whoosh) em zoom/chicote/subida, impacto grave em flash e anos, "tic" suave
    na entrada de cartões de pessoa. Tudo sintetizado aqui, com volume discreto.
Entradas: saida/diretor/capNN.json, saida/narrador/*.wav
Saída: saida/sonoplasta/capNN.wav (48 kHz estéreo, mesma duração do capítulo)
"""
import json, os
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, lfilter, butter
from .base import caminho, log
from .sonoplasta_trilha import compor, HUMORES

NOME = "sonoplasta"
TAXA = 48000
HUMORES.setdefault("misterio", dict(bpm=90, acordes=[[45, 57, 60, 64], [41, 53, 57, 60], [38, 50, 53, 57], [40, 52, 56, 59]], bumbo=[0, 10], chimbal=False, arpejo=True, forca=0.6))
HUMOR_DO_CAP = {}


def _ruido(n, rng):
    return rng.normal(0, 1, n).astype(np.float32)


def whoosh(rng, dur=0.55):
    n = int(dur * TAXA); t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 2
    out = np.zeros(n, np.float32); x = _ruido(n, rng)
    # filtro passa-banda que varre de 300 Hz a 4 kHz em blocos
    blocos = 24
    for k in range(blocos):
        a, b = k * n // blocos, (k + 1) * n // blocos
        fc = 300 * (4000 / 300) ** (k / blocos)
        bb, aa = butter(2, [fc * 0.6 / (TAXA / 2), min(0.99, fc * 1.6 / (TAXA / 2))], btype="band")
        out[a:b] = lfilter(bb, aa, x[a:b])
    out *= env
    pan = np.linspace(-0.8, 0.8, n)
    return np.stack([out * (1 - pan) / 2, out * (1 + pan) / 2], 1) / (np.max(np.abs(out)) or 1)


def impacto(rng, dur=1.2):
    n = int(dur * TAXA); t = np.arange(n) / TAXA
    f = 70 * np.exp(-t * 2.2) + 32
    boom = np.sin(2 * np.pi * np.cumsum(f) / TAXA) * np.exp(-t * 3.2)
    bb, aa = butter(2, 2500 / (TAXA / 2))
    estalo = lfilter(bb, aa, _ruido(n, rng)) * np.exp(-t * 40) * 0.6
    s = (boom + estalo).astype(np.float32)
    return np.stack([s, s], 1) / (np.max(np.abs(s)) or 1)


def tic(rng, dur=0.12):
    n = int(dur * TAXA); t = np.arange(n) / TAXA
    s = (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 60)).astype(np.float32)
    return np.stack([s, s], 1)


def _somar(alvo, som, i0, ganho):
    if i0 >= len(alvo):
        return
    m = min(len(som), len(alvo) - i0)
    alvo[i0:i0 + m] += som[:m] * ganho


def executar(humores, somente=None, **_):
    rng = np.random.default_rng(7)
    sfx = {"zoom": whoosh(rng, 0.5), "chicote": whoosh(rng, 0.35), "subida": whoosh(rng, 0.6), "flash": impacto(rng), "tic": tic(rng)}
    pasta = caminho("diretor", "x")[:-2]
    for arq in sorted(os.listdir(pasta)):
        if not arq.startswith("cap") or not arq.endswith(".json"):
            continue
        num = arq[3:-5]
        if somente and num not in somente:
            continue
        p = json.load(open(os.path.join(pasta, arq), encoding="utf-8"))
        dur = p["total"] / 30
        n = int(dur * TAXA) + 1
        voz = np.zeros(n, np.float32)
        for a in p["audio"]:
            w, sr = sf.read(caminho("narrador", a["arq"]), dtype="float32")
            if w.ndim > 1:
                w = w.mean(1)
            if sr != TAXA:
                w = resample_poly(w, TAXA, sr).astype(np.float32)
            _somar(voz, w, int(a["ini"] * TAXA), 1.0)
        # envelope da voz para o ducking (janela de 0,3 s, ataque rápido, soltura lenta)
        win = int(0.3 * TAXA)
        energia = np.sqrt(np.convolve(voz ** 2, np.ones(win) / win, mode="same"))
        fala = (energia > 0.02).astype(np.float32)
        bb, aa = butter(1, 1.5 / (TAXA / 2))
        fala = np.clip(lfilter(bb, aa, fala) * 1.2, 0, 1)
        musica = compor(humores.get(num, "curioso"), dur + 0.1, int(num) + 11)[:n]
        if len(musica) < n:
            musica = np.pad(musica, ((0, n - len(musica)), (0, 0)))
        ganho_m = (0.30 - 0.20 * fala)[:, None]  # 0,30 nas pausas, 0,10 sob a voz
        # entrada e saída suaves da música no capítulo
        rampa = int(1.5 * TAXA)
        ganho_m[:rampa, 0] *= np.linspace(0, 1, rampa); ganho_m[-rampa:, 0] *= np.linspace(1, 0, rampa)
        mix = musica * ganho_m + np.stack([voz, voz], 1) * 0.95
        efeitos = np.zeros((n, 2), np.float32)
        for b in p["beats"][1:]:
            i0 = int(b["ini"] / 30 * TAXA)
            if b["trans"] in ("zoom", "chicote", "subida"):
                _somar(efeitos, sfx[b["trans"]], max(0, i0 - int(0.18 * TAXA)), 0.16)
            elif b["trans"] == "flash":
                _somar(efeitos, sfx["flash"], i0, 0.30)
            if b["tipo"] == "pessoa":
                _somar(efeitos, sfx["tic"], i0 + int(0.35 * TAXA), 0.10)
            if b["tipo"] == "ano":
                _somar(efeitos, sfx["flash"], i0 + int(0.25 * TAXA), 0.22)
        mix += efeitos
        pico = np.max(np.abs(mix)) or 1
        if pico > 0.98:
            mix *= 0.98 / pico
        sf.write(caminho(NOME, f"cap{num}.wav"), mix.astype(np.float32), TAXA, subtype="PCM_16")
        log(NOME, f"cap {num}: {dur:.1f}s, {len(p['audio'])} falas, {len(p['beats'])-1} efeitos de transição")
