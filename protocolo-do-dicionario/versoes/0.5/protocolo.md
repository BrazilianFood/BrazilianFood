# Protocolo do Dicionário Atômico · versão 0.5

> O Protocolo do Dicionário Atômico define o mínimo indivisível para que um sistema documente a si mesmo por completo: entradas com identidade estável, ligadas entre si, cobrindo tudo o que o sistema declara existir. Todo o resto é livre.

**Anexos desta versão:** [`dicionario.schema.json`](dicionario.schema.json) (esquema da serialização de referência) · [`exemplo.json`](exemplo.json) (dicionário conforme) · [`verificar.py`](verificar.py) (verificador de referência) · [`testar.py`](testar.py) (testes do verificador).

**De onde vem:** a 0.5 incorpora a Proposta 022 (issue #23), com os acréscimos de ¶ Lexicógrafo e os ajustes de § Relator, e as três observações do relato de adoção do ReproDoctor (issue #22). O que mudou está na [seção 14](#14-mudanças-em-relação-à-04-informativo). A 0.4 e a correção 0.4.1 continuam nas pastas delas.

---

## 0. Status e convenções

- **Nome:** Protocolo do Dicionário Atômico. Forma curta: Dicionário Atômico. Até a 0.3 o protocolo se chamava Protocolo do Dicionário; o nome oficial foi decidido pelo criador do protocolo na issue #20.
- **Versão:** 0.5, rascunho para discussão. A 0.5 sucede a 0.4. Enquanto o protocolo estiver em 0.x, qualquer parte pode mudar, inclusive o Núcleo.
- **Escopo:** qualquer sistema (software, produto, organização) que queira um dicionário interno de si mesmo. O protocolo não depende do Protocolo de Miniabas, mas pode se ligar a ele por um módulo (M-MIN).
- **Palavras normativas:** DEVE e NÃO DEVE indicam obrigação. DEVERIA e NÃO DEVERIA indicam recomendação forte, que só se ignora com motivo. PODE indica liberdade explícita. Correspondem a MUST, MUST NOT, SHOULD, SHOULD NOT e MAY da RFC 2119. As formas de plural (DEVEM, PODEM) valem o mesmo.
- **Normativo e informativo:** só as frases com palavras normativas obrigam, mais a definição da seção 1. Princípios, exemplos, justificativas, notas, tabelas de resumo e seções marcadas como *(informativo)* não obrigam.
- **Regra de justificação:** toda regra normativa DEVE indicar o princípio (seção 2) que a sustenta. Uma regra do Núcleo DEVE indicar também a cláusula da definição (seção 1) que ela realiza. Uma regra sem essa sustentação não entra no protocolo.
- **Espaço em branco:** neste texto, quer dizer os caracteres com a propriedade `White_Space` do Unicode (por exemplo, o espaço, a tabulação e a quebra de linha).
- **Invisível:** neste texto, quer dizer os caracteres com a propriedade `Default_Ignorable_Code_Point` do Unicode (por exemplo, U+200B, U+2060 e U+FEFF).
- **Versão do Unicode:** as propriedades do Unicode citadas neste texto (`White_Space` e `Default_Ignorable_Code_Point`), o mapeamento de minúsculas e a forma NFC são os da versão 18.0 do Unicode.

## 1. Definição

Esta definição é normativa e é a âncora de todo o Núcleo.

> Um **Dicionário** é um conjunto de entradas sobre um sistema tal que:
>
> - **D1 · Descrição:** cada entrada nomeia e descreve uma coisa do sistema;
> - **D2 · Identidade:** cada entrada tem uma identidade que não muda nem se perde;
> - **D3 · Ligação:** as entradas podem se referir umas às outras, e toda referência leva a uma entrada;
> - **D4 · Completude:** tudo o que o Dicionário declara documentar tem entrada, e toda entrada ativa corresponde a algo declarado.

Cada axioma do Núcleo realiza exatamente uma cláusula (A1 → D1, A2 → D2, A3 → D3, A4 → D4). O teste de atomicidade (seção 5) pergunta se uma proposta é necessária para alguma dessas cláusulas.

## 2. O lema e os princípios

**O lema: "A essência máxima é a liberdade máxima".** Quanto menor e mais puro o que é obrigatório, mais livre é tudo o que fica fora dele. O lema vale também para o próprio protocolo: ele cresce por módulos opcionais, e nunca pelo Núcleo, a não ser que algo se prove essencial pelo teste de atomicidade.

Os princípios são valores, e não regras. Eles não contêm palavras normativas. As regras que os aplicam estão nas seções 3 a 12, e cada uma cita o princípio que a sustenta.

| Princípio | Enunciado | Onde ele vira regra |
|---|---|---|
| **P1 · Essência** | O obrigatório contém só o que é irredutível ao conceito definido na seção 1. | Os quatro axiomas (seção 4) e o teste de atomicidade (seção 5). |
| **P2 · Liberdade por omissão** | Tudo o que o protocolo não proíbe é permitido. | Campos, seções, formatos e visuais extras são sempre válidos (S4, S5, seção 12). |
| **P3 · Neutralidade** | O protocolo não impõe tecnologia, formato, idioma nem estética. | Formatos livres de `id` e `alvo` (A1, A2); restrições de sintaxe só na serialização (S2). |
| **P4 · Preservação** | O que uma implementação não entende continua existindo. | Campos desconhecidos atravessam leituras e gravações intactos (I3). |
| **P5 · Liberdade de quem lê** | O conhecimento documentado não fica preso a uma ferramenta. | Exportação na serialização de referência (I1), verificação refazível por qualquer pessoa (seção 9) e normalizações com o mesmo resultado em qualquer ferramenta (seção 6). |

*Nota sobre P4 (informativo):* P4 não é a lei de Postel ("seja liberal no que aceita"). Ele não manda aceitar dados malformados nem corrigi-los em silêncio. Manda apenas não destruir dados bem formados que a implementação desconhece.

## 3. Classes de conformidade

O protocolo obriga três tipos de coisa diferentes, e cada um tem as suas regras:

| Classe | O que é | Regras que deve cumprir |
|---|---|---|
| **Documento** | Um Dicionário, em qualquer forma de armazenamento. | O Núcleo (seção 4) e, na serialização de referência, a seção 7. Mais os módulos que declarar (seção 10). |
| **Implementação** | Uma ferramenta que cria, edita, gera, exporta ou exibe Dicionários. | A seção 8, e as regras de exibição dos módulos que ela oferece. |
| **Verificador** | Uma ferramenta que confere se um Documento é conforme. | A seção 9, e N3 e N4 (seção 6). |

Um documento que cumpre os quatro axiomas é conforme ao Núcleo, sem depender de nenhuma ferramenta. Uma ferramenta é conforme à sua classe quando cumpre as regras dela. Uma mesma ferramenta PODE pertencer a mais de uma classe. *Sustentação:* P1, P5.

## 4. O Núcleo atômico

Os quatro axiomas falam só do Documento e não dependem de como ele é armazenado. "Atômico" quer dizer duas coisas ao mesmo tempo: nada falta (cada axioma realiza uma cláusula da definição) e nada sobra (nenhum outro requisito é necessário para a definição se cumprir).

### A1 · Entrada

Cada entrada DEVE ter quatro campos, todos textos com pelo menos um caractere que não seja espaço em branco nem invisível:

- **`id`**: o identificador da entrada (ver A2).
- **`nome`**: como a coisa descrita é chamada.
- **`resumo`**: uma explicação da coisa. O resumo DEVERIA ser compreensível sem seguir nenhuma ligação: quem lê só o resumo deveria entender o que a coisa é.
- **`alvo`**: a referência à coisa descrita no sistema (arquivo, função, componente, conceito, configuração), em formato livre.

*Realiza:* D1. *Sustentação:* P1, P3.

*Nota (informativo):* um caractere invisível no meio de um texto é permitido. Só não conta como conteúdo um texto que não tem nada além de espaço em branco e invisíveis, porque ele não aparece na tela e a entrada fica sem nome, resumo ou alvo que se possa ler. Usos legítimos, como U+200D nas sequências de emoji e U+200C em persa, continuam valendo. Nenhuma propriedade do Unicode cobre todo caractere que parece vazio: U+2800 (braille em branco), por exemplo, não é invisível neste sentido.

### A2 · Identidade perene

- O `id` DEVE ser único dentro do Dicionário.
- O `id` NÃO DEVE mudar enquanto a entrada existir, mesmo que o nome, o alvo ou qualquer outro campo mude.
- Um `id` NÃO DEVE ser apagado nem reaproveitado para outra coisa: quando a coisa descrita deixa de existir, a entrada é marcada como removida e continua no Dicionário como registro, com os quatro campos de A1.
- Uma entrada removida PODE voltar a ser ativa, com o mesmo `id`, quando a mesma coisa volta a existir.
- O `id` DEVERIA ser opaco, sem significado embutido: um id como `DIC-FUN-0042` deixa de ser verdadeiro se a coisa deixar de ser uma função.

*Realiza:* D2. *Sustentação:* P1, P5. Sem identidade perene, nenhuma ligação sobrevive ao tempo.

*Notas (informativo):*
- **Quem decide a identidade.** Se a coisa descrita continua sendo a mesma (por exemplo, uma função renomeada que mudou de arquivo) é uma decisão de quem mantém o Dicionário. Nesse caso basta atualizar o `alvo` e manter o `id`. A regra para ferramentas está em I4. O verificador não tem como decidir se é a mesma coisa, mas torna visíveis os casos suspeitos (VF6).
- **Registro da decisão.** Com M-HIS, a descrição de uma `reativacao`, ou de uma `alteracao` que muda o alvo, é o lugar natural para registrar por que se trata da mesma coisa.
- **Criação em paralelo.** Para que pessoas e ferramentas criem entradas ao mesmo tempo sem colisão, convém usar ids com aleatoriedade suficiente: por exemplo, 10 caracteres aleatórios em base 32 (50 bits), um ULID ou um UUID. Ids aleatórios evitam colisão de identidade, e não conflito de gravação (ver a nota de S1). Duas entradas criadas em paralelo para a mesma coisa aparecem no aviso "mais de uma entrada ativa com o mesmo alvo".
- **Fusão e divisão** são tratadas pelo módulo M-SUC.
- **Nome público e id.** Muitos sistemas já dão às coisas um nome público e estável, como o nome de um comando (`speed-reset`), de um endpoint ou de uma chave de configuração. Esse nome é o que o usuário escreve e o que o código procura, então o lugar dele é o `alvo`, e não o `id`. Se o comando for renomeado, basta atualizar o `alvo`, e a entrada continua a mesma.

### A3 · Ligação

- Uma entrada PODE referenciar outras entradas pelo `id`, no `resumo` e em qualquer outro campo que o documento declare como portador de referências.
- Toda referência DEVE resolver para uma entrada, ativa ou removida, deste Dicionário ou de outro que o documento declare. Uma referência que não indica outro Dicionário resolve neste.
- Uma referência a uma entrada removida DEVERIA ser sinalizada a quem lê.

*Realiza:* D3. *Sustentação:* P1. É a ligação que transforma uma lista de definições em uma rede navegável, no estilo da Wikipédia.

*Nota (informativo):* na serialização de referência, os campos portadores de referências e a forma de escrever uma referência para outro Dicionário estão em S2 e S7, e no módulo M-FED.

### A4 · Completude

- O Dicionário DEVE declarar o seu **universo**: uma descrição e um **inventário**, que é a lista concreta e finita de alvos que ele se compromete a documentar. Como o inventário é produzido é livre.
- Todo item do inventário DEVE ser o alvo de pelo menos uma entrada ativa.
- Toda entrada ativa DEVE ter um alvo presente no inventário. Quando o alvo de uma entrada sai do inventário, a entrada é marcada como removida ou, se a mesma coisa só mudou de lugar, tem o `alvo` atualizado.
- **Comparação:** alvos e itens do inventário DEVEM ser comparados como sequências de pontos de código Unicode, depois de aplicadas, na ordem em que o universo as declara, as normalizações que ele declarar. Sem declaração, nenhuma normalização é aplicada. É por essa comparação que se decide se a coisa existe.

*Realiza:* D4. *Sustentação:* P1, P2.

*Nota (informativo):* o Núcleo garante a completude em relação ao inventário, e não em relação ao sistema. A fidelidade do inventário ao sistema é responsabilidade de quem o produz. Um inventário gerado a partir do sistema (M-COD) é a forma recomendada de fechar essa distância. As normalizações que existem e como cada uma funciona estão na seção 6, fora do Núcleo.

*Nota (informativo):* o universo é um recorte declarado. Um sistema com partes que só existem durante a execução, como plugins carregados na hora, tem duas saídas: deixar essas partes fora do inventário e dizer isso em `universo.descricao`, ou incluí-las por um gerador próprio que as liste (S6). O que não pode acontecer é o universo dizer que cobre algo que o inventário não lista.

## 5. O teste de atomicidade

Uma proposta só entra no Núcleo se passar nas duas perguntas:

1. **A proposta é necessária para cumprir alguma das cláusulas D1 a D4?** Se não for, ela vira módulo opcional, regra da serialização, regra de uma classe de conformidade ou normalização.
2. **Ela pode ser expressa como combinação dos axiomas que já existem?** Se puder, não é um axioma novo. No máximo é um esclarecimento dentro de um axioma existente.

Mudar a definição (seção 1) é uma mudança de Núcleo e segue as mesmas regras.

*Aplicações (informativo):* página padrão, categorias, índices, histórico, fluxogramas, navegação, idiomas, federação e sucessão falham na primeira pergunta, e por isso são módulos. Os caracteres reservados do `id` também falham (D2 se cumpre com qualquer alfabeto), e por isso ficam na serialização (S2). O catálogo de normalizações falha também (D4 se cumpre com qualquer comparação determinística), e por isso fica na seção 6. A reativação passa como esclarecimento de D2: sem ela, não se sabe se "não reaproveitar o `id`" proíbe a mesma coisa de voltar.

## 6. Normalizações

Uma normalização transforma um texto antes da comparação de A4. O universo declara quais aplicar e em que ordem. Esta seção está fora do Núcleo: acrescentar uma normalização é uma versão menor (seção 12).

- **N1 · Normalizações do protocolo.** O protocolo define três normalizações:
  - `barras`: cada `\` vira `/`.
  - `minusculas`: aplica o mapeamento padrão de minúsculas do Unicode (*toLowercase*, seção 3.13 do padrão Unicode), sem regras específicas de idioma. Por exemplo, "I" vira "i" em qualquer máquina, e não "ı".
  - `nfc`: aplica a Forma de Normalização C do Unicode (UAX #15).

  Quando `nfc` é declarada junto com outras, ela DEVERIA vir por último, porque o mapeamento de minúsculas pode deixar um texto fora da forma NFC. O universo DEVERIA declarar `nfc` quando alvos ou itens do inventário podem conter caracteres fora do ASCII. *Sustentação:* P3, P5.
- **N2 · Extensões.** Extensões PODEM definir outras normalizações, com nome qualificado (S5). O nome DEVERIA levar a uma definição pública. Um nome sem `/` que não está em N1 não é uma normalização válida. *Sustentação:* P2, P5.
- **N3 · Normalização desconhecida.** Um verificador que não conhece uma normalização declarada NÃO DEVE executar V5 e V6 sem ela, e DEVE informar o caso como erro do verificador (VF4). *Sustentação:* P5.
- **N4 · Itens que se confundem.** Itens do inventário que ficam iguais depois de normalizados DEVEM contar como um só item na cobertura, e o verificador DEVERIA avisar. *Sustentação:* P5.

*Nota (informativo):* em NFC, "ç" e "ã" são um ponto de código cada; em NFD, são a letra mais um sinal combinante. Na tela as duas formas são iguais, mas numa comparação por pontos de código são textos diferentes. Isso acontece com acentos do português: o sistema de arquivos HFS+ do macOS grava nomes em NFD, e textos colados de outras fontes chegam em qualquer das formas. Sem `nfc`, o mesmo item pode falhar em V5 e V6 ao mesmo tempo, sem nenhuma diferença visível.

## 7. Serialização de referência

Estas regras valem para o Documento quando ele está na serialização de referência.

**S1 · Formato.** A serialização de referência é JSON, definida pelo esquema [`dicionario.schema.json`](dicionario.schema.json). O arquivo DEVE ser um texto I-JSON (RFC 7493). Isso quer dizer, em particular:

- o arquivo está codificado em UTF-8, sem marca de ordem de bytes (BOM) no início;
- nenhum objeto tem dois membros com o mesmo nome;
- nenhum texto, nem nome de membro, tem substituto isolado (U+D800 a U+DFFF) ou não caractere (U+FDD0 a U+FDEF e os dois últimos pontos de código de cada plano, como U+FFFE e U+FFFF).

Os números DEVEM caber na precisão dupla do IEEE 754, e os inteiros DEVEM ficar entre −(2⁵³−1) e 2⁵³−1, como a RFC 7493 recomenda. A serialização existe para troca e verificação, e não obriga ninguém a guardar os dados assim. *Sustentação:* P3, P5.

*Nota (informativo):* sem essas regras, o mesmo arquivo pode ter dois sentidos. Com uma chave repetida, um leitor de JSON fica com o primeiro valor e outro fica com o último, e o mesmo documento seria conforme para um verificador e não para outro (#23).

```json
{
  "protocolo": "dicionario-atomico/0.5",
  "universo": {
    "descricao": "Classes, funções e configurações públicas do app",
    "inventario": ["src/miniaba.js#MiniabaManager", "config#animacaoAbrir"]
  },
  "entradas": [
    {
      "id": "k7f2q9w3mx",
      "nome": "MiniabaManager",
      "resumo": "Gerenciador central que guarda as miniabas, seus estados e sua ordem, e recalcula o Tipo da janela a cada mudança. Ver [[p3x9m4c8tz|Animação de abrir]].",
      "alvo": "src/miniaba.js#MiniabaManager"
    },
    {
      "id": "p3x9m4c8tz",
      "nome": "Animação de abrir",
      "resumo": "Configuração que escolhe o efeito visual usado quando uma miniaba abre; o padrão é a persiana.",
      "alvo": "config#animacaoAbrir"
    }
  ]
}
```

| Campo | Obrigatório | Significado |
|---|---|---|
| `protocolo` | sim | Identificador e versão do protocolo, no formato `dicionario-atomico/0.5`. |
| `universo.descricao` | sim | O que o Dicionário se compromete a documentar, em palavras. |
| `universo.inventario` | sim | A lista concreta de alvos (A4, S6). |
| `universo.normalizacao` | não | Lista ordenada de normalizações aplicadas na comparação (A4, seção 6). |
| `universo.fonte` | não | `manual` ou `gerado`. Informa de onde vem o inventário. |
| `universo.gerador` | não | Texto livre que descreve como o inventário foi produzido (S6). |
| `conformidade` | não | Módulos e perfil que o documento declara (S7). |
| `entradas` | sim | A lista de entradas. Cada uma tem `id`, `nome`, `resumo`, `alvo` e, se removida, `removida` (S3). |

*Nota (informativo):* guardar uma entrada por arquivo e gerar o export de referência a partir desses arquivos é conforme. É a forma recomendada quando várias pessoas ou ferramentas editam o Dicionário ao mesmo tempo, porque cada edição toca só o arquivo da sua entrada, e não uma lista `entradas` comum. A verificação é feita sobre o export.

**S2 · Ligações e ids.** Nos campos de texto portadores de referências (S7), uma ligação segue esta gramática:

```
ligacao  = "[[" destino [ "|" exibido ] "]]"
destino  = [ prefixo ":" ] id
prefixo  = um ou mais caracteres, nenhum deles reservado
id       = um ou mais caracteres, nenhum deles reservado
exibido  = zero ou mais caracteres, sem quebra de linha e sem a sequência "]]"
escape   = "\[[" , que produz "[[" literal
```

- Os caracteres **reservados** são `[`, `]`, `|`, `:`, `\` e espaço em branco. Um `id` NÃO DEVE conter caracteres reservados.
- Uma **quebra de linha**, aqui, é LF, CR, NEL (U+0085), LS (U+2028) ou PS (U+2029).
- Todo `[[` que não vem depois de `\` começa uma ligação, que termina no primeiro `]]` seguinte. O destino vai até o primeiro `|`. Um `|` depois do primeiro faz parte do texto exibido.
- Um `[[` que não forma uma ligação válida por essa gramática, inclusive um `[[` sem `]]` na mesma linha, é uma ligação malformada (V4).
- Uma `\` seguida de qualquer coisa que não seja `[[` é literal.
- Um prefixo só vale com o módulo M-FED.
- Um `id` DEVERIA usar só caracteres ASCII imprimíveis. Um `id` com outros caracteres DEVE estar em NFC, e as ligações para ele também.

*Sustentação:* P3, P5.

*Nota (informativo):* com essa gramática, uma barra invertida logo antes de uma ligação não tem como ser escrita (ver seção 13). Código que contém `[[`, como `lista[[1]]` em R ou os textos longos de Lua, se escreve com o escape (`lista\[[1]]`) nos campos portadores, ou fica num campo que não é portador, como `secoes.exemplos` do M-PAG.

**S3 · Estado.** Uma entrada removida DEVE ter `"removida": true`. O campo `removida`, quando presente, DEVE ser `true` ou `false`. A ausência do campo, ou `false`, quer dizer ativa. *Sustentação:* P1, P5.

**S4 · Campos livres.** Um documento PODE ter campos que o protocolo não define, em qualquer nível. *Sustentação:* P2.

**S5 · Nomes de campos.** Campos de extensão DEVERIAM ter nome qualificado no formato `dono/campo` (por exemplo, `brazilianfood/revisor`). Os nomes definidos pelo protocolo e pelos módulos oficiais não contêm `/` (seção 12, governança). *Sustentação:* P2.

**S6 · Inventário.** No export, `universo.inventario` DEVE ser a lista concreta usada na verificação. Como ela foi produzida é livre: ela PODE ser gerada por qualquer meio no momento do export, e o gerador PODE ser descrito em `universo.gerador`. *Sustentação:* P3, P5.

**S7 · Conformidade declarada e campos portadores.** Um documento que adota módulos DEVE declará-los em `conformidade.modulos`, cada um como `CÓDIGO/versão` (por exemplo, `M-CAT/0.4`). É essa lista que diz ao verificador quais regras e quais campos conferir. `conformidade.perfil` é opcional e livre (S4 e seção 11), e apenas informativo. Na serialização de referência, os campos portadores de referências (A3) são o `resumo` e os que os módulos declarados definem como portadores (seção 10), seja como texto com ligações (S2), seja como `id`. *Sustentação:* P5.

```json
"conformidade": { "perfil": "Vivo", "modulos": ["M-PAG/0.4", "M-CAT/0.4", "M-IDX/0.4", "M-HIS/0.4", "M-COD/0.4"] }
```

## 8. Regras para implementações

Uma ferramenta que cria, edita, gera ou exporta Dicionários:

- **I1 · Exportação.** DEVERIA conseguir exportar o Dicionário na serialização de referência, para que ele possa ser lido e verificado sem a ferramenta. *Sustentação:* P5.
- **I2 · Sintaxe de ligação.** PODE usar outra sintaxe de ligação internamente, mas DEVE convertê-la para a de S2 ao exportar. *Sustentação:* P3, P5.
- **I3 · Preservação.** DEVE preservar, com seus valores, os campos que não entende, ao ler e regravar. A ordem das entradas e dos campos PODE mudar. *Sustentação:* P4.
- **I4 · Identidade.** PODE sugerir que duas coisas são a mesma, mas NÃO DEVE trocar o `id` de uma coisa que o mantenedor declarou ser a mesma. *Sustentação:* P1, P5.

## 9. Verificação

### Linha de base

A V3 compara dois estados do Dicionário: o atual e a **linha de base**. A linha de base é o último export publicado do Dicionário em que nenhuma verificação falhou, exceto V5. Ela DEVERIA estar versionada junto com o sistema (por exemplo, no git), e não guardada só pela ferramenta. Assim qualquer pessoa pode refazer a V3, inclusive durante a adoção (seção 11). *Sustentação:* P5.

### As sete verificações

| Verificação | Regra | Falha quando |
|---|---|---|
| **V1 · Estrutura** | A1, S1, S3, S7 | O arquivo não é UTF-8 ou começa com BOM, tem um objeto com chave repetida, tem um texto ou nome de membro com substituto isolado ou não caractere, ou tem um número fora da faixa de S1; o documento não tem a forma de S1; alguma entrada não tem `id`, `nome`, `resumo` ou `alvo`, ou algum deles não é texto ou só tem espaço em branco e invisíveis; `removida` não é `true` nem `false`; ou `conformidade` não tem a forma de S7. |
| **V2 · Identificadores** | A2, S2 | Dois registros usam o mesmo `id`, um `id` contém caractere reservado, ou um `id` com caracteres fora do ASCII não está em NFC. |
| **V3 · Perenidade** | A2 | Um `id` presente na linha de base sumiu. |
| **V4 · Resolução** | A3, S2 | Uma referência, num campo portador, aponta para um `id` que não existe, está malformada, ou tem prefixo sem o módulo M-FED. |
| **V5 · Cobertura** | A4 | Um item do inventário não é alvo de nenhuma entrada ativa. |
| **V6 · Órfãos** | A4 | Uma entrada ativa tem um alvo que não está no inventário. |
| **V7 · Universo** | A4, S6, N2 | O universo, o inventário ou as normalizações não existem ou não têm a forma de S1, ou uma normalização declarada não é válida. |

Os módulos declarados acrescentam as suas próprias verificações (seção 10).

### Regras para verificadores

- **VF1 · Núcleo.** Um verificador DEVE executar V1 a V7. A V3 só é dispensada quando a ausência de linha de base é declarada (VF3). V5 e V6 só deixam de ser executadas quando não há como comparar: V7 falhou, ou uma normalização declarada é desconhecida (N3). Toda verificação não executada DEVE aparecer como tal no resultado, e não como aprovada.
- **VF2 · Módulos.** Um verificador DEVERIA conferir os módulos declarados que conhece, e DEVE avisar sobre os que não confere. Ele DEVE procurar referências só nos campos portadores (S7).
- **VF3 · Linha de base explícita.** A falta de linha de base DEVE ser explícita. Na primeira verificação, quem verifica declara que é a primeira. Sem linha de base e sem essa declaração, ou com uma linha de base indicada que não pode ser lida, o resultado é um erro do verificador, e não "conforme".
- **VF4 · Erros próprios.** Um erro do verificador (arquivo ilegível, falha interna, normalização ou versão que ele não conhece) DEVE ser informado como erro, e nunca como "não conforme". Na linha de comando, a convenção é: 0 conforme, 1 não conforme, 2 erro.
- **VF5 · Sem correção silenciosa.** Um verificador NÃO DEVE corrigir o documento para fazê-lo passar, por exemplo aparando espaços de um `id` dentro de uma ligação ou normalizando um `id` para NFC.
- **VF6 · Identidade.** Um verificador que executa V3 DEVERIA avisar quando uma entrada é reativada com um `alvo` diferente do que tinha na linha de base, e quando uma entrada ativa muda `nome` e `alvo` ao mesmo tempo em relação à linha de base.
- **VF7 · Versão.** Um verificador que não confere a versão declarada em `protocolo` DEVE informar erro do verificador, e não "não conforme". Ele DEVERIA dizer qual verificador confere aquela versão, quando souber.
- **VF8 · Caracteres não atribuídos.** Quando um texto que o verificador precisa normalizar (A4, seção 6) ou conferir em NFC (S2, V2) tem um caractere não atribuído na versão do Unicode do verificador, o resultado é erro do verificador (VF4). O verificador DEVERIA dizer qual é o caractere e qual versão do Unicode ele usa.

*Sustentação:* P5 (VF1 a VF4, VF6 a VF8); P4 (VF5).

*Nota (informativo):* a versão do Unicode de um verificador pode ser anterior à da seção 0. A do Python, por exemplo, muda com a versão do Python (o 3.13 usa a 15.1). Pela política de estabilidade do Unicode, a forma NFC de um texto feito só de caracteres atribuídos não muda de uma versão para a seguinte. Então a diferença de versão só pesa nos caracteres que o verificador não conhece, e a VF8 faz desses casos um erro, e não um resultado diferente.

### Resultado

- **Conforme:** todas as verificações passam.
- **Avisos** (não impedem a conformidade): ligação para entrada removida; mais de uma entrada ativa com o mesmo alvo; itens do inventário que se confundem depois de normalizados (N4); módulo declarado que o verificador não confere; V3 não executada; os casos de VF6; os avisos dos módulos.
- **Cobertura:** o verificador DEVERIA informar a cobertura do inventário, que é o número de itens com entrada ativa dividido pelo total de itens (N4). *Sustentação:* P5.
- **Relatório de alteração:** o verificador DEVERIA listar as entradas criadas, alteradas, removidas e reativadas em relação à linha de base, separando as alteradas em que o `alvo` mudou e mostrando o `alvo` anterior e o atual delas e das reativadas. *Sustentação:* P5.

## 10. Módulos opcionais

Cada módulo acrescenta uma capacidade sem mudar o Núcleo. Nesta versão, os módulos oficiais continuam na versão 0.4, porque nenhuma regra deles mudou, e se declaram como `CÓDIGO/0.4`.

### 10.1 Regras gerais

- **MOD1.** Um módulo DEVE declarar o seu código, a sua versão, os módulos de que depende e os campos que reserva. Entre esses campos, DEVE dizer quais são portadores de referências e de que forma: texto com ligações (S2) ou `id`.
- **MOD2.** Um módulo DEVE depender só do Núcleo ou de módulos que ele declara.
- **MOD3.** Um módulo NÃO DEVE mudar o significado de um campo do Núcleo nem de outro módulo, nem acrescentar restrições ao Núcleo.
- **MOD4.** Um módulo não oficial DEVERIA usar nomes qualificados (S5) para o código e para os campos.
- **MOD5.** Quem adota escolhe quais módulos usar. Um documento que declara um módulo DEVE cumprir todas as regras dele e DEVE declarar também os módulos de que ele depende.

*Sustentação:* P1, P2 (MOD1 a MOD5); P5 (campos portadores em MOD1).

### 10.2 Resumo dos módulos *(informativo)*

| Módulo | Depende de | Campos reservados | Campos portadores | O que acrescenta |
|---|---|---|---|---|
| **M-PAG · Página Padrão** | Núcleo | `secoes` (entrada) | 5 chaves de `secoes` (texto) | Página de 11 seções em ordem fixa. |
| **M-CAT · Categorias** | Núcleo | `categoria` (entrada), `taxonomia` (documento) | nenhum | Categoria de cada entrada, numa taxonomia hierárquica. |
| **M-IDX · Índices** | Núcleo | nenhum | nenhum | Índice alfabético e, com M-CAT, por categoria. |
| **M-HIS · Histórico** | Núcleo | `historico` (entrada) | `historico[].descricao` (texto) | Registro de cada mudança da entrada. |
| **M-SUC · Sucessão** | Núcleo | `sucessores` (entrada) | `sucessores` (`id`) | Entradas que substituem uma entrada removida. |
| **M-COD · Vínculo com código** | Núcleo | nenhum | nenhum | Inventário gerado a partir do código e anotações no código. |
| **M-GLO · Glosas (marcador "i")** | Núcleo | `glosas` (documento) | nenhum no documento | Termos marcados no texto da aplicação, que mostram o resumo. |
| **M-NAV · Navegação** | Núcleo | nenhum | nenhum | O Dicionário como aplicação própria. |
| **M-MIN · Ligação com Miniabas** | M-NAV | nenhum | nenhum | Cada entrada numa miniaba. |
| **M-FLX · Fluxogramas** | Núcleo | `diagrama` (entrada) | `diagrama.elementos[].entrada` (`id`) | Diagramas em vários níveis de abstração. |
| **M-I18N · Idiomas** | Núcleo | `idioma` (documento), `traducoes` (entrada) | `traducoes.*.nome` e `traducoes.*.resumo` (texto) | Idioma principal e traduções. |
| **M-FED · Federação** | Núcleo | `federacao` (documento) | nenhum novo (prefixos em S2) | Ligações para outros dicionários. |

### 10.3 M-PAG · Página Padrão

- **PAG1.** `secoes`, quando presente, DEVE ser um objeto, e o valor de cada chave definida por este módulo DEVE ser um texto. As chaves definidas são `sintaxe`, `descricao`, `parametros`, `estados`, `exemplos`, `detalhes` e `ver_tambem`. Outras chaves seguem S4 e S5.
- **PAG2.** Uma implementação que exibe a página de uma entrada DEVE mostrar as seções na ordem e com os nomes da tabela abaixo.
- **PAG3.** Uma seção DEVERIA ser omitida só quando não se aplica.
- **PAG4.** São portadores de referências, como texto com ligações: `secoes.descricao`, `secoes.parametros`, `secoes.estados`, `secoes.detalhes` e `secoes.ver_tambem`. O texto de `secoes.sintaxe` e de `secoes.exemplos` é literal.

*Sustentação:* P1, P2 (PAG1 a PAG3); P3, P5 (PAG4).

| # | Seção | De onde vem |
|---|---|---|
| 1 | Nome, ID e categoria | `nome` e `id` (Núcleo); `categoria` (M-CAT) |
| 2 | Resumo | `resumo` (Núcleo) |
| 3 | Sintaxe / assinatura | `secoes.sintaxe` |
| 4 | Descrição detalhada | `secoes.descricao` |
| 5 | Argumentos, parâmetros e retorno | `secoes.parametros` |
| 6 | Estados, eventos e comportamentos relacionados | `secoes.estados` |
| 7 | Exemplos de uso | `secoes.exemplos` |
| 8 | Detalhes e observações (casos-limite, erros, decisões de projeto) | `secoes.detalhes` |
| 9 | Localização no código | `alvo` (Núcleo; M-COD) |
| 10 | Ver também | `secoes.ver_tambem` |
| 11 | Histórico de versões da entrada | `historico` (M-HIS) |

Sem M-CAT, a categoria não aparece na seção 1. Sem M-HIS, a seção 11 não se aplica.

*Nota (informativo):* a lista de seções vem da seção D.4 do prompt-mestre v2, o documento em que o criador do protocolo a definiu. A tabela acima é a fonte normativa.

### 10.4 M-CAT · Categorias

- **CAT1.** O documento DEVE ter `taxonomia`: um objeto em que cada chave é o nome de uma categoria e cada valor é um objeto.
- **CAT2.** Cada entrada ativa DEVE ter `categoria`, e o valor DEVE ser uma chave de `taxonomia`.
- **CAT3.** Uma categoria PODE indicar uma categoria-pai no campo `pai`, que DEVE ser uma chave de `taxonomia`. Seguindo os pais a partir de qualquer categoria, NÃO DEVE ser possível voltar a ela.
- **CAT4.** A categoria NÃO DEVERIA ser codificada no `id`.

*Sustentação:* P1, P2 (CAT1 a CAT3); P1, P5 (CAT4).

```json
"taxonomia": { "Interface": {}, "Funções": { "pai": "Interface" }, "Configurações": {} }
```

### 10.5 M-IDX · Índices

- **IDX1.** Uma implementação que adota M-IDX DEVE oferecer um índice alfabético das entradas ativas, pelo `nome`.
- **IDX2.** Com M-CAT, ela DEVE oferecer também um índice por categoria.
- **IDX3.** Os índices DEVEM ser gerados a partir das entradas, e NÃO DEVEM ser mantidos à mão.

*Sustentação:* P1, P2.

*Nota (informativo):* duas entradas ativas podem ter o mesmo `nome` quando descrevem coisas diferentes, por exemplo um comando e uma configuração chamados "Velocidade padrão". No índice, elas se distinguem mostrando ao lado do nome a categoria (M-CAT) ou o tipo da coisa. Isso não pede regra nova, porque com M-CAT a categoria já separa as duas.

### 10.6 M-HIS · Histórico

- **HIS1.** `historico`, quando presente, DEVE ser uma lista de registros. Cada registro DEVE ter `data` (data no formato `AAAA-MM-DD`, que PODE ser seguida de hora no formato da RFC 3339), `versao` (texto), `tipo` e `descricao` (texto).
- **HIS2.** `tipo` DEVE ser `criacao`, `alteracao`, `remocao` ou `reativacao`.
- **HIS3.** Toda mudança numa entrada DEVE ganhar um registro em `historico`. Uma remoção é uma mudança como qualquer outra.
- **HIS4.** `descricao` é portadora de referências, como texto com ligações.

*Sustentação:* P1, P2 (HIS1 a HIS3); P5 (HIS4).

### 10.7 M-SUC · Sucessão

- **SUC1.** Só uma entrada removida PODE ter `sucessores`. Ao reativar uma entrada, o campo DEVE ser retirado.
- **SUC2.** `sucessores` DEVE ser uma lista não vazia de ids: um, em fusão ou troca; vários, em divisão.
- **SUC3.** Um sucessor NÃO DEVE ser a própria entrada. Cada sucessor é uma referência na forma `id` e, por isso, resolve como pede A3.
- **SUC4.** A relação de sucessão NÃO DEVE ter ciclos: seguindo os sucessores a partir de qualquer entrada, não é possível voltar a ela.
- **SUC5.** Uma implementação que sinaliza uma ligação para uma entrada removida DEVERIA mostrar também os sucessores dela.
- **SUC6.** Um verificador DEVERIA avisar quando, seguindo os sucessores de uma entrada removida, nenhuma entrada ativa é alcançada.

*Sustentação:* P1, P2.

*Nota (informativo):* com M-HIS, a reativação fica registrada, e o registro é o lugar para dizer o que aconteceu com os antigos sucessores.

### 10.8 M-COD · Vínculo com código

- **COD1.** O inventário DEVE ser gerado varrendo o código, e `universo.fonte` DEVE ser `gerado`.
- **COD2.** Anotações no código que apontam para entradas (por exemplo, `@dic k7f2q9w3mx`) DEVEM apontar para ids existentes no Dicionário.
- **COD3.** Um verificador que conhece o gerador descrito em `universo.gerador` DEVERIA regerar o inventário e avisar quando a lista regerada difere da exportada.

*Sustentação:* P1, P2 (COD1, COD2); P5 (COD3).

### 10.9 M-GLO · Glosas (marcador "i")

- **GLO1.** Cada termo marcado no texto da aplicação DEVE apontar para um `id`, que DEVE resolver como pede A3.
- **GLO2.** Uma implementação DEVE mostrar o resumo da entrada quando o termo marcado é apontado ou recebe o foco, e DEVE abrir a entrada quando ele é ativado.
- **GLO3.** `glosas`, quando presente, DEVE ser um objeto. `glosas.limite_resumo`, quando presente, DEVE ser um número inteiro positivo: o tamanho máximo, em caracteres, de um resumo exibido como glosa.
- **GLO4.** Um verificador DEVERIA avisar quando o resumo de uma entrada ativa passa de `glosas.limite_resumo`.

*Sustentação:* P1, P2 (GLO1 a GLO3); P5 (GLO4).

*Nota (informativo):* os termos marcados ficam no texto da aplicação, e não no Dicionário, por isso o módulo não tem campos portadores no documento. A GLO1 é conferida por quem tem acesso ao texto da aplicação.

### 10.10 M-NAV · Navegação

- **NAV1.** Uma implementação que adota M-NAV DEVE oferecer o Dicionário como aplicação própria, com busca, voltar e avançar entre as entradas visitadas e trilha de localização.
- **NAV2.** Como isso é exibido é livre.

*Sustentação:* P2, P3.

### 10.11 M-MIN · Ligação com Miniabas

- **MIN1.** Cada entrada DEVE abrir numa miniaba.
- **MIN2.** Seguir uma ligação DEVE abrir outra miniaba em modo de navegação, deixando a anterior como lombada.

*Sustentação:* P2.

### 10.12 M-FLX · Fluxogramas

- **FLX1.** Cada diagrama DEVE ser uma entrada, com o campo `diagrama`, e o alvo dela segue A4 como o de qualquer outra entrada.
- **FLX2.** `diagrama` DEVE ser um objeto com `elementos`, uma lista de objetos. Cada elemento DEVE ter `entrada`, o `id` da entrada que ele representa.
- **FLX3.** `diagrama.elementos[].entrada` é portador de referências, na forma `id`. Um elemento que aponta para outra entrada com `diagrama` leva a um diagrama de outro nível de abstração.
- **FLX4.** A forma de desenhar o diagrama (posições, setas, estilos) é livre e PODE ser descrita em outros campos de `diagrama`.

*Sustentação:* P1, P2 (FLX1, FLX2, FLX4); P5 (FLX3).

### 10.13 M-I18N · Idiomas

- **I18N1.** O documento DEVE ter `idioma`, o idioma principal, como etiqueta BCP 47 (por exemplo, `pt-BR`).
- **I18N2.** `traducoes`, quando presente, DEVE ser um objeto em que cada chave é uma etiqueta BCP 47 e cada valor é um objeto com `nome` e `resumo`, ambos textos.
- **I18N3.** `traducoes.*.nome` e `traducoes.*.resumo` são portadores de referências, como texto com ligações.
- **I18N4.** Um verificador DEVERIA avisar quando uma entrada ativa não tem tradução para um idioma que outra entrada ativa tem.

*Sustentação:* P2, P3 (I18N1, I18N2); P5 (I18N3, I18N4).

### 10.14 M-FED · Federação

- **FED1.** Uma referência para outro dicionário é escrita com prefixo, `[[prefixo:id]]` (S2). Cada prefixo usado DEVE estar declarado em `federacao`.
- **FED2.** `federacao` DEVE ser um objeto em que cada chave é um prefixo e cada valor é um objeto com `local`, o lugar de onde se lê o export do outro dicionário, e `sha256`, o hash SHA-256 desse export em hexadecimal. O par fixa um export publicado: a resolução é feita contra ele.
- **FED3.** O `id` depois do prefixo DEVE existir no export fixado, ativo ou removido.
- **FED4.** Se o export fixado não puder ser lido, ou se o arquivo lido não tiver o hash declarado, o resultado é erro do verificador (VF4).

*Sustentação:* P1, P5.

*Nota (informativo):* como os ids do outro dicionário são perenes (A2), uma ligação que resolve no export fixado continua válida nas versões seguintes dele. Atualizar o export fixado (`local` e `sha256`) é uma decisão explícita de quem mantém o documento, e o resultado da verificação não depende da rede nem do momento.

## 11. Perfis e declaração de conformidade

Um perfil é só um nome para uma combinação comum de módulos. Os perfis não criam regras novas.

| Perfil | Módulos | Para quem |
|---|---|---|
| **Átomo** | Nenhum, só o Núcleo | Quem quer apenas a garantia de que nada fica sem definição. |
| **Referência** | M-PAG, M-CAT, M-IDX, M-HIS | Documentação formal no estilo dos manuais de referência da SAS, publicada ou impressa. |
| **Vivo** | Referência + M-COD | Projetos de software em que o Dicionário acompanha o código automaticamente. |
| **Integrado** | Vivo + M-GLO, M-NAV, M-MIN, M-FLX | Aplicações em que o Dicionário é navegável, aparece como glosa no texto do próprio sistema e é ilustrado por diagramas. |

M-SUC, M-I18N e M-FED não fazem parte de nenhum perfil e se somam a qualquer um.

**Forma de declarar:** "Conforme ao Protocolo do Dicionário Atômico 0.5, perfil Vivo" ou, para uma combinação própria, "Conforme ao Protocolo do Dicionário Atômico 0.5 + M-GLO, M-HIS". Nos dados, por `conformidade` (S7).

**Em adoção.** Um projeto que ainda não cobre todo o inventário não é conforme, mas PODE declarar o progresso assim: "Em adoção ao Protocolo do Dicionário Atômico 0.5, cobertura de 62%", usando a cobertura calculada pelo verificador (seção 9). Essa declaração NÃO DEVE ser usada se alguma verificação além de V5 falhar. *Sustentação:* P2, P5.

## 12. Extensões, versões e governança

O protocolo cresce de fora para dentro: primeiro como extensão livre, depois como módulo e, só em último caso, no Núcleo.

**Extensões**

- Qualquer pessoa PODE criar campos, seções, normalizações ou módulos próprios sem pedir permissão. *Sustentação:* P2.
- Campos, normalizações e módulos de extensão DEVERIAM usar nomes qualificados (S5). *Sustentação:* P2.
- Uma extensão muito usada PODE ser proposta como módulo oficial. *Sustentação:* P2.

**Versões** *(informativo)*

- **Versão maior** (1.0.0 → 2.0.0): qualquer mudança no Núcleo ou na definição. Espera-se que seja rara.
- **Versão menor** (1.0.0 → 1.1.0): módulo novo, normalização nova ou regra nova dentro de um módulo ou de uma classe, sem quebrar quem já cumpria.
- **Correção** (1.0.0 → 1.0.1): texto mais claro, sem mudar nenhuma regra.
- Antes da 1.0.0, qualquer versão menor pode mudar o Núcleo.
- Módulos têm versão própria.

**Governança**

1. Mudanças entram por propostas numeradas e públicas (issues com o título `Proposta NNN: <assunto>`).
2. Toda proposta para o Núcleo DEVE passar pelo teste de atomicidade, dizer qual cláusula da definição ela realiza e qual princípio a sustenta. *Sustentação:* P1.
3. Toda versão publicada DEVE vir com o esquema da serialização, o conjunto de verificações atualizado e uma implementação de referência que passa nele. *Sustentação:* P5.
4. Uma versão publicada NÃO DEVE ser editada. Correções vão para uma versão nova. *Sustentação:* P5.
5. Os nomes de campos definidos pelo protocolo e pelos módulos oficiais NÃO DEVEM conter `/`, e dois módulos oficiais NÃO DEVEM reservar o mesmo campo. *Sustentação:* P2.
6. O próprio protocolo DEVERIA ser documentado como um dicionário conforme ao perfil Referência. *Sustentação:* P5.

## 13. Questões em aberto *(informativo)*

Herdadas da 0.1 e ainda sem decisão:

- **O lema no texto exibido:** se toda implementação conforme deve exibir o lema.
- **Idioma das chaves** da serialização: português (`resumo`, `alvo`) ou inglês, com traduções oficiais do texto.
- **Licença:** por exemplo, CC-BY para o texto e MIT para a implementação de referência.
- **Protocolo de Miniabas** escrito na mesma estrutura, para encaixar pelo M-MIN.

Herdadas da 0.3:

- **Autodocumentação:** o protocolo ainda não é ele mesmo um dicionário conforme (governança, item 6). Com as regras numeradas da 0.4, cada regra pode virar uma entrada, com id opaco e o rótulo ("A1 · Entrada") no `nome`.
- **Esquemas dos módulos:** o esquema anexo cobre o Núcleo e a forma dos campos de M-SUC, M-CAT, M-HIS e M-PAG. Os outros módulos ainda não têm esquema.

Herdadas da 0.4:

- **Barra invertida antes de uma ligação:** a gramática de S2 não permite escrever `\` logo antes de uma ligação. Definir `\\` como barra literal resolveria, mas muda o sentido de textos que já contêm `\\`.
- **Formatos novos:** a forma de `taxonomia` (CAT1), de `diagrama` (FLX2) e dos registros de `historico` (HIS1) não estava escrita na 0.3 e foi definida na 0.4. Ela está aberta a revisão antes de chegar à 1.0.0.

Novas:

- **Tabelas do Unicode no verificador:** o verificador de referência traz as tabelas de `White_Space` e `Default_Ignorable_Code_Point`, mas a forma NFC e o mapeamento de minúsculas vêm do Python. Trazer essas tabelas também tiraria a dependência da versão do Python, ao custo de um verificador bem maior.

## 14. Mudanças em relação à 0.4 *(informativo)*

| Tema | 0.4 | 0.5 | Origem |
|---|---|---|---|
| Texto "vazio" em A1 | Só espaço em branco | Só espaço em branco e invisíveis (`Default_Ignorable_Code_Point`); um nome feito só de U+200B passa a falhar em V1 | #23 |
| Formato do arquivo | JSON | I-JSON (RFC 7493): UTF-8 sem BOM, sem chaves repetidas, sem substitutos isolados nem não caracteres, números na precisão dupla | #23 |
| Versão do Unicode | Não fixada | 18.0, na seção 0 | #23 |
| Caractere não atribuído na versão do verificador | O resultado dependia da versão do Python | Erro do verificador (VF8) | #23 |
| Nome público × id | Não dito | Nota em A2: o nome público vai no `alvo` | #22 |
| Nomes iguais no índice | Não dito | Nota em M-IDX: mostrar a categoria ou o tipo | #22 |
| Partes que só existem na execução | Não dito | Nota em A4: o universo é um recorte declarado | #22 |
| Módulos oficiais | 0.4 | Continuam na 0.4 | · |
| Verificador de referência | 0.4.1 | Confere as regras novas e só aceita `dicionario-atomico/0.5`; para documentos 0.4, use o da 0.4.1 | #22, #23 |
