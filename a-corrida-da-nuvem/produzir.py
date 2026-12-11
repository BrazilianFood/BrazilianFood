# -*- coding: utf-8 -*-
"""Maestro da produção v02. Roda os agentes em ordem; cada um tem cache e só refaz o que mudou.

    python produzir.py                 # tudo
    python produzir.py --ate diretor   # para depois do diretor
    python produzir.py --so 05 07      # só esses capítulos nas etapas de imagem e som

Ordem: roteirista (+estilista, +verificador) → narrador → diretor → sonoplasta → renderizador → montador
"""
import argparse, json
from agentes import roteirista, narrador, diretor, sonoplasta, renderizador, montador

ETAPAS = ["roteirista", "narrador", "diretor", "sonoplasta", "renderizador", "montador"]
ap = argparse.ArgumentParser()
ap.add_argument("--ate", default="montador", choices=ETAPAS)
ap.add_argument("--de", default="roteirista", choices=ETAPAS)
ap.add_argument("--so", nargs="*")
a = ap.parse_args()
fazer = ETAPAS[ETAPAS.index(a.de): ETAPAS.index(a.ate) + 1]

cenas = roteirista.executar() if "roteirista" in fazer else json.load(open("saida/roteiro.json", encoding="utf-8"))
humores = {c["capitulo"]: c.get("humor", "curioso") for c in cenas}
if "narrador" in fazer:
    narrador.executar(cenas)
if "diretor" in fazer:
    diretor.executar(cenas)
if "sonoplasta" in fazer:
    sonoplasta.executar(humores, somente=a.so)
if "renderizador" in fazer:
    renderizador.executar(somente=a.so)
if "montador" in fazer:
    montador.executar()
