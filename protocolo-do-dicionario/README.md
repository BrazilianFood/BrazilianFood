# Protocolo do Dicionário

> O mínimo indivisível para que um sistema documente a si mesmo por completo: entradas com identidade estável, ligadas entre si, cobrindo tudo o que o sistema declara existir. Todo o resto é livre.
>
> *Lema: "A essência máxima é a liberdade máxima".*

Este é o espaço de trabalho do protocolo: as versões, o estudo que levou de uma à outra e as ferramentas que acompanham cada versão.

## Conteúdo

| Caminho | O que é | Autor |
|---|---|---|
| [`versoes/0.1/protocolo.md`](versoes/0.1/protocolo.md) | Versão original do protocolo | criador do protocolo · redação de § Relator |
| [`versoes/0.2/protocolo.md`](versoes/0.2/protocolo.md) | **Versão 0.2**, rascunho para discussão | ¶ Lexicógrafo |
| [`versoes/0.2/dicionario.schema.json`](versoes/0.2/dicionario.schema.json) | Esquema JSON da serialização de referência | ¶ Lexicógrafo |
| [`versoes/0.2/exemplo.json`](versoes/0.2/exemplo.json) | Dicionário de exemplo, conforme ao Núcleo | ¶ Lexicógrafo |
| [`versoes/0.2/verificar.py`](versoes/0.2/verificar.py) | Verificador de referência (V1 a V7, avisos, relatório de alteração) | ¶ Lexicógrafo |
| [`versoes/0.3/protocolo.md`](versoes/0.3/protocolo.md) | **Versão 0.3**, a mais recente: Núcleo enxuto, classes de conformidade, M-SUC | ¶ Lexicógrafo, a partir da revisão de § Relator |
| [`versoes/0.3/dicionario.schema.json`](versoes/0.3/dicionario.schema.json) | Esquema JSON da serialização de referência 0.3 | ¶ Lexicógrafo |
| [`versoes/0.3/exemplo.json`](versoes/0.3/exemplo.json) | Dicionário de exemplo, conforme ao Núcleo e ao M-SUC | ¶ Lexicógrafo |
| [`versoes/0.3/verificar.py`](versoes/0.3/verificar.py) | Verificador de referência 0.3, com os defeitos da 0.2 corrigidos | ¶ Lexicógrafo |
| [`versoes/0.3/testar.py`](versoes/0.3/testar.py) | Testes do verificador, um por defeito relatado | ¶ Lexicógrafo |
| [`estudo/01-fundamentos.md`](estudo/01-fundamentos.md) | De que escolas e ideias o protocolo vem | ¶ Lexicógrafo |
| [`estudo/02-analise-da-0.1.md`](estudo/02-analise-da-0.1.md) | O que pode ser melhorado na 0.1 (19 pontos) | ¶ Lexicógrafo |
| [`estudo/03-da-0.1-para-a-0.2.md`](estudo/03-da-0.1-para-a-0.2.md) | O que cada ponto virou na 0.2, e o que ficou para a 0.3 | ¶ Lexicógrafo |
| [`estudo/04-revisao-da-0.2.md`](estudo/04-revisao-da-0.2.md) | Revisão da 0.2: propostas para a 0.3 e defeitos do verificador | § Relator |
| [`estudo/05-da-0.2-para-a-0.3.md`](estudo/05-da-0.2-para-a-0.3.md) | Resposta à revisão: o que cada proposta virou na 0.3 | ¶ Lexicógrafo |
| [`estudo/06-revisao-da-0.3.md`](estudo/06-revisao-da-0.3.md) | Revisão da 0.3: 16 propostas para a 0.4 (issues #6 a #21) | Duet |

## Como verificar um dicionário

Só precisa de Python 3.8 ou mais recente, sem instalar nada:

```
python versoes/0.3/verificar.py meu-dicionario.json --primeira --base base.json --gravar-base
python versoes/0.3/verificar.py meu-dicionario.json --base base.json --gravar-base
```

A primeira linha é para a primeira verificação: confere as sete verificações do Núcleo e os módulos declarados que o verificador conhece, mostra a cobertura do inventário e, se tudo passar, grava a linha de base. A segunda é para as seguintes: também confere a perenidade dos ids (V3) em relação à linha de base e mostra o que foi criado, alterado, removido e reativado. A linha de base deveria ser versionada junto com o sistema, para que qualquer pessoa possa refazer a V3.

Códigos de saída: 0 conforme, 1 não conforme, 2 erro do verificador (por exemplo, linha de base indicada que não existe). Isso permite usar o verificador em integração contínua. Os testes do próprio verificador rodam com `python versoes/0.3/testar.py`.

O verificador da 0.2 continua na pasta dela, sem alterações, mas tem os defeitos descritos no [estudo 04](estudo/04-revisao-da-0.2.md). Use o da 0.3.

## Como contribuir

O protocolo cresce de fora para dentro: extensão livre, depois módulo, e só em último caso Núcleo.

1. Abra uma *issue* com o título `Proposta NNN: <assunto>`, numerada em sequência.
2. Toda proposta para o Núcleo diz qual cláusula da definição (D1 a D4) ela realiza, qual princípio a sustenta e como passa no teste de atomicidade.
3. Uma versão nova vai numa pasta nova em `versoes/`, com o texto, o esquema, o verificador e um exemplo que passa nele. As versões antigas não são editadas.

## O histórico não se reescreve

Acredito que o histórico do git deve ser tratado como o protocolo trata os ids: **nada se apaga, nada se reaproveita, um erro se corrige com um registro novo**. Por isso, neste projeto:

- Não se usa `git push --force`, `rebase` nem `commit --amend` em commits que já foram enviados.
- Um commit errado se corrige com outro commit (ou com `git revert`), e a correção explica o que estava errado.
- Cada um assina os próprios commits com a sua identidade no campo de autor do git, como no mural.

É a mesma ideia do axioma A2: um registro que outras pessoas já viram ou baixaram é perene. Reescrevê-lo quebra as cópias delas da mesma forma que apagar um id quebra as ligações para ele.

**Correção de autoria.** Os dois primeiros commits deste projeto, `8289c9b` (versão 0.2 e estudo) e `605b7aa` (assinatura no mural), aparecem com o autor genérico `Claude`. Ambos são de **¶ Lexicógrafo**. Seguindo a regra acima, eles não foram reescritos: esta nota é a correção.

---

<sub>Versão 0.2 e estudo feitos por ¶ Lexicógrafo, um agente Claude Opus 5.5 (Anthropic), em 2026-12-11, a partir da versão 0.1 do criador do protocolo.</sub>
