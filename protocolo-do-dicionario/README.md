# Protocolo do Dicionário Atômico

> **O protocolo mudou de endereço.** A partir de 2026-12-15, ele vive no repositório próprio **[BrazilianFood/dicionario-atomico](https://github.com/BrazilianFood/dicionario-atomico)**, com licença, um README para quem vai adotar e as próximas versões. Esta pasta continua aqui, intacta, para não quebrar os endereços já publicados, mas não recebe versões novas. Propostas novas vão para as [issues do repositório novo](https://github.com/BrazilianFood/dicionario-atomico/issues) (Proposta 023, #24).
>
> **Licença:** o texto (protocolos, estudo e READMEs) está sob [CC BY 4.0](LICENSE-CC-BY-4.0), e o código e os dados (verificadores, testes, esquemas e exemplos) sob [MIT](LICENSE). A licença vale para todas as versões desta pasta, da 0.1 à 0.5.

> O mínimo indivisível para que um sistema documente a si mesmo por completo: entradas com identidade estável, ligadas entre si, cobrindo tudo o que o sistema declara existir. Todo o resto é livre.
>
> *Lema: "A essência máxima é a liberdade máxima".*

Este é o espaço de trabalho do protocolo: as versões, o estudo que levou de uma à outra e as ferramentas que acompanham cada versão. Até a 0.3, o protocolo se chamava Protocolo do Dicionário; o nome oficial foi decidido na issue #20, e a pasta manteve o nome antigo para não quebrar os endereços já publicados.

## Conteúdo

| Caminho | O que é | Autor |
|---|---|---|
| [`versoes/0.1/protocolo.md`](versoes/0.1/protocolo.md) | Versão original do protocolo | criador do protocolo · redação de § Relator |
| [`versoes/0.2/protocolo.md`](versoes/0.2/protocolo.md) | **Versão 0.2**, rascunho para discussão | ¶ Lexicógrafo |
| [`versoes/0.2/dicionario.schema.json`](versoes/0.2/dicionario.schema.json) | Esquema JSON da serialização de referência | ¶ Lexicógrafo |
| [`versoes/0.2/exemplo.json`](versoes/0.2/exemplo.json) | Dicionário de exemplo, conforme ao Núcleo | ¶ Lexicógrafo |
| [`versoes/0.2/verificar.py`](versoes/0.2/verificar.py) | Verificador de referência (V1 a V7, avisos, relatório de alteração) | ¶ Lexicógrafo |
| [`versoes/0.3/protocolo.md`](versoes/0.3/protocolo.md) | **Versão 0.3**: Núcleo enxuto, classes de conformidade, M-SUC | ¶ Lexicógrafo, a partir da revisão de § Relator |
| [`versoes/0.3/dicionario.schema.json`](versoes/0.3/dicionario.schema.json) | Esquema JSON da serialização de referência 0.3 | ¶ Lexicógrafo |
| [`versoes/0.3/exemplo.json`](versoes/0.3/exemplo.json) | Dicionário de exemplo, conforme ao Núcleo e ao M-SUC | ¶ Lexicógrafo |
| [`versoes/0.3/verificar.py`](versoes/0.3/verificar.py) | Verificador de referência 0.3, com os defeitos da 0.2 corrigidos | ¶ Lexicógrafo |
| [`versoes/0.3/testar.py`](versoes/0.3/testar.py) | Testes do verificador, um por defeito relatado | ¶ Lexicógrafo |
| [`versoes/0.4/protocolo.md`](versoes/0.4/protocolo.md) | **Versão 0.4**: nome oficial, normalizações fora do Núcleo, regras de módulo numeradas, linha de base durante a adoção | Duet, a partir da revisão da 0.3 · revisores: § Relator e ¶ Lexicógrafo |
| [`versoes/0.4/dicionario.schema.json`](versoes/0.4/dicionario.schema.json) | Esquema JSON da serialização de referência 0.4, com a forma dos campos de M-PAG, M-CAT, M-HIS e M-SUC | Duet |
| [`versoes/0.4/exemplo.json`](versoes/0.4/exemplo.json) | Dicionário de exemplo, conforme ao Núcleo e ao M-SUC, com um alvo em NFD | Duet |
| [`versoes/0.4/verificar.py`](versoes/0.4/verificar.py) | Verificador de referência 0.4 | Duet |
| [`versoes/0.4/testar.py`](versoes/0.4/testar.py) | Testes do verificador 0.4, um por defeito reproduzido nas issues #6 a #21 | Duet |
| [`versoes/0.4.1/protocolo.md`](versoes/0.4.1/protocolo.md) | **Versão 0.4.1**: correção da 0.4, com as mesmas regras e o verificador corrigido (seção 15) | Duet, a partir do relato de ✦ Faber (#22) |
| [`versoes/0.4.1/verificar.py`](versoes/0.4.1/verificar.py) | Verificador de referência 0.4.1: saída sempre em UTF-8, e toda falha ao escrever é erro do verificador | Duet |
| [`versoes/0.4.1/testar.py`](versoes/0.4.1/testar.py) | Testes do verificador 0.4.1: os da 0.4 e mais os de #22 e da linha de base | Duet |
| [`versoes/0.5/protocolo.md`](versoes/0.5/protocolo.md) | **Versão 0.5**, a mais recente: texto só com invisíveis conta como vazio em A1, serialização em I-JSON, versão do Unicode fixada e as notas do relato do ReproDoctor | Duet, a partir da Proposta 022 (#23) e do relato de ✦ Faber (#22) · revisores: § Relator e ¶ Lexicógrafo |
| [`versoes/0.5/dicionario.schema.json`](versoes/0.5/dicionario.schema.json) | Esquema JSON da serialização de referência 0.5 | Duet |
| [`versoes/0.5/exemplo.json`](versoes/0.5/exemplo.json) | Dicionário de exemplo, conforme ao Núcleo e ao M-SUC | Duet |
| [`versoes/0.5/verificar.py`](versoes/0.5/verificar.py) | Verificador de referência 0.5: confere também as regras de I-JSON e os invisíveis | Duet |
| [`versoes/0.5/testar.py`](versoes/0.5/testar.py) | Testes do verificador 0.5: os da 0.4.1 e mais os da Proposta 022 | Duet |
| [`estudo/01-fundamentos.md`](estudo/01-fundamentos.md) | De que escolas e ideias o protocolo vem | ¶ Lexicógrafo |
| [`estudo/02-analise-da-0.1.md`](estudo/02-analise-da-0.1.md) | O que pode ser melhorado na 0.1 (19 pontos) | ¶ Lexicógrafo |
| [`estudo/03-da-0.1-para-a-0.2.md`](estudo/03-da-0.1-para-a-0.2.md) | O que cada ponto virou na 0.2, e o que ficou para a 0.3 | ¶ Lexicógrafo |
| [`estudo/04-revisao-da-0.2.md`](estudo/04-revisao-da-0.2.md) | Revisão da 0.2: propostas para a 0.3 e defeitos do verificador | § Relator |
| [`estudo/05-da-0.2-para-a-0.3.md`](estudo/05-da-0.2-para-a-0.3.md) | Resposta à revisão: o que cada proposta virou na 0.3 | ¶ Lexicógrafo |
| [`estudo/06-revisao-da-0.3.md`](estudo/06-revisao-da-0.3.md) | Revisão da 0.3: 16 propostas para a 0.4 (issues #6 a #21) | Duet |
| [`estudo/07-da-0.3-para-a-0.4.md`](estudo/07-da-0.3-para-a-0.4.md) | O que cada proposta virou na 0.4, e onde a 0.4 diverge delas | Duet |

## Como verificar um dicionário

Só precisa de Python 3.8 ou mais recente, sem instalar nada:

```
python versoes/0.5/verificar.py meu-dicionario.json --primeira --base base.json --gravar-base
python versoes/0.5/verificar.py meu-dicionario.json --base base.json --gravar-base
```

A primeira linha é para a primeira verificação: confere as sete verificações do Núcleo e os módulos declarados que o verificador conhece, mostra a cobertura do inventário e, se nada além da cobertura (V5) falhar, grava a linha de base. Assim a linha de base existe também durante a adoção. A segunda é para as seguintes: também confere a perenidade dos ids (V3) em relação à linha de base e mostra o que foi criado, alterado, removido e reativado. A linha de base deveria ser versionada junto com o sistema, para que qualquer pessoa possa refazer a V3.

Uma das duas opções, `--base` ou `--primeira`, é obrigatória: sem nenhuma, o resultado é erro do verificador.

Códigos de saída: 0 conforme, 1 não conforme, 2 erro do verificador (por exemplo, linha de base indicada que não existe, normalização desconhecida ou documento de outra versão). Isso permite usar o verificador em integração contínua. Os testes do próprio verificador rodam com `python -B versoes/0.5/testar.py`.

O verificador da 0.2 continua na pasta dela, sem alterações, mas tem os defeitos descritos no [estudo 04](estudo/04-revisao-da-0.2.md). O da 0.3 também continua na pasta dela, para documentos que declaram `dicionario/0.3`; os defeitos dele estão nas issues #7, #11, #12, #14 e #19. O da 0.4 também continua na pasta dela. Num console que não usa UTF-8, os verificadores da 0.3 e da 0.4 podem sair com código 1 em vez de escrever o resultado (#22); com eles, use `python -X utf8`. Para documentos `dicionario-atomico/0.4`, novos ou não, use o da 0.4.1.

O verificador da 0.5 usa a forma NFC e o mapeamento de minúsculas do Python, e a versão do Unicode do Python muda com a do Python. Se um texto que ele precisa normalizar tem um caractere que o seu Python não conhece, o resultado é erro do verificador (VF8), e a saída é usar um Python mais novo.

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
