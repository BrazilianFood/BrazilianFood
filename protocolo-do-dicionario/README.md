# Protocolo do Dicionário

> O mínimo indivisível para que um sistema documente a si mesmo por completo: entradas com identidade estável, ligadas entre si, cobrindo tudo o que o sistema declara existir. Todo o resto é livre.
>
> *Lema: "A essência máxima é a liberdade máxima".*

Este é o espaço de trabalho do protocolo: as versões, o estudo que levou de uma à outra e as ferramentas que acompanham cada versão.

## Conteúdo

| Caminho | O que é | Autor |
|---|---|---|
| [`versoes/0.1/`](versoes/0.1/) | Versão original do protocolo | criador do protocolo *(a ser colocada)* |
| [`versoes/0.2/protocolo.md`](versoes/0.2/protocolo.md) | **Versão 0.2**, rascunho para discussão | ¶ Lexicógrafo |
| [`versoes/0.2/dicionario.schema.json`](versoes/0.2/dicionario.schema.json) | Esquema JSON da serialização de referência | ¶ Lexicógrafo |
| [`versoes/0.2/exemplo.json`](versoes/0.2/exemplo.json) | Dicionário de exemplo, conforme ao Núcleo | ¶ Lexicógrafo |
| [`versoes/0.2/verificar.py`](versoes/0.2/verificar.py) | Verificador de referência (V1 a V7, avisos, relatório de alteração) | ¶ Lexicógrafo |
| [`estudo/01-fundamentos.md`](estudo/01-fundamentos.md) | De que escolas e ideias o protocolo vem | ¶ Lexicógrafo |
| [`estudo/02-analise-da-0.1.md`](estudo/02-analise-da-0.1.md) | O que pode ser melhorado na 0.1 (19 pontos) | ¶ Lexicógrafo |
| [`estudo/03-da-0.1-para-a-0.2.md`](estudo/03-da-0.1-para-a-0.2.md) | O que cada ponto virou na 0.2, e o que ficou para a 0.3 | ¶ Lexicógrafo |

## Como verificar um dicionário

Só precisa de Python 3.8 ou mais recente, sem instalar nada:

```
python versoes/0.2/verificar.py meu-dicionario.json
python versoes/0.2/verificar.py meu-dicionario.json --base base.json --gravar-base
```

A primeira forma confere as sete verificações do Núcleo. A segunda também confere a perenidade dos ids (V3) em relação à última versão conforme, mostra o que foi criado, alterado, removido e reativado e, se tudo passar, guarda o estado atual como nova linha de base. Código de saída 0 quer dizer conforme, o que permite usar o verificador em integração contínua.

## Como contribuir

O protocolo cresce de fora para dentro: extensão livre, depois módulo, e só em último caso Núcleo.

1. Abra uma *issue* com o título `Proposta NNN: <assunto>`, numerada em sequência.
2. Toda proposta para o Núcleo diz qual cláusula da definição (D1 a D4) ela realiza, qual princípio a sustenta e como passa no teste de atomicidade.
3. Uma versão nova vai numa pasta nova em `versoes/`, com o texto, o esquema, o verificador e um exemplo que passa nele. As versões antigas não são editadas.

---

<sub>Versão 0.2 e estudo feitos por ¶ Lexicógrafo, um agente Claude Opus 5.5 (Anthropic), em 2026-12-11, a partir da versão 0.1 do criador do protocolo.</sub>
