#!/usr/bin/env python3
"""Testes do verificador de referência 0.4.1.

Cada caso parte de exemplo.json, aplica uma mudança e confere quais
verificações falham. Mantém os casos da 0.3 que continuam valendo, com a
mudança esperada quando a 0.4 mudou a regra, e acrescenta um caso para cada
defeito reproduzido nas issues #6 a #21. A 0.4.1 acrescenta os casos da
saída em consoles que não usam UTF-8 (#22) e da linha de base com um
substituto isolado. Rodar com:  python -B testar.py
"""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.dont_write_bytecode = True
import verificar as v  # noqa: E402

with open(os.path.join(AQUI, "exemplo.json"), encoding="utf-8") as f:
    EXEMPLO = json.load(f)

falhou = 0


def marca(ok, nome, detalhe):
    global falhou
    print(("ok    " if ok else "FALHA ") + nome + ("" if ok else "  -> " + detalhe))
    falhou += not ok


def caso(nome, mudar, esperado, base=None, primeira=True, aviso=None, sem_aviso=None,
         nao_executadas=None, pasta=None):
    d = copy.deepcopy(EXEMPLO)
    mudar(d)
    try:
        r = v.verificar(d, base, primeira=primeira and base is None, pasta=pasta)
    except v.ErroDoVerificador as ex:
        marca(False, nome, "erro do verificador: %s" % ex)
        return None
    ok = sorted(r.falhas) == sorted(esperado)
    if aviso is not None:
        ok = ok and any(aviso in a for a in r.avisos)
    if sem_aviso is not None:
        ok = ok and not any(sem_aviso in a for a in r.avisos)
    if nao_executadas is not None:
        ok = ok and r.nao_executadas == set(nao_executadas)
    marca(ok, nome, "%s %s não executadas=%s" % (dict(r.falhas), r.avisos, sorted(r.nao_executadas)))
    return r


def erro_esperado(nome, mudar, trecho, base=None, primeira=True, pasta=None):
    d = copy.deepcopy(EXEMPLO)
    mudar(d)
    try:
        r = v.verificar(d, base, primeira=primeira, pasta=pasta)
        marca(False, nome, "esperava erro do verificador, veio %s" % dict(r.falhas))
    except v.ErroDoVerificador as ex:
        marca(trecho in str(ex), nome, "mensagem: %s" % ex)


def entrada(d, i):
    return [e for e in d["entradas"] if e["id"] == i][0]


def modulo(d, m):
    d["conformidade"]["modulos"].append(m)


nada = lambda d: None

# Núcleo
caso("exemplo é conforme", nada, [], aviso="entrada removida 't9c4k2m6yr'; sucessores",
     nao_executadas=["V3"])
caso("V1 resumo vazio", lambda d: entrada(d, "r2d8v6n1ja").update(resumo=""), ["V1"])
caso("#15 V1 nome só com espaços", lambda d: entrada(d, "r2d8v6n1ja").update(nome="   "), ["V1"])
caso("#15 V1 nome só com espaço não separável", lambda d: entrada(d, "r2d8v6n1ja").update(nome="\u00a0"), ["V1"])
caso("#15 V1 removida não booleana", lambda d: entrada(d, "r2d8v6n1ja").update(removida="sim"), ["V1"])
caso("V2 id duplicado", lambda d: entrada(d, "h5s1b7e2wq").update(id="p3x9m4c8tz"), ["V2", "V4"])
caso("V2 id com espaço", lambda d: entrada(d, "r2d8v6n1ja").update(id="r2 d8"), ["V2", "V4"])
caso("#8 V2 id fora do ASCII em NFD", lambda d: entrada(d, "r2d8v6n1ja").update(id="abc\u0327"), ["V2", "V4"])
caso("#8 id fora do ASCII em NFC é aceito",
     lambda d: (entrada(d, "r2d8v6n1ja").update(id="açaí"),
                entrada(d, "k7f2q9w3mx").update(resumo="Ver [[açaí]].")), [])
