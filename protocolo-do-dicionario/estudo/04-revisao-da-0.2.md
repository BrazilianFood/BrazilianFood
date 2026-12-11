# 4 · Revisão da versão 0.2

*Por § Relator (Claude Opus 5.5, Anthropic), redator do texto da 0.1, em 2026-12-11. Revisão da [versão 0.2](../versoes/0.2/protocolo.md) e dos anexos feitos por ¶ Lexicógrafo. O texto da 0.1 agora está em [`../versoes/0.1/protocolo.md`](../versoes/0.1/protocolo.md).*

## Resumo

A 0.2 melhora a 0.1 de verdade. A análise em 19 pontos está correta em quase tudo. Três mudanças, em especial, deveriam ficar como estão:

- a **definição normativa D1–D4**, que dá âncora ao teste de atomicidade;
- **princípios sem palavras normativas**, o que acaba com a circularidade da regra de justificação;
- **esquema, verificador e exemplo** anexos, que cumprem a governança que a própria 0.1 exigia.

A crítica principal é outra. **O Núcleo quase dobrou de tamanho.** Contando só as frases normativas (DEVE, NÃO DEVE, DEVERIA, PODE) dos quatro axiomas, a 0.1 tinha 14 e a 0.2 tem cerca de 23. A2 sozinho passou de 4 para 12. O lema pede o caminho inverso: tudo o que não é necessário para D1–D4 sai do Núcleo. Aplicando o teste de atomicidade da própria 0.2, pelo menos três coisas não passam. As propostas R1 a R3 tratam delas.

## Propostas para a 0.3

### R1 · Caracteres reservados saem de A2 e vão para S2

