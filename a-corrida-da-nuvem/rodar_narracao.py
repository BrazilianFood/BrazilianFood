import json
from agentes import narrador
cenas = json.load(open("saida/roteiro.json", encoding="utf-8"))
narrador.executar(cenas)
