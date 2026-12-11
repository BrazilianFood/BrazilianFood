#!/bin/bash
# renderiza os capítulos pedidos, um após o outro; refaz a partitura antes de cada um
# (assim fotos que o iconógrafo baixou nesse meio-tempo já entram no capítulo seguinte)
cd /home/claude/corrida2
for c in "$@"; do
  /home/claude/venv312/bin/python produzir.py --de diretor --ate renderizador --so $c
done
echo FIM