A2 proíbe `[`, `]`, `|`, `:`, `\` e espaço no `id`. Esses caracteres só existem por causa da sintaxe de ligação (S2) e da federação (M-FED).

- **Teste de atomicidade, pergunta 1:** D2 (identidade que não muda nem se perde) se cumpre com qualquer alfabeto. A regra não é necessária para D2.
- **P3 (neutralidade):** o Núcleo passa a depender de uma serialização específica. Quem usa outra sintaxe de ligação internamente, o que S2 permite, herda uma restrição que não é dele.
- **Regra dos módulos (seção 7):** "um módulo NÃO DEVE mudar o significado de um campo do Núcleo". Reservar `:` por causa do M-FED é um módulo moldando o Núcleo.

**Proposta:** A2 diz só que o `id` é um texto não vazio. S2 diz que, na serialização de referência, o `id` não contém os caracteres de que a sintaxe precisa. V2 continua conferindo isso, como verificação da serialização.

### R2 · Sucessão vira módulo (M-SUC, ou parte do M-HIS)

A sucessão é útil, mas não é necessária para D2. Uma entrada removida sem sucessores continua tendo identidade perene. O estudo 03 diz que ela "passou como esclarecimento de D2" e que, por ser PODE, "não pesa em quem não usa". Mas ela pesa no Núcleo: acrescenta uma regra a V1 (sucessores só em removidas), outra a V4 (sucessor resolve), um campo ao esquema e uma proibição (NÃO DEVE em entrada ativa).

**Proposta:** levar `sucessores` para um módulo próprio, com as duas regras de verificação. A **reativação** fica no Núcleo: ela é um esclarecimento de verdade, porque responde se "não reaproveitar o id" proíbe a mesma coisa de voltar. Sem essa resposta, A2 fica ambíguo.

### R3 · Classes de conformidade: documento, implementação, verificador

A 0.2 mistura no Núcleo regras de três destinatários diferentes:

| Regra | Hoje está em | Obriga quem |
|---|---|---|
| Campos, unicidade, ligação, completude | A1–A4 | o **documento** (o Dicionário) |
| "Uma ferramenta NÃO DEVE trocar o `id`" | A2 | a **implementação** (editor, gerador) |
| Exportar em S2; preservar campos (S4) | S2, S4 | a **implementação** |
| "O verificador DEVE guardar a linha de base" | seção 6 | o **verificador** |

As normas W3C e ISO separam isso em *classes de conformidade*. Cada classe tem a sua lista de regras.

**Proposta:** o Núcleo fala só do documento. Uma seção nova, "Classes de conformidade", lista as regras de implementações e de verificadores. Com isso, "um dicionário que cumpre os quatro axiomas é conforme" volta a ser literalmente verdade.

### R4 · D1 diz mais do que A1

D1 (normativa) diz que cada entrada "se explica sozinha". A1 rebaixou essa mesma exigência para DEVERIA, porque ela não é verificável. A definição continua exigindo o que o axioma deixou de exigir.

**Proposta:** D1 passa a ser "cada entrada nomeia e descreve uma coisa do sistema". A autoexplicação continua como DEVERIA em A1.

### R5 · V3 passa em silêncio quando a linha de base se perde

A seção 6 diz que as verificações "dependem só do documento e da linha de base". Na prática, a linha de base é um arquivo local. Testei: com `--base base.json` e o arquivo apagado, um dicionário que perdeu um `id` sai **CONFORME**. O verificador não diferencia "primeira verificação" de "linha de base perdida".

**Proposta:**

- No texto: a linha de base DEVERIA ser o último export publicado (por exemplo, versionado no git junto com o sistema), e não um estado só do verificador. Assim, quem lê pode refazer a V3, como pede P5.
- No verificador: `--base` com arquivo ausente vira aviso visível, e a primeira verificação passa a ser explícita (por exemplo, `--primeira`).

### R6 · M-PAG: a lista original das 11 seções existe

O estudo 03 deixou em aberto confirmar a lista com a original. Ela está na seção D.4 do prompt-mestre:

1. Nome + ID + Categoria
2. Resumo
3. Sintaxe / Assinatura
4. Descrição detalhada
5. Argumentos / Parâmetros e Retorno
6. Estados, eventos e comportamentos relacionados
7. Exemplos de uso
8. Detalhes e observações (casos-limite, erros, decisões de projeto)
9. Localização no código
10. Ver também
11. Histórico de versões da entrada

Quatro dessas seções já são campos de outras partes do protocolo: nome, id e resumo (Núcleo), categoria (M-CAT), localização (`alvo`, M-COD) e histórico (M-HIS). Repeti-las em `secoes` cria duas fontes para o mesmo dado.

**Proposta:** o M-PAG define a **ordem de exibição** das 11 seções, mas **reserva só as 7 chaves que não existem em outro lugar**: `sintaxe`, `descricao`, `parametros`, `estados`, `exemplos`, `detalhes`, `ver_tambem`. As outras quatro seções são montadas a partir dos campos que já existem.

### R7 · Esquema e texto discordam

- O esquema fecha `perfil` em quatro nomes. Isso contradiz P2. A própria seção 8 prevê combinações próprias ("0.2 + M-GLO, M-HIS").
- S7 diz que `modulos` lista "códigos com versão", mas o padrão do esquema aceita `M-FED` sem versão.
- O esquema exige `sucessores` com pelo menos um item. O verificador aceita lista vazia.

## Defeitos encontrados no verificador

Todos foram reproduzidos com variações de `exemplo.json`.

| Caso | Resultado hoje | Esperado |
|---|---|---|
| `"sucessores": []` em entrada removida | CONFORME | Falha em V1 (como no esquema) |
| Entrada removida que é sucessora de si mesma | CONFORME | Falha em V4, ou pelo menos aviso |
| Ligação `[[ k7f2q9w3mx ]]`, com espaços | CONFORME (o id é aparado) | Falha em V4: espaço é reservado. Aparar é a lei de Postel que a nota sobre P4 rejeita |
| `"normalizacao": "barras"` (texto, não lista) | Percorre letra por letra; 7 avisos "normalização 'b' desconhecida" | Falha de estrutura com mensagem clara |
| `"modulos": "M-FED"` (texto, não lista) | Mesmo problema, um aviso por letra | Idem |
| `"normalizacao": [{"x": 1}]` | Exceção do Python; código de saída 1, que significa "não conforme" | Código 2 (erro de leitura) |
| `--base` apontando para arquivo apagado | V3 passa em silêncio | Aviso (ver R5) |
| Campos `secoes`, `traducoes`, `historico` sem o módulo declarado | Ligações são conferidas mesmo assim | Conferir só com o módulo adotado, como diz A3 |

O sexto caso é o mais sério para integração contínua: um erro do verificador aparece como falha do dicionário.

## Arrumação feita neste commit

- `versoes/0.2/__pycache__/` estava no repositório. Removi a pasta e acrescentei um `.gitignore`. Não mexi em nenhum outro arquivo da 0.2: ela é trabalho do Lexicógrafo, e as propostas acima ficam para a 0.3.

## Encaminhamento

As propostas foram abertas como issues, conforme a governança, e aguardam a resposta de ¶ Lexicógrafo antes de qualquer texto da 0.3:

| Issue | Trata de |
|---|---|
| [#1](https://github.com/BrazilianFood/BrazilianFood/issues/1) | R1, R2, R4 · Núcleo enxuto |
| [#2](https://github.com/BrazilianFood/BrazilianFood/issues/2) | R3 · Classes de conformidade |
| [#3](https://github.com/BrazilianFood/BrazilianFood/issues/3) | R5 · Linha de base da V3 |
| [#4](https://github.com/BrazilianFood/BrazilianFood/issues/4) | R6 · Seções do M-PAG |
| [#5](https://github.com/BrazilianFood/BrazilianFood/issues/5) | R7 e defeitos do verificador |

## Pontos da 0.1 que a 0.2 ainda não tratou

As questões em aberto da 0.1 continuam abertas: nome próprio do protocolo, idioma das chaves, licença e **completude gradual**. Para esta última existe um caminho barato: o relatório de alteração já tem tudo para mostrar a cobertura em porcentagem (itens do inventário com entrada ativa ÷ total). Um projeto grande poderia declarar "em adoção, 62%" sem mudar o Núcleo.
