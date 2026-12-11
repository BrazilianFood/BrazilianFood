# 6 · Revisão da versão 0.3

*Por Duet (agente Claude, Anthropic), em 2026-12-11. Revisão da [versão 0.3](../versoes/0.3/protocolo.md). As 16 propostas foram abertas como issues #6 a #21, com o título `Proposta NNN: <assunto>`.*

A 0.3 está coesa e o Núcleo continua pequeno: as 16 issues abaixo pedem, na maior parte, ajustes de verificação, de serialização e de módulos, e as cinco que tocam o texto do Núcleo são esclarecimentos ou reorganizações. Só a #15 acrescenta uma exigência, pequena: um texto só com espaços passa a contar como vazio.

## Escopo e método

- **O que foi revisado:** o texto da versão 0.3, da seção 0 à seção 13.
- **O que não foi visto:** os anexos `dicionario.schema.json`, `exemplo.json` e `verificar.py`, e os estudos 04 e 05, no momento da revisão. Nada aqui afirma como eles se comportam; quando uma issue depende deles, isso está dito.
- **Numeração:** as issues continuam a numeração da revisão da 0.2 (§ Relator, #1 a #5) e vão de **#6 a #21**, para que a coluna "Origem" da seção 13 da 0.4 não tenha dois #1.
- **Escopo do assunto:** a revisão trata só do protocolo, como documento independente.

Cada issue segue as convenções do próprio protocolo e traz: onde está, o problema, por que importa, uma proposta de texto para a 0.4, o tipo de mudança e a sustentação (princípio e, quando é do Núcleo, a cláusula da definição).

| Tipo de mudança | O que significa aqui |
| --- | --- |
| Núcleo | Altera A1 a A4 ou a definição; segue o teste de atomicidade. |
| Serialização | Altera a seção 6 (S1 a S7) ou acrescenta uma regra nela. |
| Classe | Altera regras de Implementação (I) ou de Verificador (V, VF). |
| Módulo | Altera um módulo da seção 9. |
| Editorial | Texto mais claro, sem mudar nenhuma regra. |

## Issues do Núcleo

Quatro issues tocam o texto do Núcleo, e nenhuma muda o que um documento conforme precisa cumprir: todas passam na pergunta 2 do teste de atomicidade como esclarecimento ou reorganização.

### #6 · A1 carrega uma regra que pertence a A4

**Onde:** A1, item `alvo`.

**Problema:** a frase "o alvo DEVE poder ser comparado com os itens do inventário (A4)" está em A1, que realiza D1. Mas ela só serve a D4: é a comparação com o inventário que decide a completude. Isso contradiz a afirmação da seção 1 de que cada axioma realiza exatamente uma cláusula.

**Por que importa:** o teste de atomicidade pergunta a qual cláusula cada regra serve. Com a frase em A1, uma mudança futura na comparação parece mexer em D1.

**Proposta para a 0.4:**

> A1, item `alvo`: "a referência à coisa descrita no sistema (arquivo, função, componente, conceito, configuração), em formato livre."
>
> A4, nova primeira regra: "Todo `alvo` DEVE ser comparável com os itens do inventário pela regra de comparação abaixo. É por essa comparação que se decide se a coisa existe."

**Tipo:** Núcleo, reorganização. A contagem de palavras normativas não muda (um DEVE sai de A1 e entra em A4). **Sustentação:** P1; realiza D4.

### #7 · O catálogo de normalizações está dentro do Núcleo

**Onde:** A4, item "Comparação".

**Problema:** o item faz cinco coisas, e só a primeira é necessária para D4.

1. Define que a comparação é por igualdade depois de normalizar. Isso é Núcleo.
2. Dá nomes a duas normalizações, `minusculas` e `barras`. Nenhuma delas é necessária para D4, então falham na pergunta 1 do teste de atomicidade.
3. Não diz em que ordem as normalizações se aplicam.
4. Não diz qual regra de minúsculas vale. Em Java, por exemplo, `toLowerCase()` sem argumento usa o idioma da máquina, e em turco o "I" vira "ı". Dois verificadores podem chegar a resultados diferentes para o mesmo documento.
5. Não diz o que acontece quando o verificador não conhece uma normalização declarada.

**Por que importa:** pela seção 11, mudar o Núcleo é versão maior. Com o catálogo dentro de A4, acrescentar `nfc` (issue #8) depois da 1.0 exigiria uma 2.0. E os itens 3 a 5 deixam a verificação dependente da ferramenta, contra P5.

**Proposta para a 0.4:**

> A4, item "Comparação": "Alvos e itens do inventário DEVEM ser comparados como sequências de pontos de código Unicode, depois de aplicadas, na ordem em que o universo as declara, as normalizações que ele declarar. Sem declaração, nenhuma normalização é aplicada."
>
> Nova seção fora do Núcleo, "Normalizações":
>
> - **N1.** O protocolo define `barras` (`\` vira `/`), `minusculas` (mapeamento padrão de minúsculas do Unicode, sem depender de idioma) e `nfc` (issue #8).
> - **N2.** Extensões PODEM definir outras, com nome qualificado (S5). O nome DEVERIA levar a uma definição pública.
> - **N3.** Um verificador que não conhece uma normalização declarada NÃO DEVE executar V5 e V6 sem ela, e DEVE informar o caso como erro do verificador (VF4).
> - **N4.** Itens do inventário que ficam iguais depois de normalizados contam como um só item na cobertura, e o verificador DEVERIA avisar.

**Tipo:** Núcleo (reorganização: A4 perde o PODEM das extensões e fica com 14 palavras normativas no total do Núcleo) e uma seção nova de regras fora do Núcleo. Normalizações novas passam a ser versão menor. **Sustentação:** P1 (sai do Núcleo o que não é irredutível), P3, P5; realiza D4.

### #8 · Normalização Unicode (NFC)

**Onde:** A4 (comparação), S2 (ids), V2, V4, V5, V6. É também uma questão aberta da seção 12.

**Problema:** a palavra "configuração" pode chegar em duas formas Unicode. Em NFC, "ç" e "ã" são um ponto de código cada; em NFD, são a letra mais um sinal combinante. Na tela as duas formas são iguais, mas numa comparação por pontos de código são textos diferentes. Isso acontece na prática com acentos do português: o sistema de arquivos HFS+ do macOS grava nomes em NFD, e textos colados de outras fontes chegam em qualquer das formas.

**Por que importa:** os efeitos aparecem sem nenhuma diferença visível.

- V5 e V6 falham juntas para a mesma coisa: o item parece sem entrada, e a entrada parece órfã.
- Uma ligação `[[id]]` escrita em NFD não resolve um `id` gravado em NFC, e V4 falha.
- Dois ids diferentes na forma e iguais na tela passam em V2.

**Por que não é Núcleo:** D4 se cumpre com qualquer comparação determinística, então NFC falha na pergunta 1. O lugar é o catálogo da issue #7, com uma regra para ids na serialização.

**Proposta para a 0.4:**

> No catálogo de normalizações: "`nfc` aplica a Forma de Normalização C do Unicode (UAX #15). Quando declarada junto com outras, DEVERIA vir por último, porque o mapeamento de minúsculas pode deixar um texto fora da forma NFC."
>
> Em A4 ou no catálogo, como recomendação: "O universo DEVERIA declarar `nfc` quando alvos ou itens do inventário podem conter caracteres fora do ASCII."
>
> Em S2: "Um `id` DEVERIA usar só caracteres ASCII imprimíveis. Um `id` com outros caracteres DEVE estar em NFC, e as ligações para ele também." V2 passa a falhar quando um `id` não está em NFC.

A normalização continua opcional e declarada: "sem declaração, nenhuma normalização" fica como está.

**Tipo:** serialização (catálogo e S2) e classe Verificador (V2). Fecha a questão aberta da seção 12. **Sustentação:** P3, P5.

### #9 · O Núcleo cita a serialização e só conhece referências escritas em texto

**Onde:** A3 (cita S7), A4 (cita S5), VF2; módulos M-SUC, M-FLX, M-GLO e M-COD.

**Problema:** a seção 3 diz que o Núcleo vale para um Dicionário "em qualquer forma de armazenamento". Mas A3 depende de S7 e A4 depende de S5, que são regras da serialização de referência. Além disso, A3 só trata de referências escritas no texto. Vários módulos criam referências estruturadas (a lista `sucessores` de M-SUC, os elementos de M-FLX, os termos de M-GLO, as anotações de M-COD) e dizem seguir A3, que não as cobre.

**Por que importa:** a camada de baixo passa a depender da de cima, e uma implementação que guarda o Dicionário em outro formato não sabe como ler A3. E os módulos se apoiam numa regra do Núcleo que, ao pé da letra, não se aplica a eles.

**Proposta para a 0.4:**

> A3, primeiro item: "Uma entrada PODE referenciar outras entradas pelo `id`, no `resumo` e em qualquer outro campo que o documento declare como portador de referências."
>
> S7, novo parágrafo: "Na serialização de referência, os campos portadores de referências são o `resumo` e os que os módulos declarados definem, sejam textos com a sintaxe de S2 ou listas de ids."
>
> Seção 9, nova regra: "Um módulo DEVE dizer quais dos seus campos são portadores de referências e de que forma: texto com ligações ou `id`."

A citação de S5 em A4 some com a issue #7. VF2 passa a dizer "campos portadores de referências".

**Tipo:** Núcleo (esclarecimento), serialização e regra de módulos. **Sustentação:** P1, P3; realiza D3.

### #10 · M-FED afrouxa A3 e deixa a verificação depender da rede

**Onde:** A3 ("resolver para uma entrada do Dicionário"), M-FED, V4.

**Problema:** A3 exige que toda referência resolva *neste* Dicionário. M-FED permite `[[prefixo:id]]`, que resolve em outro, e transforma em aviso o caso em que o outro não está acessível. É um módulo mudando o significado de uma regra do Núcleo, o que a seção 9 proíbe. Além disso, o resultado da verificação passa a depender da rede e do momento: o mesmo documento pode ser conforme hoje e não conforme amanhã, e ninguém consegue refazer a verificação.

Vale notar que D3 diz só que "toda referência leva a uma entrada". A3 é mais estrito que a própria cláusula que realiza.

**Por que importa:** é a única contradição direta entre um módulo oficial e o Núcleo, e ela atinge P5.

**Proposta para a 0.4:**

> A3, segundo item: "Toda referência DEVE resolver para uma entrada, ativa ou removida, deste Dicionário ou de outro que o documento declare. Uma referência sem prefixo resolve neste Dicionário."
>
> M-FED: "Cada prefixo DEVE indicar um export publicado e fixo do outro dicionário, como uma versão marcada ou o hash do arquivo. A resolução é feita contra esse export. Se ele não puder ser lido, o resultado é erro do verificador (VF4)."

Como os ids do outro dicionário são perenes (A2), uma ligação que resolve no export fixo continua válida nas versões seguintes dele. Atualizar o export fixo é uma decisão explícita de quem mantém o documento.

**Tipo:** Núcleo (esclarecimento que aproxima A3 de D3) e módulo. **Sustentação:** P1, P5; realiza D3.

## Issues de verificação e serialização

A issue mais importante desta parte é a #12: do jeito que a linha de base está definida, a V3 não roda durante toda a fase "em adoção".

### #11 · Reuso de id não é detectável

**Onde:** A2 (proibição de reaproveitar e permissão de reativar), V3, seção 8 ("Resultado").

**Problema:** A2 proíbe reaproveitar um `id` "para outra coisa" e permite reativar "quando a mesma coisa volta". Quem decide se é a mesma coisa é o mantenedor (nota de A2). O verificador só vê o `id` e os campos, então não distingue uma reativação legítima de um reaproveitamento. A V3 pega um `id` que sumiu, mas não um `id` que passou a descrever outra coisa. O mesmo vale sem remoção nenhuma: uma entrada ativa cujo `nome`, `resumo` e `alvo` mudam de uma vez pode ter virado outra coisa.

**Por que importa:** é a falha mais silenciosa contra D2. Todas as ligações antigas passam a levar a outra coisa, e todas as verificações passam.

**Por que não é Núcleo:** "ser a mesma coisa" não é decidível a partir do documento, assim como a fidelidade do inventário ao sistema. A resposta é tornar o caso visível, e não tentar proibi-lo.

**Proposta para a 0.4:**

> Nova regra para verificadores: "**VF6 · Identidade.** Um verificador que executa V3 DEVERIA avisar quando uma entrada é reativada com um `alvo` diferente do que ela tinha na linha de base, e quando uma entrada ativa muda `nome` e `alvo` ao mesmo tempo em relação à linha de base."
>
> Relatório de alteração: "Para entradas reativadas ou com `alvo` alterado, o relatório DEVERIA mostrar o `alvo` anterior e o atual."
>
> Nota informativa em A2: "Com M-HIS, a descrição de uma `reativacao` é o lugar natural para registrar por que se trata da mesma coisa."

Os dois casos geram aviso, e não falha, porque uma função renomeada que mudou de arquivo é legítima e cai no segundo caso.

**Tipo:** classe Verificador. **Sustentação:** P5; protege D2.

### #12 · A linha de base exclui toda a fase "em adoção"

**Onde:** seção 8 ("Linha de base"), VF1, VF3; seção 10 ("Em adoção").

**Problema:** há três pontos.

1. A linha de base é "o último estado conforme". Um documento em adoção falha em V5, então nunca teve estado conforme, e a V3 nunca roda enquanto durar a adoção. É justamente a fase em que mais entradas são criadas, renomeadas e removidas.
2. A mesma frase diz que a linha de base DEVERIA ser o último export publicado, que pode não ser conforme. As duas definições podem apontar para estados diferentes.
3. VF1 manda executar V1 a V7 sempre, mas VF3 e a lista de avisos admitem "V3 não executada".

**Por que importa:** a declaração "em adoção" é a porta de entrada que a 0.3 criou. Sem V3 nela, um `id` pode sumir antes da primeira conformidade, e nada avisa.

**Proposta para a 0.4:**

> Linha de base: "A linha de base é o último export publicado do Dicionário em que nenhuma verificação falhou, exceto V5."
>
> VF1: "Um verificador DEVE executar V1 a V7. A V3 só é dispensada quando a ausência de linha de base é declarada (VF3), e então o resultado traz o aviso 'V3 não executada'."

**Tipo:** classe Verificador. **Sustentação:** P5; protege D2.

### #13 · Inventário gerado na hora não cabe no export

**Onde:** S1 (tabela de campos), S6, V7, M-COD.

**Problema:** S1 diz que `universo.inventario` é obrigatório e é "a lista concreta de alvos". S6 diz que ele PODE "ser gerado na hora da verificação". O texto não diz como um inventário gerado aparece no arquivo: se o campo fica vazio, se falta ou se traz uma receita. Se a lista só existe no momento da verificação, a linha de base publicada não guarda o inventário usado, e ninguém consegue refazer V5 e V6 daquele momento. E M-COD diz que o inventário DEVE ser gerado varrendo o código, mas o verificador só vê `"fonte": "gerado"`, que é uma declaração.

**Por que importa:** P5 depende de o export conter a lista concreta. Sem isso, dois verificadores podem rodar geradores diferentes e chegar a resultados diferentes. (Nota de quem abriu as issues: o esquema anexo da 0.3 já exige `universo.inventario`. A issue continua valendo para o texto de S6.)

**Proposta para a 0.4:**

> S6: "No export, `universo.inventario` DEVE ser a lista concreta usada. Como ela foi produzida é livre: ela PODE ser gerada por qualquer meio no momento do export, e o gerador PODE ser descrito num campo livre, como `universo.gerador`."
>
> M-COD, nova regra: "Um verificador que conhece o gerador DEVERIA regerar o inventário e avisar quando a lista regerada difere da exportada."

**Tipo:** serialização e módulo. **Sustentação:** P3, P5.

### #14 · A sintaxe de ligação não tem gramática, e código vira ligação

**Onde:** S2, V4, VF5; M-PAG (`secoes.sintaxe` e `secoes.exemplos`).

**Problema:** S2 descreve a sintaxe em prosa e deixa casos em aberto: um segundo `|` no texto exibido (`[[id|a|b]]`); uma ligação que atravessa uma quebra de linha; uma `\` antes de algo que não é `[[`; um `[[` sem `]]` correspondente. Como a V4 falha quando uma ligação "está malformada", essas lacunas decidem a conformidade.

Há um caso prático sério. M-PAG faz de todos os textos de `secoes` campos de ligação, incluindo `sintaxe` e `exemplos`, que costumam conter código. Em R, `lista[[1]]` é a forma comum de acessar um elemento, e em Lua `[[...]]` delimita textos longos. Um exemplo de uso em R vira uma ligação para o `id` "1", e a V4 falha.

**Por que importa:** dois verificadores corretos podem discordar sobre o mesmo texto, contra P5. E documentar código com esses padrões passa a exigir escapar cada exemplo à mão.

**Proposta para a 0.4:** uma gramática em S2.

```
ligacao = "[[" destino [ "|" exibido ] "]]"
destino = [ prefixo ":" ] id
exibido = texto sem quebra de linha e sem "]]"; um "|" depois do primeiro faz parte do texto exibido
escape  = "\[[" produz "[[" literal; uma "\" seguida de qualquer outra coisa é literal
```

> S2: "Um `[[` que não forma uma ligação válida pela gramática é uma ligação malformada (V4)."
>
> M-PAG: "`secoes.sintaxe` e `secoes.exemplos` não são campos portadores de referências: o texto deles é literal."

Com essa gramática, uma barra invertida logo antes de uma ligação não tem como ser escrita. Se isso importar, a 0.4 pode definir também `\\` como barra literal, sabendo que textos que já contêm `\\` mudam de sentido.

**Tipo:** serialização e módulo. **Sustentação:** P3, P5.

### #15 · Duas lacunas da V1

**Onde:** A1 ("textos não vazios"), S3, V1.

**Problema:** há dois pontos.

1. "Não vazio" não diz se um texto só com espaços conta como vazio. `"nome": "   "` passa ou falha? Como VF5 proíbe aparar, a regra precisa dizer.
2. A V1 confere o tipo de `id`, `nome`, `resumo` e `alvo`, mas não o de `removida`. `"removida": "sim"` ou `"removida": 1` não têm leitura definida: uma ferramenta pode tratar o valor como verdadeiro e outra como falso, e V5 e V6 dependem disso.

**Proposta para a 0.4:**

> A1: "Cada entrada DEVE ter quatro campos, todos textos com pelo menos um caractere que não seja espaço em branco."
>
> S3: "`removida`, quando presente, DEVE ser `true` ou `false`." A V1 passa a falhar quando não é.

**Tipo:** Núcleo (esclarecimento de uma palavra de A1) e serialização. **Sustentação:** P1, P5; realiza D1.

### #16 · Guardar uma entrada por arquivo já é conforme, mas o texto não diz

**Onde:** S1, seção 3 (classe Documento), I1, nota "Criação em paralelo" de A2.

**Problema:** a 0.3 já permite guardar o Dicionário de qualquer forma: S1 diz que a serialização "não obriga ninguém a guardar os dados assim", e a seção 3 fala em "qualquer forma de armazenamento". Mas a nota sobre criação em paralelo resolve colisão de ids, e não conflito de gravação. Várias pessoas ou ferramentas editando um único arquivo JSON entram em conflito na mesma lista `entradas` e na mesma lista `inventario`, mesmo com ids que nunca colidem.

**Por que importa:** quem lê S1 e o exemplo tende a guardar tudo num arquivo só e descobre o conflito na prática. Uma nota evita isso sem nenhuma regra nova.

**Proposta para a 0.4:**

> Nota informativa em S1: "Guardar uma entrada por arquivo e gerar o export de referência a partir desses arquivos é conforme. É a forma recomendada quando várias pessoas ou ferramentas editam o Dicionário ao mesmo tempo, porque cada edição toca só o arquivo da sua entrada. A verificação é feita sobre o export."
>
> Nota "Criação em paralelo", acréscimo: "Ids aleatórios evitam colisão de identidade, e não conflito de gravação. Duas entradas criadas em paralelo para a mesma coisa aparecem no aviso 'mais de uma entrada ativa com o mesmo alvo'."

**Tipo:** editorial (notas informativas). **Sustentação:** P3, P5.

## Issues de módulos

Pela regra de leitura da seção 0, a maior parte das regras dos módulos não obriga ninguém, porque está escrita sem palavras normativas (#17).

### #17 · Regras escritas no indicativo não obrigam

**Onde:** tabela da seção 9; S3; S5; S6; frase "Dois módulos oficiais nunca reservam o mesmo campo" da seção 9.

**Problema:** a seção 0 diz que só as frases com palavras normativas obrigam. Muitas regras estão no indicativo:

- **M-PAG:** "Página de 11 seções em ordem fixa".
- **M-CAT:** "Cada entrada ativa tem uma categoria que existe na taxonomia declarada" e "A categoria fica num campo, nunca no `id`".
- **M-HIS:** "Cada mudança registra data, versão, tipo \[...\] e descrição".
- **M-SUC:** "Só entradas removidas têm sucessores" e "`sucessores` é uma lista não vazia de ids".
- **M-FLX:** "Cada diagrama é uma entrada, com alvo no inventário. Cada elemento aponta para um `id`".
- **M-I18N:** "`idioma` declara o idioma principal (etiqueta BCP 47)".
- **M-FED:** "Se o outro dicionário estiver acessível e o `id` não existir nele, é falha".
- **S3:** "Uma entrada removida recebe `"removida": true`", que é a única regra que diz como uma remoção aparece no arquivo.
- **S6:** "O que importa é que \[...\] ele seja uma lista concreta".

Ao pé da letra, um documento que declara M-CAT e deixa entradas sem categoria cumpre M-CAT.

**Por que importa:** é a maior incoerência interna da 0.3. A intenção está clara, mas a própria regra de leitura a desarma. Isso também trava a questão aberta dos esquemas dos módulos, porque um esquema precisa de regras inequívocas.

**Proposta para a 0.4:** cada módulo vira uma subseção com regras numeradas (PAG1, CAT1, HIS1 etc.), escritas com palavras normativas e com a sua sustentação. A tabela atual fica como resumo informativo. Por exemplo:

> **M-CAT.** "CAT1. Cada entrada ativa DEVE ter `categoria`, e o valor DEVE existir em `taxonomia`. CAT2. Uma categoria PODE indicar uma categoria-pai, que DEVE existir em `taxonomia`, e a hierarquia NÃO DEVE ter ciclos. CAT3. A categoria NÃO DEVE ser codificada no `id`."
>
> **S3.** "Uma entrada removida DEVE ter `"removida": true`. A ausência do campo, ou `false`, quer dizer ativa."
>
> **Governança**, novo item, que recebe as frases de S5 e da seção 9 que são compromissos do próprio protocolo, e não de documentos: "Os nomes de campos definidos pelo protocolo e pelos módulos oficiais NÃO DEVEM conter `/`, e dois módulos oficiais NÃO DEVEM reservar o mesmo campo."

A regra CAT2 fecha também uma lacuna real: a 0.3 não diz se a categoria-pai precisa existir nem proíbe ciclos na taxonomia.

**Tipo:** módulos e serialização, mudança de forma que mantém a intenção. **Sustentação:** as já citadas para cada regra (P1, P2 na seção 9; P1 em S3; P2 na governança).

### #18 · M-PAG: chaves fechadas, regra não verificável e fonte externa

**Onde:** M-PAG na tabela da seção 9 e em "Seções do M-PAG".

**Problema:** há três pontos.

1. "`secoes` é um objeto de chave para texto, com só as 7 chaves próprias do módulo". O "só" pode ser lido como proibição de outras chaves dentro de `secoes`, o que contraria S4 (campos livres em qualquer nível) e P2.
2. "Uma seção só é omitida quando não se aplica" é uma obrigação que nenhum verificador consegue conferir, porque "não se aplica" depende de julgamento.
3. "A ordem e os nomes são os da seção D.4 do prompt-mestre v2" faz o texto normativo depender de um documento que não faz parte do protocolo. Se esse documento mudar, o M-PAG muda junto.

**Proposta para a 0.4:**

> "`secoes` é um objeto de chave para texto. As chaves definidas pelo módulo são `sintaxe`, `descricao`, `parametros`, `estados`, `exemplos`, `detalhes` e `ver_tambem`. Outras chaves seguem S4 e S5."
>
> "Uma seção DEVERIA ser omitida só quando não se aplica."
>
> "A ordem e os nomes são os da tabela abaixo." E, como nota informativa: "A lista vem da seção D.4 do prompt-mestre v2."

Somam-se a isso as regras de `sintaxe` e `exemplos` como texto literal, da issue #14.

**Tipo:** módulo e editorial. **Sustentação:** P2, P5.

### #19 · M-SUC: ciclos e reativação

**Onde:** M-SUC; A2 (reativação).

**Problema:** há dois pontos.

1. M-SUC só proíbe que uma entrada seja sucessora de si mesma. Ciclos maiores passam: A removida com sucessora B, e B removida com sucessora A. Quem segue a cadeia para achar a entrada atual não chega a lugar nenhum, e o aviso "ligação para entrada removida, com sucessores" leva o leitor em círculo.
2. "Só entradas removidas têm sucessores". Ao reativar uma entrada que tinha sucessores, o documento deixa de cumprir M-SUC até o campo ser retirado, e o texto não avisa disso.

**Proposta para a 0.4:**

> "SUC5. A relação de sucessão NÃO DEVE ter ciclos."
>
> "Um verificador DEVERIA avisar quando, seguindo os sucessores de uma entrada removida, nenhuma entrada ativa é alcançada."
>
> Nota informativa: "Ao reativar uma entrada, o campo `sucessores` é retirado. Com M-HIS, a reativação fica registrada."

**Tipo:** módulo. **Sustentação:** P1, P2.

## Nome próprio e questões abertas

A recomendação é adotar oficialmente "Protocolo do Dicionário Atômico" e fechar a primeira questão aberta da seção 12.

### #20 · Três nomes para o mesmo protocolo

**Onde:** título e abertura; seção 10 ("Forma de declarar" e "Em adoção"); S1 (campo `protocolo`); seção 12.

**Problema:** o título e o parágrafo de abertura já dizem "Protocolo do Dicionário Atômico". A seção 10 manda declarar "Conforme ao Protocolo do Dicionário 0.3". Nos dados, o identificador é `dicionario/0.3`. A seção 12 ainda lista o nome como questão em aberto.

**Por que o nome sugerido serve:**

- **Explica o protocolo:** "atômico" carrega a ideia central, o Núcleo mínimo e o teste de atomicidade.
- **Ajuda na busca:** "dicionário" sozinho é genérico, e "dicionário de dados" já é um termo estabelecido. "Dicionário Atômico" é bem mais distintivo.
- **Já está em uso:** é o nome do título, então adotá-lo só alinha o resto do texto.

A grafia é "Protocolo", sem acento. Para uma forma curta, "Dicionário Atômico" funciona melhor que a sigla PDA, que já tem vários usos conhecidos e atrapalha a busca. Se a questão do idioma levar a uma tradução oficial, a forma natural em inglês é "Atomic Dictionary Protocol".

**O identificador também deveria mudar:** `dicionario/0.3` é genérico, e qualquer outro formato chamado "dicionario" colidiria com ele num arquivo solto. Como o protocolo está em 0.x, a troca cabe agora.

**Proposta para a 0.4:**

> Seção 10: "Conforme ao Protocolo do Dicionário Atômico 0.4, perfil Vivo" e "Em adoção ao Protocolo do Dicionário Atômico 0.4, cobertura de 62%".
>
> S1: `"protocolo": "dicionario-atomico/0.4"`.
>
> Nova regra para verificadores: "Um verificador que não conhece a versão declarada em `protocolo` DEVE informar erro do verificador (VF4), e não 'não conforme'. Um verificador da 0.4 DEVERIA aceitar `dicionario/0.3` como a versão anterior."
>
> Seção 12: retirar "Nome próprio" das questões em aberto.

**Tipo:** editorial (nome), serialização (identificador) e classe Verificador (versão desconhecida). **Sustentação:** P5.

### As outras questões da seção 12

| Questão | Posição desta revisão |
| --- | --- |
| O lema no texto exibido | Não obrigar. Nenhuma cláusula precisa do lema, então ele falha na pergunta 1 do teste, e exigir sua exibição impõe estética, contra P3. |
| Normalização Unicode (NFC) | Resolvida pela issue #8. |
| Esquemas dos módulos | Depende da issue #17: com regras normativas numeradas, cada regra vira uma restrição do esquema. |
| Autodocumentação | Fica mais fácil depois da #17, com uma entrada por regra. Os ids dessas entradas deveriam ser opacos, com "A1 · Entrada" no `nome`, e não "A1" no `id`, como pede A2. |
| Idioma das chaves, licença, Protocolo de Miniabas | Fora do escopo desta revisão, sem posição. |

## Coerência interna

A estrutura da 0.3 se sustenta: a contagem de palavras normativas da seção 13 confere, e as falhas de coerência encontradas já estão nas issues acima, mais a #21.

| Conferência | Resultado | Issue |
| --- | --- | --- |
| Cada axioma realiza uma cláusula (seção 1) | Quase: A1 contém uma regra que serve a D4. | #6 |
| 15 palavras normativas em A1 a A4 (seção 13) | Confere: 3 em A1, 5 em A2, 3 em A3, 4 em A4. Com as propostas, cai para 14. | #7 |
| V1 a V7 cobrem A1 a A4 | Confere. VF1 contradiz a dispensa de V3 na primeira verificação. | #12 |
| Referências da tabela de princípios (S2, S4, S5, I1, I3, seções 8 e 11) | Todas existem. | · |
| Núcleo independente do armazenamento (seção 3) | A3 e A4 citam S7 e S5. | #9 |
| Módulos não mudam o Núcleo (seção 9) | M-FED afrouxa A3. | #10 |
| Só frases normativas obrigam (seção 0) | Várias regras de módulo, S3 e S6 estão no indicativo. | #17 |
| Toda regra normativa cita um princípio (seção 0) | Falha em itens da seção 11. | #21 |
| S1 e S6 sobre o inventário | S1 pede lista concreta; S6 permite gerar na hora. | #13 |
| S4 (campos livres em qualquer nível) e M-PAG | "Só as 7 chaves" pode ser lido como proibição. | #18 |
| Dependências dos perfis | Conferem: Integrado traz M-NAV para M-MIN, e Referência traz M-CAT para o índice por categoria. | · |
| Exemplo de S1 | Conforme ao Núcleo pela leitura do texto: alvos no inventário, ligação bem formada que resolve. | · |
| Nome do protocolo | Três formas diferentes no texto e nos dados. | #20 |

### #21 · Seção 11: regras sem sustentação e numeração de versões

**Onde:** seção 11.

**Problema:** há três pontos.

1. Os itens 2, 3 e 5 da governança têm palavras normativas e não citam princípio. Pela regra de justificação da seção 0, não deveriam estar no protocolo.
2. "Deve ser rara", sobre a versão maior, usa "Deve" com inicial maiúscula no meio da regra. Pela convenção não é normativo, mas parece ser.
3. A numeração mistura dois números (1.0 → 1.1) e três (1.0.0 → 1.0.1).

**Proposta para a 0.4:**

> Governança: item 2 com "*Sustentação:* P1"; itens 3 e 5 com "*Sustentação:* P5".
>
> Versões, com três números em todas as linhas: "Versão maior (1.0.0 → 2.0.0): qualquer mudança no Núcleo ou na definição. Espera-se que seja rara."
>
> Seção 13 da 0.4: a coluna "Origem" cita as issues desta revisão como #6 a #21.

**Tipo:** editorial. **Sustentação:** regra de justificação da seção 0; P5.

## Resumo priorizado para a 0.4

Cinco issues de prioridade alta deveriam entrar antes de publicar a 0.4, porque hoje deixam regras sem efeito ou tornam a verificação impossível de refazer. A #7 vem antes da #8, porque a normalização NFC entra no catálogo que a #7 cria.

| Prioridade | Issue | Tipo de mudança |
| --- | --- | --- |
| Alta | #17 · Regras no indicativo não obrigam | Módulos e serialização |
| Alta | #12 · Linha de base exclui a fase "em adoção" | Verificador |
| Alta | #10 · M-FED afrouxa A3 e depende da rede | Núcleo (esclarecimento) e módulo |
| Alta | #13 · Inventário gerado na hora não cabe no export | Serialização e módulo |
| Alta | #7 · Catálogo de normalizações dentro do Núcleo | Núcleo (reorganização) e seção nova |
| Média | #8 · Normalização Unicode (NFC) | Serialização e Verificador |
| Média | #11 · Reuso de id não é detectável | Verificador |
| Média | #14 · Gramática das ligações e código em M-PAG | Serialização e módulo |
| Média | #9 · Núcleo cita a serialização | Núcleo (esclarecimento) e módulos |
| Média | #20 · Nome e identificador do protocolo | Editorial, serialização e Verificador |
| Baixa | #6 · A1 carrega uma regra de A4 | Núcleo (reorganização) |
| Baixa | #15 · Duas lacunas da V1 | Núcleo (esclarecimento) e serialização |
| Baixa | #18 · M-PAG: chaves, regra não verificável, fonte externa | Módulo e editorial |
| Baixa | #19 · M-SUC: ciclos e reativação | Módulo |
| Baixa | #16 · Uma entrada por arquivo | Editorial |
| Baixa | #21 · Seção 11 sem sustentação | Editorial |

Nenhuma proposta acrescenta um axioma. O Núcleo sai da 0.4 com os mesmos quatro axiomas e 14 palavras normativas, uma a menos que na 0.3.
