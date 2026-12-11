# -*- coding: utf-8 -*-
"""Agente TRILHA.

Papel: compor a trilha de cada capítulo segundo o "humor" do roteiro, agora com ritmo: pad de
acordes, baixo, bumbo, chimbal e arpejo, sintetizados com numpy (sem amostras externas, sem
direitos autorais). Os capítulos são emendados com fusão de 2,5 s e gravados em blocos
(streaming), o que mantém a memória baixa mesmo em 45 minutos.
Entradas: saida/roteiro.json, saida/legendista/linha_tempo.json
Saída: saida/trilha/trilha.wav (48 kHz, estéreo, mesma duração do vídeo)
Para mudar o clima de um capítulo, troque "humor" no cabeçalho do capítulo; para criar um humor,
acrescente uma entrada em HUMORES.
"""
import numpy as np
from .base import caminho, config, Manifesto, impressao, log

NOME = "trilha"
TAXA = 48000
N = lambda s: 440 * 2 ** ((s - 69) / 12)

# bpm; acordes (MIDI, um por compasso); bumbo: posições em semicolcheias (0..15); chimbal; arpejo; intensidade
HUMORES = {
    "abertura":  dict(bpm=96, acordes=[[45, 57, 60, 64], [41, 53, 57, 60], [43, 55, 59, 62], [40, 52, 55, 59]], bumbo=[0, 8], chimbal=True, arpejo=True, forca=0.8),
    "euforia":   dict(bpm=112, acordes=[[50, 62, 66, 69], [47, 59, 62, 66], [43, 55, 59, 62], [45, 57, 61, 64]], bumbo=[0, 4, 8, 12], chimbal=True, arpejo=True, forca=1.0),
    "curioso":   dict(bpm=100, acordes=[[48, 60, 64, 67], [45, 57, 60, 64], [41, 53, 57, 60], [43, 55, 59, 62]], bumbo=[0, 10], chimbal=True, arpejo=True, forca=0.75),
    "tensao":    dict(bpm=92, acordes=[[40, 52, 55, 59], [41, 53, 56, 60], [38, 50, 53, 57], [40, 52, 55, 58]], bumbo=[0, 3, 8], chimbal=True, arpejo=False, forca=0.7),
    "frio":      dict(bpm=88, acordes=[[38, 50, 53, 57], [36, 48, 51, 55], [34, 46, 50, 53], [36, 48, 51, 55]], bumbo=[0, 8], chimbal=False, arpejo=True, forca=0.6),
    "oriente":   dict(bpm=104, acordes=[[45, 57, 59, 64], [43, 55, 57, 62], [41, 53, 55, 60], [43, 55, 57, 62]], bumbo=[0, 6, 8], chimbal=True, arpejo=True, forca=0.85),
    "deserto":   dict(bpm=98, acordes=[[45, 57, 58, 64], [43, 55, 58, 62], [45, 57, 61, 64], [46, 58, 61, 65]], bumbo=[0, 7, 10], chimbal=True, arpejo=True, forca=0.8),
    "otimista":  dict(bpm=108, acordes=[[48, 60, 64, 71], [53, 65, 69, 72], [45, 57, 60, 67], [43, 55, 59, 62]], bumbo=[0, 4, 8, 12], chimbal=True, arpejo=True, forca=0.9),
    "futuro":    dict(bpm=116, acordes=[[49, 61, 65, 68], [46, 58, 61, 65], [44, 56, 60, 63], [42, 54, 58, 61]], bumbo=[0, 4, 8, 12], chimbal=True, arpejo=True, forca=1.0),
    "reflexivo": dict(bpm=84, acordes=[[48, 60, 64, 67], [41, 53, 57, 64], [43, 55, 59, 62], [45, 57, 60, 64]], bumbo=[0], chimbal=False, arpejo=True, forca=0.5),
}


def _env(n, ataque, queda):
    t = np.arange(n) / TAXA
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-t / queda)