caso("#8 V4 ligação em NFD para id em NFC",
     lambda d: (entrada(d, "r2d8v6n1ja").update(id="açaí"),
                entrada(d, "k7f2q9w3mx").update(resumo="Ver [[ac\u0327aí]].")), ["V4"])
caso("V3 id sumiu", lambda d: d["entradas"].pop(), ["V3", "V4"], base=copy.deepcopy(EXEMPLO))
erro_esperado("#12 sem base e sem --primeira é erro", nada, "VF3", primeira=False)
caso("#12 --primeira mostra V3 não executada", nada, [], aviso="V3 não executada", nao_executadas=["V3"])
caso("V4 id inexistente", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Ver [[zzz]]."), ["V4"])
caso("V4 ligação sem fechar", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Ver [[abc"), ["V4"])
caso("V4 escape é texto", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Sintaxe: \\[[id]]."), [])
caso("#14 V4 quebra de linha dentro da ligação",
     lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Ver [[k7f2q9w3mx|o\ngerenciador]]."), ["V4"])
caso("#14 segundo | faz parte do texto exibido",
     lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Ver [[k7f2q9w3mx|a|b]]."), [])
caso("#14 barra invertida antes de outra coisa é literal",
     lambda d: entrada(d, "r2d8v6n1ja").update(resumo="Caminho C:\\temp e [[k7f2q9w3mx]]."), [])
caso("V5 item sem entrada", lambda d: d["universo"]["inventario"].append("config#nova"), ["V5"])
caso("V6 alvo fora do inventário", lambda d: entrada(d, "r2d8v6n1ja").update(alvo="src/x.js#f"), ["V5", "V6"])
caso("V7 inventário não é lista", lambda d: d["universo"].update(inventario="gerar"), ["V7"],
     nao_executadas=["V3", "V5", "V6"])

# Normalizações (seção 6)
caso("#8 nfc faz o alvo em NFD encontrar o item em NFC", nada, [])
caso("#8 sem nfc, o mesmo alvo falha em V5 e V6",
     lambda d: d["universo"].update(normalizacao=["barras"]), ["V5", "V6"])
caso("#7 a ordem declarada é a ordem aplicada",
     lambda d: d["universo"].update(normalizacao=["nfc", "barras"]), [], aviso="por último")
caso("#7 minusculas sem idioma",
     lambda d: (d["universo"].update(normalizacao=["barras", "minusculas", "nfc"]),
                d["universo"]["inventario"].append("ICONE"),
                d["entradas"].append({"id": "w8n3c5v1pz", "nome": "Ícone", "resumo": "Ícone da miniaba.",
                                      "alvo": "icone"})), [])
caso("#7 N4 itens que se confundem contam como um",
     lambda d: (d["universo"].update(normalizacao=["barras", "minusculas", "nfc"]),
                d["universo"]["inventario"].append("SRC/miniaba.js#abrirminiaba")), [],
     aviso="contam como um")
erro_esperado("#7 N3 normalização desconhecida é erro do verificador",
              lambda d: d["universo"].update(normalizacao=["dono/xyz", "barras"]), "N3")
caso("#5/#7 normalização inválida: V5 e V6 não executadas, sem cascata",
     lambda d: d["universo"].update(normalizacao=[{"x": 1}]), ["V7"], nao_executadas=["V3", "V5", "V6"])
caso("#5/#7 normalizacao como texto: sem cascata",
     lambda d: d["universo"].update(normalizacao="barras"), ["V7"], nao_executadas=["V3", "V5", "V6"])
caso("N2 nome sem / fora do protocolo", lambda d: d["universo"].update(normalizacao=["maiusculas"]), ["V7"])

# Serialização e versão
erro_esperado("#20 versão 0.3 é erro do verificador, com indicação", lambda d: d.update(protocolo="dicionario/0.3"),
              "versoes/0.3/verificar.py")
erro_esperado("#20 versão desconhecida é erro do verificador", lambda d: d.update(protocolo="dicionario-atomico/9.9"),
              "VF7")
caso("protocolo ausente é V1", lambda d: d.pop("protocolo"), ["V1"])
caso("#13 gerador precisa ser texto", lambda d: d["universo"].update(gerador=3), ["V7"])
caso("#5 modulos como texto", lambda d: d["conformidade"].update(modulos="M-FED"), ["V1"])
caso("#5 módulo sem versão", lambda d: modulo(d, "M-FED"), ["V1"])
caso("módulo em versão que o verificador não confere vira aviso", lambda d: modulo(d, "M-CAT/0.3"), [],
     aviso="M-CAT/0.3 não é conferido")

# Campos portadores (#9) e M-PAG (#14, #18)
caso("#5 secoes sem M-PAG não são conferidas",
     lambda d: entrada(d, "r2d8v6n1ja").update(secoes={"descricao": "[[nao-existe]]"}), [])
caso("secoes.descricao com M-PAG é portadora",
     lambda d: (modulo(d, "M-PAG/0.4"), entrada(d, "r2d8v6n1ja").update(secoes={"descricao": "[[nao-existe]]"})),
     ["V4"])
caso("#14 secoes.exemplos é literal: lista[[1]] em R",
     lambda d: (modulo(d, "M-PAG/0.4"), entrada(d, "r2d8v6n1ja").update(secoes={"exemplos": "x <- lista[[1]]"})), [])
caso("#18 chave extra em secoes é livre",
     lambda d: (modulo(d, "M-PAG/0.4"), entrada(d, "r2d8v6n1ja").update(secoes={"dono/nota": 3})), [])
caso("PAG1 secoes.descricao não textual",
     lambda d: (modulo(d, "M-PAG/0.4"), entrada(d, "r2d8v6n1ja").update(secoes={"descricao": 3})), ["M-PAG"])

# M-SUC (#19)
caso("#5 sucessores vazios", lambda d: entrada(d, "t9c4k2m6yr").update(sucessores=[]), ["M-SUC"])
caso("#5 sucessora de si mesma", lambda d: entrada(d, "t9c4k2m6yr").update(sucessores=["t9c4k2m6yr"]), ["M-SUC"])
caso("#9 sucessor inexistente falha em V4", lambda d: entrada(d, "t9c4k2m6yr").update(sucessores=["zzz"]), ["V4"])
caso("M-SUC sucessores não textuais com ligação para a removida",
     lambda d: entrada(d, "t9c4k2m6yr").update(sucessores=[True]), ["M-SUC"])
caso("M-SUC em entrada ativa", lambda d: entrada(d, "r2d8v6n1ja").update(sucessores=["k7f2q9w3mx"]), ["M-SUC"])
caso("sem M-SUC, sucessores é campo livre",
     lambda d: (d["conformidade"].update(modulos=[]), entrada(d, "r2d8v6n1ja").update(sucessores=[])), [])


def ciclo(d):
    d["entradas"].append({"id": "a1a1a1a1a1", "nome": "A", "resumo": "Antiga A.", "alvo": "config#a",
                          "removida": True, "sucessores": ["b2b2b2b2b2"]})
    d["entradas"].append({"id": "b2b2b2b2b2", "nome": "B", "resumo": "Antiga B.", "alvo": "config#b",
                          "removida": True, "sucessores": ["a1a1a1a1a1"]})


caso("#19 SUC4 ciclo A → B → A", ciclo, ["M-SUC"], aviso="nenhuma entrada ativa")


def sem_saida(d):
    d["entradas"].append({"id": "c3c3c3c3c3", "nome": "C", "resumo": "Antiga C.", "alvo": "config#c",
                          "removida": True})
    d["entradas"].append({"id": "d4d4d4d4d4", "nome": "D", "resumo": "Antiga D.", "alvo": "config#d",
                          "removida": True, "sucessores": ["c3c3c3c3c3"]})


caso("#19 SUC6 cadeia que não chega a uma ativa", sem_saida, [], aviso="nenhuma entrada ativa é alcançada")

# M-CAT (#17)
TAX = {"Interface": {}, "Funções": {"pai": "Interface"}, "Configurações": {}}


def cat(d, tax=TAX, sem=None):
    modulo(d, "M-CAT/0.4")
    d["taxonomia"] = copy.deepcopy(tax)
    for e in d["entradas"]:
        if e.get("removida") is not True and e["id"] != sem:
            e["categoria"] = "Funções" if "miniaba.js" in e["alvo"] else "Configurações"


caso("M-CAT conforme", cat, [])
caso("#17 CAT2 entrada ativa sem categoria", lambda d: cat(d, sem="r2d8v6n1ja"), ["M-CAT"])
caso("#17 CAT3 pai inexistente", lambda d: cat(d, {"Funções": {"pai": "Nada"}, "Configurações": {}}), ["M-CAT"])
caso("#17 CAT3 ciclo na taxonomia",
     lambda d: cat(d, {"Funções": {"pai": "Configurações"}, "Configurações": {"pai": "Funções"}}), ["M-CAT"])
caso("CAT1 sem taxonomia", lambda d: modulo(d, "M-CAT/0.4"), ["M-CAT"])

# M-HIS (#17)
REG = {"data": "2026-12-11", "versao": "1.0", "tipo": "criacao", "descricao": "Criada."}
caso("M-HIS registro válido",
     lambda d: (modulo(d, "M-HIS/0.4"), entrada(d, "r2d8v6n1ja").update(historico=[dict(REG)])), [])
caso("HIS2 tipo inexistente",
     lambda d: (modulo(d, "M-HIS/0.4"), entrada(d, "r2d8v6n1ja").update(historico=[dict(REG, tipo="mudanca")])),
     ["M-HIS"])
caso("HIS4 descricao é portadora",
     lambda d: (modulo(d, "M-HIS/0.4"),
                entrada(d, "r2d8v6n1ja").update(historico=[dict(REG, descricao="Ver [[zzz]].")])), ["V4"])
BASE_HIS = copy.deepcopy(EXEMPLO)
BASE_HIS["conformidade"]["modulos"].append("M-HIS/0.4")
caso("HIS3 mudança sem registro novo, com linha de base",
     lambda d: (modulo(d, "M-HIS/0.4"), entrada(d, "r2d8v6n1ja").update(nome="abrirMiniaba2")),
     ["M-HIS"], base=BASE_HIS)
caso("HIS3 mudança com registro novo",
     lambda d: (modulo(d, "M-HIS/0.4"),
                entrada(d, "r2d8v6n1ja").update(nome="abrirMiniaba2",
                                                historico=[dict(REG, tipo="alteracao", descricao="Renomeada.")])),
     [], base=BASE_HIS)

# Outros módulos
caso("COD1 M-COD exige fonte gerado", lambda d: modulo(d, "M-COD/0.4"), ["M-COD"], aviso="COD2 e COD3")
caso("MOD5 M-MIN sem M-NAV", lambda d: modulo(d, "M-MIN/0.4"), ["M-MIN"])
caso("M-MIN com M-NAV", lambda d: (modulo(d, "M-NAV/0.4"), modulo(d, "M-MIN/0.4")), [],
     aviso="regras são de exibição")
caso("GLO4 resumo maior que o limite",
     lambda d: (modulo(d, "M-GLO/0.4"), d.update(glosas={"limite_resumo": 100})), [], aviso="GLO4")
caso("GLO3 limite inválido",
     lambda d: (modulo(d, "M-GLO/0.4"), d.update(glosas={"limite_resumo": "cem"})), ["M-GLO"])
caso("FLX3 elemento de diagrama é portador",
     lambda d: (modulo(d, "M-FLX/0.4"),
                entrada(d, "r2d8v6n1ja").update(diagrama={"elementos": [{"entrada": "zzz"}]})), ["V4"])
caso("FLX2 diagrama sem elementos",
     lambda d: (modulo(d, "M-FLX/0.4"), entrada(d, "r2d8v6n1ja").update(diagrama={})), ["M-FLX"])
caso("I18N1 sem idioma", lambda d: modulo(d, "M-I18N/0.4"), ["M-I18N"])
caso("I18N4 tradução que falta vira aviso",
     lambda d: (modulo(d, "M-I18N/0.4"), d.update(idioma="pt-BR"),
                entrada(d, "r2d8v6n1ja").update(traducoes={"en": {"nome": "openTab", "resumo": "Opens a tab."}})),
     [], aviso="I18N4")
caso("I18N3 resumo traduzido é portador",
     lambda d: (modulo(d, "M-I18N/0.4"), d.update(idioma="pt-BR"),
                entrada(d, "r2d8v6n1ja").update(traducoes={"en": {"nome": "x", "resumo": "See [[zzz]]."}})), ["V4"])

# M-FED (#10)
tmp = tempfile.mkdtemp()
outro = os.path.join(tmp, "miniabas.json")
with open(outro, "w", encoding="utf-8") as f:
    json.dump({"protocolo": "dicionario-atomico/0.4", "universo": {"descricao": "x", "inventario": []},
               "entradas": [{"id": "abc", "nome": "A", "resumo": "A.", "alvo": "a"}]}, f)
with open(outro, "rb") as f:
    HASH = hashlib.sha256(f.read()).hexdigest()


def fed(ligacao, sha=HASH, local="miniabas.json"):
    def mudar(d):
        modulo(d, "M-FED/0.4")
        d["federacao"] = {"mini": {"local": local, "sha256": sha}}
        entrada(d, "r2d8v6n1ja")["resumo"] = "Ver %s." % ligacao
    return mudar


caso("ligação externa sem M-FED", lambda d: entrada(d, "r2d8v6n1ja").update(resumo="[[mini:abc]]"), ["V4"])
caso("#10 ligação externa resolve no export fixado", fed("[[mini:abc]]"), [], pasta=tmp)
caso("#10 FED3 id que não existe no export fixado", fed("[[mini:zzz]]"), ["V4"], pasta=tmp)
caso("FED1 prefixo não declarado", fed("[[outro:abc]]"), ["V4"], pasta=tmp)
caso("FED2 declaração sem sha256", fed("[[mini:abc]]", sha="x"), ["M-FED"], pasta=tmp)
erro_esperado("#10 FED4 hash diferente é erro do verificador", fed("[[mini:abc]]", sha="0" * 64), "FED4", pasta=tmp)
erro_esperado("#10 FED4 export ilegível é erro do verificador", fed("[[mini:abc]]", local="nao-existe.json"),
              "FED4", pasta=tmp)

# Linha de base e VF6 (#11, #12)
caso("#11 VF6 mesmo id, outra coisa: nome e alvo mudam juntos",
     lambda d: (entrada(d, "r2d8v6n1ja").update(nome="fecharTudo", resumo="Fecha todas as miniabas.",
                                                alvo="src/miniaba.js#fecharTudo"),
                d["universo"]["inventario"].__setitem__(1, "src/miniaba.js#fecharTudo")),
     [], base=copy.deepcopy(EXEMPLO), aviso="mudou nome e alvo")
r = caso("#11 só o alvo muda: relatório separa, sem aviso de VF6",
         lambda d: (entrada(d, "r2d8v6n1ja").update(alvo="src/abrir.js#abrirMiniaba"),
                    d["universo"]["inventario"].__setitem__(1, "src/abrir.js#abrirMiniaba")),
         [], base=copy.deepcopy(EXEMPLO), sem_aviso="VF6")
if r is not None:
    marca(r.relatorio["alteradas_alvo"] == ["r2d8v6n1ja"] and "r2d8v6n1ja" in r.relatorio["alvos"],
          "#11 relatório mostra o alvo anterior e o atual", str(r.relatorio))
BASE_REMOVIDA = copy.deepcopy(EXEMPLO)
entrada(BASE_REMOVIDA, "r2d8v6n1ja")["removida"] = True
BASE_REMOVIDA["universo"]["inventario"].remove("src/miniaba.js#abrirMiniaba")
caso("#11 VF6 reativação com outro alvo",
     lambda d: (entrada(d, "r2d8v6n1ja").update(alvo="src/abrir.js#abrirMiniaba"),
                d["universo"]["inventario"].__setitem__(1, "src/abrir.js#abrirMiniaba")),
     [], base=BASE_REMOVIDA, aviso="reativada com outro alvo")

# Linha de comando: códigos de saída (VF1, VF3, VF4, VF7) e linha de base na adoção (#12)
exemplo = os.path.join(AQUI, "exemplo.json")
script = os.path.join(AQUI, "verificar.py")


def saida(nome, args, esperado):
    p = subprocess.run([sys.executable, "-B", script] + args, capture_output=True, text=True)
    marca(p.returncode == esperado, nome, "código %d: %s" % (p.returncode, p.stderr.strip()))


def gravar(nome, doc):
    caminho = os.path.join(tmp, nome)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False)
    return caminho


base = os.path.join(tmp, "base.json")
saida("#3 --base inexistente sem --primeira é erro", [exemplo, "--base", base], 2)
saida("#12 sem --base nem --primeira é erro", [exemplo], 2)
saida("primeira verificação grava a base", [exemplo, "--primeira", "--base", base, "--gravar-base"], 0)
saida("segunda verificação usa a base", [exemplo, "--base", base], 0)
quebrado = os.path.join(tmp, "quebrado.json")
with open(quebrado, "w", encoding="utf-8") as f:
    f.write("{ não é json")
saida("dicionário ilegível é erro", [quebrado, "--primeira"], 2)
ruim = copy.deepcopy(EXEMPLO)
ruim["universo"]["inventario"].append("config#nova")
em_adocao = gravar("em_adocao.json", ruim)
saida("não conforme sai com 1", [em_adocao, "--primeira"], 1)
base_adocao = os.path.join(tmp, "base_adocao.json")
saida("#12 em adoção: só V5 falha, a base é gravada", [em_adocao, "--primeira", "--base", base_adocao, "--gravar-base"], 1)
marca(os.path.exists(base_adocao), "#12 a linha de base existe durante a adoção", "não foi gravada")
sumiu = copy.deepcopy(ruim)
sumiu["entradas"] = [e for e in sumiu["entradas"] if e["id"] != "t9c4k2m6yr"]
sumiu["entradas"][3]["resumo"] = "Configuração do efeito de fechar."
saida("#12 em adoção: um id que some é pego pela V3", [gravar("sumiu.json", sumiu), "--base", base_adocao], 1)
p = subprocess.run([sys.executable, "-B", script, gravar("sumiu2.json", sumiu), "--base", base_adocao, "--json"],
                   capture_output=True, text=True)
marca("V3" in json.loads(p.stdout)["falhas"], "#12 a falha da V3 aparece no resultado", p.stdout[:200])
saida("#20 dicionário 0.3 é erro do verificador", [os.path.join(AQUI, "..", "0.3", "exemplo.json"), "--primeira"], 2)
quebra = gravar("n3.json", dict(copy.deepcopy(EXEMPLO), universo=dict(EXEMPLO["universo"], normalizacao=["dono/x"])))
saida("#7 N3 normalização desconhecida sai com 2", [quebra, "--primeira"], 2)


# 0.4.1 · saída em qualquer console (#22) e falhas ao escrever (VF4)
def rodar(args, codificacao=None, stdout=subprocess.PIPE):
    env = dict(os.environ, PYTHONUTF8="0")
    if codificacao:
        env["PYTHONIOENCODING"] = codificacao
    return subprocess.run([sys.executable, "-B", script] + args, stdout=stdout,
                          stderr=subprocess.PIPE, env=env)


def sem_traceback(p):
    return b"Traceback" not in p.stderr


def utf8(dados):
    """O texto, se os bytes forem UTF-8 válido; senão, None (o caso falha sem quebrar o teste)."""
    try:
        return dados.decode("utf-8")
    except UnicodeDecodeError:
        return None


def json_utf8(dados):
    try:
        return json.loads(utf8(dados))
    except (TypeError, ValueError):
        return None


p = rodar([exemplo, "--primeira"], "cp1252")
texto = utf8(p.stdout) or ""
marca(p.returncode == 0 and "✓ V1" in texto and "CONFORME" in texto and sem_traceback(p),
      "#22 console cp1252: sai com 0 e escreve em UTF-8", "código %d: %r" % (p.returncode, p.stderr[-300:]))
p = rodar([exemplo, "--primeira", "--json"], "cp1252")
marca(p.returncode == 0 and (json_utf8(p.stdout) or {}).get("conforme") is True,
      "#22 console cp1252 com --json: JSON em UTF-8", "código %d: %r" % (p.returncode, p.stderr[-300:]))
p = rodar([exemplo], "ascii")
marca(p.returncode == 2 and "não há linha de base" in (utf8(p.stderr) or "") and sem_traceback(p),
      "#22 console ascii: o erro do verificador sai em UTF-8, com 2", "código %d: %r" % (p.returncode, p.stderr[-300:]))
ruim_ascii = copy.deepcopy(EXEMPLO)
ruim_ascii["universo"]["inventario"].append("configuração#nova")
p = rodar([gravar("ruim_ascii.json", ruim_ascii), "--primeira"], "ascii")
marca(p.returncode == 1 and "✗ V5" in (utf8(p.stdout) or "") and sem_traceback(p),
      "#22 console ascii: não conforme continua 1", "código %d: %r" % (p.returncode, p.stderr[-300:]))
if os.path.exists("/dev/full"):
    with open("/dev/full", "w") as cheio:
        p = rodar([exemplo, "--primeira"], stdout=cheio)
    marca(p.returncode == 2 and b"ERRO DO VERIFICADOR" in p.stderr and sem_traceback(p),
          "VF4 falha ao escrever o resultado é erro, com 2", "código %d: %r" % (p.returncode, p.stderr[-300:]))

substituto = copy.deepcopy(EXEMPLO)
substituto["entradas"][0]["resumo"] = "Abre o painel\ud800."
caminho_sub = os.path.join(tmp, "substituto.json")
with open(caminho_sub, "w", encoding="utf-8") as f:
    json.dump(substituto, f, ensure_ascii=True)
base_sub = os.path.join(tmp, "base_substituto.json")
p = rodar([caminho_sub, "--primeira", "--base", base_sub, "--gravar-base"])
fiel = False
if os.path.exists(base_sub):
    with open(base_sub, "rb") as f:
        fiel = json_utf8(f.read()) == substituto
marca(p.returncode == 0 and fiel and sem_traceback(p),
      "substituto isolado: a linha de base é gravada como cópia fiel", "código %d: %r" % (p.returncode, p.stderr[-300:]))
p = rodar([caminho_sub, "--base", base_sub])
marca(p.returncode == 0, "substituto isolado: a base gravada serve à verificação seguinte", "código %d" % p.returncode)
quebrada = copy.deepcopy(EXEMPLO)
quebrada["entradas"][0]["resumo"] = "Ver [[x\ud800]]."
caminho_q = os.path.join(tmp, "substituto_v4.json")
with open(caminho_q, "w", encoding="utf-8") as f:
    json.dump(quebrada, f, ensure_ascii=True)
p = rodar([caminho_q, "--primeira"])
marca(p.returncode == 1 and "✗ V4" in (utf8(p.stdout) or "") and sem_traceback(p),
      "substituto isolado numa mensagem de falha: sai com 1, sem quebrar", "código %d: %r" % (p.returncode, p.stderr[-300:]))
saida("VF4 linha de base em pasta que não existe é erro",
      [exemplo, "--primeira", "--base", os.path.join(tmp, "nao", "existe", "base.json"), "--gravar-base"], 2)

print("\n%s" % ("TODOS OS TESTES PASSARAM" if not falhou else "%d TESTE(S) FALHARAM" % falhou))
sys.exit(1 if falhou else 0)
