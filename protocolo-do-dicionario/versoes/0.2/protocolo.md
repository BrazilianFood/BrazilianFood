# Protocolo do Dicionário · versão 0.2

> O Protocolo do Dicionário define o mínimo indivisível para que um sistema documente a si mesmo por completo: entradas com identidade estável, ligadas entre si, cobrindo tudo o que o sistema declara existir. Todo o resto é livre.

**Anexos desta versão:** [`dicionario.schema.json`](dicionario.schema.json) (esquema da serialização de referência) · [`exemplo.json`](exemplo.json) (dicionário conforme) · [`verificar.py`](verificar.py) (verificador de referência).

**O que mudou desde a 0.1:** resumo na [seção 10](#10-mudanças-em-relação-à-01-informativo); análise completa em [`../../estudo/`](../../estudo/).

---

## 0. Status e convenções

- **Versão:** 0.2, rascunho para discussão. Sucede a 0.1. Enquanto o protocolo estiver em 0.x, qualquer parte pode mudar, inclusive o Núcleo, como é costume no versionamento semântico para versões iniciais.
- **Escopo:** qualquer sistema (software, produto, organização) que queira um dicionário interno de si mesmo. O protocolo não depende do Protocolo de Miniabas, mas pode se ligar a ele por um módulo (M-MIN).
- **Palavras normativas:** DEVE e NÃO DEVE indicam obrigação. DEVERIA e NÃO DEVERIA indicam recomendação forte, que só se ignora com motivo. PODE indica liberdade explícita. Correspondem a MUST, MUST NOT, SHOULD, SHOULD NOT e MAY da RFC 2119.
- **Normativo e informativo:** só as frases com palavras normativas obrigam, mais a definição da seção 1. Princípios, exemplos, justificativas, notas e seções marcadas como *(informativo)* não obrigam.
- **Regra de justificação:** toda regra normativa DEVE indicar o princípio (seção 2) que a sustenta. Uma regra do Núcleo DEVE indicar também a cláusula da definição (seção 1) que ela realiza. Uma regra sem essa sustentação não entra no protocolo.

## 1. Definição

Esta definição é normativa e é a âncora de todo o Núcleo.

> Um **Dicionário** é um conjunto de entradas sobre um sistema tal que:
>
> - **D1 · Descrição:** cada entrada descreve uma coisa do sistema e se explica sozinha;
> - **D2 · Identidade:** cada entrada tem uma identidade que não muda nem se perde;
> - **D3 · Ligação:** as entradas podem se referir umas às outras, e toda referência leva a uma entrada;
> - **D4 · Completude:** tudo o que o Dicionário declara documentar tem entrada, e toda entrada ativa corresponde a algo declarado.

Cada axioma do Núcleo realiza exatamente uma cláusula (A1 → D1, A2 → D2, A3 → D3, A4 → D4). O teste de atomicidade (seção 4) pergunta se uma proposta é necessária para alguma dessas cláusulas.

## 2. O lema e os princípios

**O lema: "A essência máxima é a liberdade máxima".** Quanto menor e mais puro o que é obrigatório, mais livre é tudo o que fica fora dele. O lema vale também para o próprio protocolo: ele cresce por módulos opcionais, e nunca pelo Núcleo, a não ser que algo se prove essencial pelo teste de atomicidade.

Os princípios são valores, e não regras. Eles não contêm palavras normativas. As regras que os aplicam estão nas seções 3 a 9, e cada uma cita o princípio que a sustenta.

| Princípio | Enunciado | Onde ele vira regra |
|---|---|---|
| **P1 · Essência** | O obrigatório contém só o que é irredutível ao conceito definido na seção 1. | Os quatro axiomas (seção 3) e o teste de atomicidade (seção 4). |
| **P2 · Liberdade por omissão** | Tudo o que o protocolo não proíbe é permitido. | Campos, seções, formatos e visuais extras são sempre válidos (S4, S5, seção 9). |
| **P3 · Neutralidade** | O protocolo não impõe tecnologia, formato, idioma nem estética. | Formatos livres de id e alvo (A1, A2); a serialização de referência serve para troca, não para armazenamento (S1). |
| **P4 · Preservação** | O que uma implementação não entende continua existindo. | Campos desconhecidos atravessam leituras e gravações intactos (S4). |
| **P5 · Liberdade de quem lê** | O conhecimento documentado não fica preso a uma ferramenta. | Exportação na serialização de referência, legível e verificável sem a aplicação (S1, seção 6). |

*Nota sobre P4 (informativo):* na 0.1 este princípio se chamava "Tolerância". O nome mudou para não ser confundido com a lei de Postel ("seja liberal no que aceita"). P4 não manda aceitar dados malformados. Manda apenas não destruir dados bem formados que a implementação desconhece.

## 3. O Núcleo atômico

O Núcleo tem quatro axiomas. Um dicionário que cumpre os quatro é conforme ao protocolo, mesmo sem nenhum módulo. "Atômico" quer dizer duas coisas ao mesmo tempo: nada falta (cada axioma realiza uma cláusula da definição, e tirar qualquer um deixa a definição sem cumprimento) e nada sobra (nenhum outro requisito é necessário para a definição se cumprir).

### A1 · Entrada

O Dicionário é um conjunto de entradas. Cada entrada DEVE ter quatro campos, todos textos não vazios:

- **`id`**: o identificador da entrada (ver A2).
- **`nome`**: como a coisa descrita é chamada.
- **`resumo`**: uma explicação da coisa. O resumo DEVERIA ser compreensível sem seguir nenhuma ligação e sem ler nenhuma outra parte da entrada: quem lê só o resumo deveria entender o que a coisa é.
- **`alvo`**: a referência à coisa descrita no sistema (arquivo, função, componente, conceito, configuração). O formato do alvo é livre, mas ele DEVE poder ser comparado com os itens do inventário (A4). É por essa comparação que se decide se a coisa existe.

*Realiza:* D1. *Sustentação:* P1, P3.

*Nota (informativo):* na 0.1 a compreensibilidade do resumo era um DEVE. Passou a DEVERIA porque nenhuma verificação automática decide se um texto é compreensível, e uma obrigação que não se verifica enfraquece as que se verificam.

### A2 · Identidade perene

- O `id` DEVE ser único dentro do Dicionário.
- O `id` NÃO DEVE mudar enquanto a entrada existir, mesmo que o nome, o alvo ou qualquer outro campo mude.
- Um `id` NÃO DEVE ser apagado nem reaproveitado para outra coisa. Quando a coisa descrita deixa de existir, a entrada DEVE ser marcada como removida e continua no Dicionário como registro. Uma entrada removida mantém os quatro campos de A1. O `alvo` guarda o último valor conhecido.
- **Identidade declarada:** decidir se a coisa descrita continua sendo a mesma (por exemplo, uma função que foi renomeada e mudou de arquivo) cabe a quem mantém o Dicionário. Nesse caso basta atualizar o `alvo`, mantendo o `id`. Uma ferramenta PODE sugerir que duas coisas são a mesma, mas NÃO DEVE trocar o `id` de uma coisa que o mantenedor declarou ser a mesma.
- **Reativação:** uma entrada removida PODE voltar a ser ativa, com o mesmo `id`, quando a mesma coisa volta a existir.
- **Sucessão:** uma entrada removida PODE indicar os seus sucessores, ou seja, as entradas que a substituem: um, em caso de fusão ou troca; vários, em caso de divisão. Uma entrada ativa NÃO DEVE indicar sucessores.
- **Formato:** o formato do `id` é livre. Ele DEVERIA ser opaco, sem significado embutido: um id como `DIC-FUN-0042` deixa de ser verdadeiro se a coisa deixar de ser uma função. Ele DEVERIA ter aleatoriedade suficiente para que pessoas e ferramentas criem entradas ao mesmo tempo sem colisão, por exemplo 10 caracteres aleatórios em base 32 (50 bits), um ULID ou um UUID.
- **Caracteres reservados:** um `id` NÃO DEVE conter `[`, `]`, `|`, `:`, `\` nem espaço em branco. Esses caracteres são usados pela sintaxe de ligação (S2) e pela federação (M-FED).

*Realiza:* D2. *Sustentação:* P1, P5. Sem identidade perene, nenhuma ligação sobrevive ao tempo.

### A3 · Ligação

- Uma entrada PODE referenciar outras entradas pelo `id`, no `resumo` e em qualquer campo de texto definido por um módulo adotado.
- Toda referência DEVE resolver para uma entrada do Dicionário, ativa ou removida. O mesmo vale para os sucessores declarados em A2.
- Uma referência a uma entrada removida é permitida, mas DEVERIA ser sinalizada a quem lê, junto com os sucessores, se houver.
- Uma referência a outro dicionário (`[[prefixo:id]]`) só é válida com o módulo M-FED. Sem M-FED, ela não resolve, pois `:` não pode fazer parte de um `id`.

*Realiza:* D3. *Sustentação:* P1. É a ligação que transforma uma lista de definições em uma rede navegável, no estilo da Wikipédia.

### A4 · Completude

- O Dicionário DEVE declarar o seu **universo**: uma descrição e um **inventário**, que é a lista de alvos que ele se compromete a documentar. Como o inventário é produzido (lista manual, script que varre o código, outra fonte) é livre.
- No momento da verificação, o inventário DEVE ser uma lista concreta e finita de alvos.
- Todo item do inventário DEVE ser o alvo de pelo menos uma entrada ativa.
- Toda entrada ativa DEVE ter um alvo presente no inventário. Quando o alvo de uma entrada sai do inventário, a entrada DEVE ser marcada como removida ou, se a mesma coisa só mudou de lugar, ter o `alvo` atualizado (A2).
- **Comparação:** alvos e itens do inventário são comparados como textos idênticos, depois de aplicadas as normalizações que o universo declarar. Sem declaração, nenhuma normalização é aplicada. As normalizações definidas pelo protocolo são `minusculas` (letras em minúsculas) e `barras` (`\` vira `/`). Extensões PODEM definir outras, com nome qualificado (S5).
- **Completude relativa:** o Núcleo garante a completude em relação ao inventário, e não em relação ao sistema. A fidelidade do inventário ao sistema é responsabilidade de quem o produz. Um inventário gerado automaticamente a partir do sistema (módulo M-COD) é a forma recomendada de fechar essa distância.

*Realiza:* D4. *Sustentação:* P1, P2. Quem adota escolhe livremente o tamanho do universo (só a interface pública, ou cada variável). A essência é que, dentro do universo declarado, nada fica sem entrada.

## 4. O teste de atomicidade

Uma proposta só entra no Núcleo se passar nas duas perguntas:

1. **A proposta é necessária para cumprir alguma das cláusulas D1 a D4 da definição?** Se não for, ela vira módulo opcional.
2. **Ela pode ser expressa como combinação dos axiomas que já existem?** Se puder, ela não é um axioma novo. No máximo é um esclarecimento dentro de um axioma existente.

Mudar a própria definição (seção 1) é uma mudança de Núcleo e segue as mesmas regras de governança.

*Aplicações (informativo):* a página padrão, as categorias, os índices, o histórico, os fluxogramas, a navegação, as traduções e a federação falham na primeira pergunta. Por isso são módulos. A reativação e a sucessão (A2) passaram como esclarecimentos de D2, e não como axiomas novos. Além disso, são liberdades (PODE) e não impõem nada a quem não as usa.

## 5. Modelo de dados e serialização de referência

**S1 · Formato.** A serialização de referência é JSON, definida pelo esquema [`dicionario.schema.json`](dicionario.schema.json). Ela existe para troca e verificação, e não obriga ninguém a guardar os dados assim (P3). Uma implementação DEVERIA conseguir exportar o Dicionário nessa serialização, para que ele possa ser lido e verificado sem a aplicação (P5).

Um dicionário mínimo e conforme ao Núcleo tem esta forma:

```json
{
  "protocolo": "dicionario/0.2",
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

Campos do documento:

| Campo | Obrigatório | Significado |
|---|---|---|
| `protocolo` | sim | Versão do protocolo, no formato `dicionario/0.2`. |
| `universo.descricao` | sim | O que o Dicionário se compromete a documentar, em palavras. |
| `universo.inventario` | sim | A lista concreta de alvos (A4). |
| `universo.normalizacao` | não | Lista de normalizações aplicadas na comparação (A4). Ausente: nenhuma. |
| `universo.fonte` | não | `manual` ou `gerado`. Informa a quem lê de onde vem o inventário. |
| `conformidade` | não | O que a implementação declara cumprir (S7). Ausente: só o Núcleo. |
| `entradas` | sim | A lista de entradas. |

Campos da entrada: `id`, `nome`, `resumo`, `alvo` (obrigatórios, A1); `removida` (S3); `sucessores` (lista de ids, A2).

**S2 · Ligações.** Ligações são escritas no texto como `[[id]]` ou `[[id|texto exibido]]`. O texto exibido NÃO DEVE conter `]]`. Para escrever `[[` literalmente, sem criar ligação, escreve-se `\[[`. Uma implementação PODE usar outra sintaxe internamente, mas DEVE convertê-la para esta ao exportar. *Sustentação:* P5.

**S3 · Estado.** Uma entrada removida recebe `"removida": true`. A ausência do campo, ou `false`, quer dizer ativa. `sucessores` só aparece em entradas removidas. *Sustentação:* P1.

**S4 · Preservação.** Campos desconhecidos, em qualquer nível do documento, DEVEM ser preservados com seus valores ao ler e regravar. A ordem das entradas e dos campos PODE mudar. É isso que permite que módulos e extensões convivam sem acordo prévio. *Sustentação:* P4, P2.

**S5 · Nomes de campos.** Os nomes de campos definidos pelo protocolo e pelos módulos oficiais nunca contêm `/`. Campos de extensão DEVERIAM ter nome qualificado no formato `dono/campo` (por exemplo, `brazilianfood/revisor`), em que `dono` identifica quem definiu o campo. Assim uma extensão nunca colide com um nome futuro do protocolo nem com a extensão de outra pessoa. *Sustentação:* P2.

**S6 · Inventário.** O `inventario` PODE ser uma lista fixa ou ser gerado na hora da verificação. O que importa é que, no momento da verificação, ele seja uma lista concreta (A4). *Sustentação:* P3.

**S7 · Conformidade declarada.** Quem adota módulos DEVERIA declará-los no próprio documento, para que o verificador saiba o que conferir:

```json
"conformidade": { "perfil": "Vivo", "modulos": ["M-PAG/0.2", "M-CAT/0.2", "M-IDX/0.2", "M-HIS/0.2", "M-COD/0.2"] }
```

`modulos` lista códigos com versão. `perfil` é opcional e apenas informativo: quando presente, DEVERIA coincidir com os módulos listados. *Sustentação:* P5.

## 6. Verificação de conformidade do Núcleo

Um dicionário é conforme ao Núcleo quando passa nas sete verificações abaixo. Todas são automatizáveis e dependem só do documento e da linha de base, e não do sistema descrito (P5). Recomenda-se rodá-las a cada alteração do sistema, para que a completude seja garantida pela máquina e não pela disciplina de cada pessoa.

**Linha de base.** É o último estado do Dicionário que passou na verificação. O verificador DEVE guardá-la para poder aplicar V3. Na primeira verificação não há linha de base, e V3 passa sem comparação.

| Verificação | Axioma | Falha quando |
|---|---|---|
| **V1 · Estrutura** | A1, A2 | Alguma entrada não tem `id`, `nome`, `resumo` ou `alvo`, tem algum deles vazio ou fora do tipo texto, ou uma entrada ativa indica sucessores. |
| **V2 · Identificadores** | A2 | Dois registros usam o mesmo `id`, ou um `id` contém caractere reservado. |
| **V3 · Perenidade** | A2 | Um `id` presente na linha de base sumiu. |
| **V4 · Resolução** | A3 | Uma ligação ou um sucessor aponta para um `id` que não existe, ou uma ligação com prefixo aparece sem o módulo M-FED. |
| **V5 · Cobertura** | A4 | Um item do inventário não é alvo de nenhuma entrada ativa. |
| **V6 · Órfãos** | A4 | Uma entrada ativa tem um alvo que não está no inventário. |
| **V7 · Inventário concreto** | A4 | No momento da verificação, o inventário não existe ou não é uma lista finita de textos. |

**Resultado:**

- **Conforme:** todas as verificações passam.
- **Avisos** (não impedem a conformidade): ligação para entrada removida (com os sucessores, se houver); mais de uma entrada ativa com o mesmo alvo; módulo declarado que o verificador não sabe conferir.
- **Relatório de alteração:** a cada verificação, o verificador DEVERIA listar as entradas criadas, alteradas, removidas e reativadas em relação à linha de base. Assim a manutenção do Dicionário acompanha o sistema sem exigir nada a mais do Núcleo. *Sustentação:* P5.

*Nota (informativo):* na 0.1, V7 ("alvo verificável") dependia de consultar o sistema real. Na 0.2, a existência de um alvo é decidida pela presença no inventário (A1, A4), e V7 confere apenas que o inventário é concreto. Com isso, toda a verificação do Núcleo pode ser feita só com o arquivo exportado.

## 7. Módulos opcionais

Cada módulo acrescenta uma capacidade sem mudar o Núcleo. *Sustentação de todas as regras desta seção:* P1, P2.

- Um módulo DEVE declarar o seu código, a sua versão, os módulos de que depende e os campos que reserva.
- Um módulo DEVE depender só do Núcleo ou de módulos que ele declara.
- Um módulo NÃO DEVE mudar o significado de um campo do Núcleo nem de outro módulo.
- Dois módulos oficiais nunca reservam o mesmo campo. Um módulo não oficial DEVERIA usar nomes qualificados (S5) para os seus campos.
- Quem adota escolhe quais módulos usar. Um módulo adotado DEVE ser cumprido por inteiro.

| Módulo | Depende de | Campos reservados | O que acrescenta e regras principais |
|---|---|---|---|
| **M-PAG · Página Padrão** | Núcleo | `secoes` (entrada) | Estrutura fixa de seções em cada entrada (lista abaixo). `secoes` é um objeto de chave para texto. Uma seção só é omitida quando não se aplica. A seção `resumo` é o próprio resumo do Núcleo e não se repete em `secoes`. O texto das seções é campo de texto para A3. |
| **M-CAT · Categorias** | Núcleo | `categoria` (entrada), `taxonomia` (documento) | Cada entrada ativa tem uma categoria que existe na taxonomia declarada. A taxonomia é hierárquica: cada categoria PODE indicar uma categoria-pai. A categoria fica num campo, nunca no `id`. |
| **M-IDX · Índices** | Núcleo | nenhum | Índice alfabético e, com M-CAT, por categoria. Os índices DEVEM ser gerados a partir das entradas, nunca mantidos à mão. |
| **M-HIS · Histórico** | Núcleo | `historico` (entrada) | Cada mudança registra data, versão, tipo (`criacao`, `alteracao`, `remocao`, `reativacao`) e descrição. Uma remoção é uma mudança como qualquer outra. |
| **M-COD · Vínculo com código** | Núcleo | nenhum | O inventário DEVE ser gerado varrendo o código, e `universo.fonte` DEVE ser `gerado`. Anotações no código (por exemplo, `@dic k7f2q9w3mx`) DEVEM apontar para ids existentes, pela mesma regra de A3. Liga A4 à realidade sem trabalho manual. |
| **M-GLO · Glosas (marcador "i")** | Núcleo | `glosas` (documento) | Termos marcados no texto da aplicação apontam para um `id`, que DEVE resolver. Passar o mouse mostra o resumo; clicar abre a entrada completa. `glosas.limite_resumo` declara o tamanho máximo, em caracteres, de um resumo exibido como glosa. Resumo maior gera aviso. |
| **M-NAV · Navegação** | Núcleo | nenhum | O Dicionário como aplicação própria: busca, voltar e avançar, trilha de localização (breadcrumb). Como isso é exibido é livre. |
| **M-MIN · Ligação com Miniabas** | M-NAV | nenhum | Exibição dentro do Protocolo de Miniabas. Cada entrada abre numa miniaba. Seguir uma ligação abre outra miniaba em modo de navegação, deixando a anterior como lombada. |
| **M-FLX · Fluxogramas** | Núcleo | `diagrama` (entrada) | Diagramas em vários níveis de abstração. Cada diagrama é uma entrada, com alvo no inventário. Cada elemento do diagrama aponta para um `id` e segue a regra de resolução de A3. |
| **M-I18N · Idiomas** *(novo)* | Núcleo | `idioma` (documento), `traducoes` (entrada) | `idioma` declara o idioma principal de `nome` e `resumo` (etiqueta BCP 47, como `pt-BR`). `traducoes` é um objeto do tipo `{"en": {"nome": "...", "resumo": "..."}}`. Os textos traduzidos são campos de texto para A3. Uma tradução ausente gera aviso, e não falha. |
| **M-FED · Federação** *(novo)* | Núcleo | `federacao` (documento) | Ligações entre dicionários diferentes, no formato `[[prefixo:id]]`. `federacao` declara cada prefixo e onde está o export do outro dicionário. Um prefixo usado DEVE estar declarado. Se o outro dicionário estiver acessível e o `id` não existir nele, é falha. Se o outro dicionário não estiver acessível, é aviso. |

### Seções do M-PAG

| # | Chave | Conteúdo |
|---|---|---|
| 1 | `resumo` | O resumo do Núcleo. |
| 2 | `descricao` | O que a coisa é e para que serve, em detalhe. |
| 3 | `sintaxe` | Como se usa ou como se escreve. |
| 4 | `parametros` | Entradas, opções ou campos que ela aceita. |
| 5 | `resultado` | O que ela produz, retorna ou muda. |
| 6 | `detalhes` | Comportamento, regras internas, casos especiais. |
| 7 | `restricoes` | Limites, erros possíveis, o que não é suportado. |
| 8 | `comparacoes` | Diferenças em relação a coisas parecidas. |
| 9 | `exemplos` | Exemplos de uso. |
| 10 | `notas` | Observações que não cabem nas seções anteriores. |
| 11 | `ver_tambem` | Ligações para entradas relacionadas. |

*Nota de transição (informativo):* a 0.1 remetia as 11 seções a um documento externo (o "prompt-mestre"), que não fazia parte do protocolo. A 0.2 inclui a lista para que o protocolo se baste. Esta lista é uma proposta. Se a lista original for diferente, ela substitui esta, mantendo a regra de que cada seção tem uma chave estável.

## 8. Perfis de conformidade

Um perfil é só um nome para uma combinação comum de módulos. Os perfis não criam regras novas.

| Perfil | Módulos | Para quem |
|---|---|---|
| **Átomo** | Nenhum, só o Núcleo | Quem quer apenas a garantia de que nada fica sem definição. |
| **Referência** | M-PAG, M-CAT, M-IDX, M-HIS | Documentação formal no estilo dos manuais de referência da SAS, publicada ou impressa. |
| **Vivo** | Referência + M-COD | Projetos de software em que o Dicionário acompanha o código automaticamente. |
| **Integrado** | Vivo + M-GLO, M-NAV, M-MIN, M-FLX | Aplicações em que o Dicionário é navegável, aparece como glosa no texto do próprio sistema e é ilustrado por diagramas. |

M-I18N e M-FED não fazem parte de nenhum perfil e se somam a qualquer um.

**Forma de declarar:** no texto, "Conforme ao Protocolo do Dicionário 0.2, perfil Vivo" ou, para uma combinação própria, "Conforme ao Protocolo do Dicionário 0.2 + M-GLO, M-HIS". Nos dados, pelo campo `conformidade` (S7).

## 9. Extensões, versões e governança

O protocolo cresce de fora para dentro: primeiro como extensão livre, depois como módulo e, só em último caso, no Núcleo.

**Extensões**

- Qualquer pessoa PODE criar campos, seções, normalizações ou módulos próprios sem pedir permissão (P2).
- Campos e módulos de extensão DEVERIAM usar nomes qualificados (S5). O prefixo `x-` da 0.1 foi abandonado. A IETF também o abandonou, na RFC 6648, porque extensões que dão certo ficam presas ao prefixo para sempre.
- Uma extensão muito usada PODE ser proposta como módulo oficial.

**Versões (versionamento semântico do protocolo)**

- **Versão maior** (1.0 → 2.0): qualquer mudança no Núcleo ou na definição. Deve ser rara.
- **Versão menor** (1.0 → 1.1): módulo novo ou regra nova dentro de um módulo, sem quebrar quem já cumpria.
- **Correção** (1.0.0 → 1.0.1): texto mais claro, sem mudar nenhuma regra.
- Antes da 1.0, qualquer versão menor pode mudar o Núcleo.
- Módulos têm versão própria, para poderem evoluir sem mexer no resto.

**Governança**

1. Mudanças entram por propostas numeradas e públicas.
2. Toda proposta para o Núcleo DEVE passar pelo teste de atomicidade, dizer qual cláusula da definição ela realiza e qual princípio a sustenta.
3. Toda versão publicada DEVE vir com o esquema da serialização, o conjunto de verificações atualizado e uma implementação de referência que passa nele. Na 0.2, são os três anexos desta pasta.
4. O próprio protocolo DEVERIA ser documentado como um dicionário conforme ao perfil Referência. Cada axioma, princípio e módulo é uma entrada com id perene.

## 10. Mudanças em relação à 0.1 *(informativo)*

| Tema | 0.1 | 0.2 |
|---|---|---|
| Âncora do Núcleo | Frase de abertura, sem força normativa | Definição normativa D1–D4; cada axioma realiza uma cláusula |
| Princípios | Misturavam valores e regras (P4 tinha DEVE) | Só valores; as obrigações foram para as regras |
| P4 | "Tolerância" | "Preservação", com nota sobre a lei de Postel |
| Resumo autoexplicativo | DEVE (não verificável) | DEVERIA |
| Identidade da coisa | Não definida | Declarada pelo mantenedor |
| Fusão, divisão, volta | Só "removida" | `sucessores` e reativação |
| Formato do id | Livre | Livre, com caracteres reservados e recomendação de entropia |
| Existência do alvo | Consultava o sistema (V7) | Presença no inventário; V7 confere só o inventário |
| Comparação alvo × inventário | Não definida | Texto idêntico após normalizações declaradas |
| V3 | "Versão anterior", sem dizer onde ela fica | Linha de base guardada pelo verificador |
| Aviso de resumo longo | No Núcleo, sem limite | No M-GLO, com limite declarado |
| Declaração de conformidade | Só em texto | Também nos dados (`conformidade`) |
| Esquema e verificador | Não havia | Anexos desta versão |
| Extensões | Prefixo `x-` | Nome qualificado `dono/campo` |
| Módulos | Sem regras de dependência e conflito | Declaram dependências e campos reservados |
| M-PAG | Remetia ao prompt-mestre | Lista de 11 seções incluída |
| Novos módulos | — | M-I18N (idiomas) e M-FED (federação) |

A justificativa de cada mudança está em [`../../estudo/03-da-0.1-para-a-0.2.md`](../../estudo/03-da-0.1-para-a-0.2.md).