def compor(humor, dur, semente):
    h = HUMORES.get(humor, HUMORES["curioso"])
    rng = np.random.default_rng(semente)
    n = int(dur * TAXA)
    L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    semi = 60 / h["bpm"] / 4
    comp = semi * 16
    t_all = np.arange(n) / TAXA
    # pad (um acorde por compasso, fusão suave)
    for k in range(int(dur // comp) + 2):
        ac = h["acordes"][k % len(h["acordes"])]
        a0, a1 = int(max(0, (k * comp - 0.6) * TAXA)), int(min(n, ((k + 1) * comp + 0.6) * TAXA))
        if a0 >= n: break
        tt = t_all[a0:a1]; loc = tt - k * comp
        env = np.clip((loc + 0.6) / 1.2, 0, 1) * np.clip((comp + 0.6 - loc) / 1.2, 0, 1)
        for j, nota in enumerate(ac[1:]):
            f = N(nota); fase = rng.uniform(0, 6.28)
            s = (np.sin(2 * np.pi * f * tt + fase) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt)) * 0.16 * env
            p = 0.3 + 0.4 * (j / 3)
            L[a0:a1] += s * (1 - p); R[a0:a1] += s * p
    # sequência rítmica
    kick = (np.sin(2 * np.pi * np.cumsum(np.linspace(110, 42, int(0.28 * TAXA))) / TAXA) * _env(int(0.28 * TAXA), 0.002, 0.09)).astype(np.float32)
    ruido = rng.normal(0, 1, int(0.05 * TAXA)).astype(np.float32)
    hat = np.diff(ruido, prepend=0) * _env(len(ruido), 0.001, 0.012).astype(np.float32)
    passo = 0
    while passo * semi < dur:
        i0 = int(passo * semi * TAXA)
        pos = passo % 16
        ac = h["acordes"][(passo // 16) % len(h["acordes"])]
        if pos in h["bumbo"]:
            m = min(len(kick), n - i0); L[i0:i0 + m] += kick[:m] * 0.55 * h["forca"]; R[i0:i0 + m] += kick[:m] * 0.55 * h["forca"]
        if h["chimbal"] and pos % 4 == 2:
            m = min(len(hat), n - i0); L[i0:i0 + m] += hat[:m] * 0.10 * h["forca"]; R[i0:i0 + m] += hat[:m] * 0.13 * h["forca"]
        if pos % 2 == 0:  # baixo em colcheias
            nb = int(semi * 2 * TAXA); m = min(nb, n - i0)
            f = N(ac[0] - 12 if ac[0] > 40 else ac[0])
            tt = np.arange(m) / TAXA
            b = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * _env(m, 0.005, 0.16) * 0.22 * h["forca"]
            L[i0:i0 + m] += b; R[i0:i0 + m] += b
        if h["arpejo"]:  # arpejo em semicolcheias
            nota = ac[1:][passo % 3] + 12
            m = min(int(0.3 * TAXA), n - i0); tt = np.arange(m) / TAXA
            a = np.sin(2 * np.pi * N(nota) * tt) * _env(m, 0.002, 0.07) * 0.07
            p = 0.5 + 0.35 * np.sin(passo * 0.7)
            L[i0:i0 + m] += a * (1 - p); R[i0:i0 + m] += a * p
        passo += 1
    out = np.stack([L, R], 1)
    return (out / (np.max(np.abs(out)) or 1)).astype(np.float32)


def executar(cenas, linha_tempo, **_):
    import soundfile as sf
    cfg = config(); fps = cfg["video"]["fps"]
    caps = []
    for c in cenas:
        d = linha_tempo[c["id"]]["frames"] / fps
        if caps and caps[-1][0] == c["capitulo"]:
            caps[-1][2] += d
        else:
            caps.append([c["capitulo"], c["humor"], d])
    destino = caminho(NOME, "trilha.wav")
    h = impressao(caps, HUMORES, open(__file__, encoding="utf-8").read())
    man = Manifesto()
    if not man.precisa(NOME, "trilha", h, destino):
        log(NOME, "trilha reaproveitada"); return destino
    xf = int(2.5 * TAXA)
    total = sum(int(round(d * TAXA)) for _, _, d in caps)
    cauda = None
    escritos = 0
    with sf.SoundFile(destino, "w", TAXA, 2, subtype="PCM_16") as arq:
        for i, (cap, humor, d) in enumerate(caps):
            n = int(round(d * TAXA))
            bloco = compor(humor, (n + xf) / TAXA, i)  # inclui a cauda para a fusão com o próximo
            if i == 0:
                f = int(3 * TAXA); bloco[:f] *= np.linspace(0, 1, f)[:, None]
            if cauda is not None:
                bloco[:xf] = bloco[:xf] * np.linspace(0, 1, xf)[:, None] + cauda * np.linspace(1, 0, xf)[:, None]
            corpo, cauda = bloco[:n], bloco[n:n + xf]
            if i == len(caps) - 1:
                f = int(5 * TAXA); corpo[-f:] *= np.linspace(1, 0, f)[:, None]
            arq.write(corpo * 0.85); escritos += len(corpo)
    man.marcar(NOME, "trilha", h)
    log(NOME, f"{len(caps)} capítulos, {escritos / TAXA / 60:.1f} min")
    return destino
