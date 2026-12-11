# -*- coding: utf-8 -*-
"""Agente MONTADOR.

Papel: juntar imagem e som. Para cada capítulo, une o vídeo do renderizador ao som do sonoplasta;
depois emenda os capítulos sem reencodar o vídeo, normaliza a loudness do áudio final para
-16 LUFS (padrão de plataformas de vídeo), grava marcadores de capítulo no MP4 e gera a legenda
.srt a partir das palavras cronometradas pelo diretor.
Entradas: saida/renderizador/capNN.mp4, saida/sonoplasta/capNN.wav, saida/diretor/capNN.json
Saídas: saida/montador/final.mp4, saida/montador/final.srt, saida/montador/capitulos.txt
"""
import glob, json, os, subprocess
from .base import caminho, log

NOME = "montador"


def _ts(s):
    h, r = divmod(s, 3600); m, r = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(r):02d},{int(round((r - int(r)) * 1000)) % 1000:03d}"


def executar(**_):
    caps = sorted(glob.glob(caminho("renderizador", "cap*.mp4")))
    caps = [c for c in caps if not c.endswith(".tmp.mp4")]
    lista = caminho(NOME, "lista.txt"); audios = caminho(NOME, "audios.txt")
    meta = [";FFMETADATA1", "title=A Corrida da Nuvem (v02)", "artist=Documentário gerado por agentes · BrazilianFood"]
    srt, n_srt, t0 = [], 1, 0.0
    with open(lista, "w") as fl, open(audios, "w") as fa:
        for v in caps:
            num = os.path.basename(v)[3:-4]
            p = json.load(open(caminho("diretor", f"cap{num}.json"), encoding="utf-8"))
            dur = p["total"] / 30
            fl.write(f"file '{v}'\n"); fa.write(f"file '{caminho('sonoplasta', f'cap{num}.wav')}'\n")
            meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(t0*1000)}", f"END={int((t0+dur)*1000)}", f"title={num} · {p['cap']['titulo']}"]
            grupos = {}
            for w in p["palavras"]:
                grupos.setdefault(w["g"], []).append(w)
            gs = sorted(grupos.values(), key=lambda g: g[0]["f"])
            for k, g in enumerate(gs):
                ini = g[0]["f"] / 30
                fim = min((gs[k + 1][0]["f"] / 30) if k + 1 < len(gs) else dur, ini + 0.4 + 0.42 * len(g) + 1.2)
                srt.append(f"{n_srt}\n{_ts(t0+ini)} --> {_ts(t0+fim)}\n{' '.join(x['w'] for x in g)}\n"); n_srt += 1
            t0 += dur
    open(caminho(NOME, "capitulos.txt"), "w").write("\n".join(meta) + "\n")
    open(caminho(NOME, "final.srt"), "w", encoding="utf-8").write("\n".join(srt))
    video = caminho(NOME, "video.mp4"); audio = caminho(NOME, "audio.m4a"); final = caminho(NOME, "final.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-an", "-c", "copy", video], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", audios, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "192k", audio], check=True)
    tmp = final[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-i", caminho(NOME, "capitulos.txt"), "-map", "0:v", "-map", "1:a",
                    "-map_metadata", "2", "-map_chapters", "2", "-c", "copy", "-movflags", "+faststart", "-metadata:s:a:0", "language=por", tmp], check=True)
    os.replace(tmp, final)
    log(NOME, f"{len(caps)} capítulos, {t0/60:.1f} min, {n_srt-1} legendas → {final}")
    return final
