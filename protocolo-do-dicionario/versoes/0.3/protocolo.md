# Protocolo do Dicionário · versão 0.3

> O Protocolo do Dicionário define o mínimo indivisível para que um sistema documente a si mesmo por completo: entradas com identidade estável, ligadas entre si, cobrindo tudo o que o sistema declara existir. Todo o resto é livre.

**Anexos desta versão:** [`dicionario.schema.json`](dicionario.schema.json) (esquema da serialização de referência) · [`exemplo.json`](exemplo.json) (dicionário conforme) · [`verificar.py`](verificar.py) (verificador de referência).

**De onde vem:** a 0.3 incorpora a revisão da 0.2 feita por § Relator ([`estudo/04`](../../estudo/04-revisao-da-0.2.md), issues #1 a #5). O que mudou está na [seção 13](#13-mudanças-em-relação-à-02-informativo), e as justificativas em [`estudo/05`](../../estudo/05-da-0.2-para-a-0.3.md).

---

## 0. Status e convenções

- **Versão:** 0.3, rascunho para discussão. Sucede a 0.2. Enquanto o protocolo estiver em 0.x, qualquer parte pode mudar, inclusive o Núcleo.
- **Escopo:** qualquer sistema (software, produto, organização) que queira um dicionário interno de si mesmo. O protocolo não depende do Protocolo de Miniabas, mas pode se ligar a ele por um módulo (M-MIN).
- **Palavras normativas:** DEVE e NÃO DEVE indicam obrigação. DEVERIA e NÃO DEVERIA indicam recomendação forte, que só se ignora com motivo. PODE indica liberdade explícita. Correspondem a MUST, MUST NOT, SHOULD, SHOULD NOT e MAY da RFC 2119.
- **Normativo e informativo:** só as frases com palavras normativas obrigam, mais a definição da seção 1. Princípios, exemplos, justificativas, notas e seções marcadas como *(informativo)* não obrigam.
- **Regra de justificação:** toda regra normativa DEVE indicar o princípio (seção 2) que a sustenta. Uma regra do Núcleo DEVE indicar também a cláusula da definição (seção 1) que ela realiza. Uma regra sem essa sustentação não entra no protocolo.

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
| **P2 · Liberdade por omissão** | Tudo o que o protocolo não proíbe é permitido. | Campos, seções, formatos e visuais extras são sempre válidos (S4, S5, seção 11). |
| **P3 · Neutralidade** | O protocolo não impõe tecnologia, formato, idioma nem estética. | Formatos livres de `id` e `alvo` (A1, A2); restrições de sintaxe só na serialização (S2). |
| **P4 · Preservação** | O que uma implementação não entende continua existindo. | Campos desconhecidos atravessam leituras e gravações intactos (I3). |
| **P5 · Liberdade de quem lê** | O conhecimento documentado não fica preso a uma ferramenta. | Exportação na serialização de referência (I1) e verificação refazível por qualquer pessoa (seção 8). |

*Nota sobre P4 (informativo):* P4 não é a lei de Postel ("seja liberal no que aceita"). Ele não manda aceitar dados malformados nem corrigi-los em silêncio. Manda apenas não destruir dados bem formados que a implementação desconhece.

## 3. Classes de conformidade

O protocolo obriga três tipos de coisa diferentes, e cada um tem as suas regras:

| Classe | O que é | Regras que deve cumprir |
|---|---|---|
| **Documento** | Um Dicionário, em qualquer forma de armazenamento. | O Núcleo (seção 4) e, na serialização de referência, a seção 6. Mais os módulos que declarar. |
| **Implementação** | Uma ferramenta que cria, edita, gera ou exporta Dicionários. | A seção 7. |
| **Verificador** | Uma ferramenta que confere se um Documento é conforme. | A seção 8. |

Um documento que cumpre os quatro axiomas é conforme ao Núcleo, sem depender de nenhuma ferramenta. Uma ferramenta é conforme à sua classe quando cumpre as regras dela. Uma mesma ferramenta PODE pertencer a mais de uma classe. *Sustentação:* P1, P5.

## 4. O Núcleo atômico

Os quatro axiomas falam só do Documento. "Atômico" quer dizer duas coisas ao mesmo tempo: nada falta (cada axioma realiza uma cláusula da definição) e nada sobra (nenhum outro requisito é necessário para a definição se cumprir).

### A1 · Entrada

Cada entrada DEVE ter quatro campos, todos textos não vazios:

- **`id`**: o identificador da entrada (ver A2).
- **`nome`**: como a coisa descrita é chamada.
- **`resumo`**: uma explicação da coisa. O resumo DEVERIA ser compreensível sem seguir nenhuma ligação: quem lê só o resumo deveria entender o que a coisa é.
- **`alvo`**: a referência à coisa descrita no sistema (arquivo, função, componente, conceito, configuração). O formato é livre, mas o alvo DEVE poder ser comparado com os itens do inventário (A4). É por essa comparação que se decide se a coisa existe.

*Realiza:* D1. *Sustentação:* P1, P3.

### A2 · Identidade perene

- O `id` DEVE ser único dentro do Dicionário.
- O `id` NÃO DEVE mudar enquanto a entrada existir, mesmo que o nome, o alvo ou qualquer outro campo mude.
- Um `id` NÃO DEVE ser apagado nem reaproveitado para outra coisa: quando a coisa descrita deixa de existir, a entrada é marcada como removida e continua no Dicionário como registro, com os quatro campos de A1.
- Uma entrada removida PODE voltar a ser ativa, com o mesmo `id`, quando a mesma coisa volta a existir.
- O `id` DEVERIA ser opaco, sem significado embutido: um id como `DIC-FUN-0042` deixa de ser verdadeiro se a coisa deixar de ser uma função.

*Realiza:* D2. *Sustentação:* P1, P5. Sem identidade perene, nenhuma ligação sobrevive ao tempo.

*Notas (informativo):*
- **Quem decide a identidade.** Se a coisa descrita continua sendo a mesma (por exemplo, uma função renomeada que mudou de arquivo) é uma decisão de quem mantém o Dicionário. Nesse caso basta atualizar o `alvo` e manter o `id`. A regra para ferramentas está em I4.
- **Criação em paralelo.** Para que pessoas e ferramentas criem entradas ao mesmo tempo sem colisão, convém usar ids com aleatoriedade suficiente: por exemplo, 10 caracteres aleatórios em base 32 (50 bits), um ULID ou um UUID.
- **Fusão e divisão** são tratadas pelo módulo M-SUC.

### A3 · Ligação

- Uma entrada PODE referenciar outras entradas pelo `id`, no `resumo` e nos campos de texto dos módulos que o documento declara (S7).
- Toda referência DEVE resolver para uma entrada do Dicionário, ativa ou removida.
- Uma referência a uma entrada removida DEVERIA ser sinalizada a quem lê.

*Realiza:* D3. *Sustentação:* P1. É a ligação que transforma uma lista de definições em uma rede navegável, no estilo da Wikipédia.

### A4 · Completude

- O Dicionário DEVE declarar o seu **universo**: uma descrição e um **inventário**, que é a lista concreta e finita de alvos que ele se compromete a documentar. Como o inventário é produzido é livre.
- Todo item do inventário DEVE ser o alvo de pelo menos uma entrada ativa.
- Toda entrada ativa DEVE ter um alvo presente no inventário. Quando o alvo de uma entrada sai do inventário, a entrada é marcada como removida ou, se a mesma coisa só mudou de lugar, tem o `alvo` atualizado.
- **Comparação:** alvos e itens do inventário são comparados como textos idênticos, depois de aplicadas as normalizações que o universo declarar. Sem declaração, nenhuma normalização é aplicada. As normalizações definidas pelo protocolo são `minusculas` (letras em minúsculas) e `barras` (`\` vira `/`). Extensões PODEM definir outras, com nome qualificado (S5).

*Realiza:* D4. *Sustentação:* P1, P2.

*Nota (informativo):* o Núcleo garante a completude em relação ao inventário, e não em relação ao sistema. A fidelidade do inventário ao sistema é responsabilidade de quem o produz. Um inventário gerado a partir do sistema (M-COD) é a forma recomendada de fechar essa distância.

## 5. O teste de atomicidade

Uma proposta só entra no Núcleo se passar nas duas perguntas:

1. **A proposta é necessária para cumprir alguma das cláusulas D1 a D4?** Se não for, ela vira módulo opcional, ou regra de uma classe de conformidade.
2. **Ela pode ser expressa como combinação dos axiomas que já existem?** Se puder, não é um axioma novo. No máximo é um esclarecimento dentro de um axioma existente.

Mudar a definição (seção 1) é uma mudança de Núcleo e segue as mesmas regras.

*Aplicações (informativo):* página padrão, categorias, índices, histórico, fluxogramas, navegação, idiomas, federação e sucessão falham na primeira pergunta, e por isso são módulos. Os caracteres reservados do `id` também falham (D2 se cumpre com qualquer alfabeto), e por isso ficam na serialização (S2). A reativação passa como esclarecimento de D2: sem ela, não se sabe se "não reaproveitar o `id`" proíbe a mesma coisa de voltar.

## 6. Serialização de referência

Estas regras valem para o Documento quando ele está na serialização de referência.

**S1 · Formato.** A serialização de referência é JSON, definida pelo esquema [`dicionario.schema.json`](dicionario.schema.json). Ela existe para troca e verificação, e não obriga ninguém a guardar os dados assim. *Sustentação:* P3, P5.

```json
{
  "protocolo": "dicionario/0.3",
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
| `protocolo` | sim | Versão do protocolo, no formato `dicionario/0.3`. |
| `universo.descricao` | sim | O que o Dicionário se compromete a documentar, em palavras. |
| `universo.inventario` | sim | A lista concreta de alvos (A4). |
| `universo.normalizacao` | não | Lista de normalizações aplicadas na comparação (A4). |
| `universo.fonte` | não | `manual` ou `gerado`. Informa de onde vem o inventário. |
| `conformidade` | não | Módulos e perfil que o documento declara (S7). |
| `entradas` | sim | A lista de entradas. Cada uma tem `id`, `nome`, `resumo`, `alvo` e, se removida, `removida` (S3). |

**S2 · Ligações e ids.** Ligações são escritas no texto como `[[id]]` ou `[[id|texto exibido]]`, sem espaços dentro dos colchetes além dos que fazem parte do texto exibido. O texto exibido NÃO DEVE conter `]]`. Para escrever `[[` literalmente, sem criar ligação, escreve-se `\[[`. Como a sintaxe precisa deles, um `id` NÃO DEVE conter `[`, `]`, `|`, `:`, `\` nem espaço em branco na serialização de referência. *Sustentação:* P3, P5.

**S3 · Estado.** Uma entrada removida recebe `"removida": true`. A ausência do campo, ou `false`, quer dizer ativa. *Sustentação:* P1.

**S4 · Campos livres.** Um documento PODE ter campos que o protocolo não define, em qualquer nível. *Sustentação:* P2.

**S5 · Nomes de campos.** Os nomes de campos definidos pelo protocolo e pelos módulos oficiais nunca contêm `/`. Campos de extensão DEVERIAM ter nome qualificado no formato `dono/campo` (por exemplo, `brazilianfood/revisor`). *Sustentação:* P2.

**S6 · Inventário.** O `inventario` PODE ser uma lista fixa ou ser gerado na hora da verificação. O que importa é que, no momento da verificação, ele seja uma lista concreta. *Sustentação:* P3.

**S7 · Conformidade declarada.** Um documento que adota módulos DEVE declará-los em `conformidade.modulos`, cada um como `CÓDIGO/versão` (por exemplo, `M-CAT/0.3`). É essa lista que diz ao verificador quais regras e quais campos de texto conferir. `conformidade.perfil` é opcional e livre (S4 e seção 10), e apenas informativo. *Sustentação:* P5.

```json
"conformidade": { "perfil": "Vivo", "modulos": ["M-PAG/0.3", "M-CAT/0.3", "M-IDX/0.3", "M-HIS/0.3", "M-COD/0.3"] }
```

## 7. Regras para implementações

Uma ferramenta que cria, edita, gera ou exporta Dicionários:

- **I1 · Exportação.** DEVERIA conseguir exportar o Dicionário na serialização de referência, para que ele possa ser lido e verificado sem a ferramenta. *Sustentação:* P5.
- **I2 · Sintaxe de ligação.** PODE usar outra sintaxe de ligação internamente, mas DEVE convertê-la para a de S2 ao exportar. *Sustentação:* P3, P5.
- **I3 · Preservação.** DEVE preservar, com seus valores, os campos que não entende, ao ler e regravar. A ordem das entradas e dos campos PODE mudar. *Sustentação:* P4.
- **I4 · Identidade.** PODE sugerir que duas coisas são a mesma, mas NÃO DEVE trocar o `id` de uma coisa que o mantenedor declarou ser a mesma. *Sustentação:* P1, P5.

## 8. Verificação

### Linha de base

A V3 compara dois estados do Dicionário: o atual e a **linha de base**, que é o último estado conforme. A linha de base DEVERIA ser o último export publicado do Dicionário (por exemplo, versionado no git junto com o sistema), e não um estado guardado só pela ferramenta. Assim qualquer pessoa pode refazer a V3. *Sustentação:* P5.

### As sete verificações

| Verificação | Axioma | Falha quando |
|---|---|---|
| **V1 · Estrutura** | A1 | O documento não tem a forma de S1, alguma entrada não tem `id`, `nome`, `resumo` ou `alvo`, tem algum deles vazio ou fora do tipo texto, ou `conformidade` não tem a forma de S7. |
| **V2 · Identificadores** | A2, S2 | Dois registros usam o mesmo `id`, ou um `id` contém caractere reservado. |
| **V3 · Perenidade** | A2 | Um `id` presente na linha de base sumiu. |
| **V4 · Resolução** | A3 | Uma ligação aponta para um `id` que não existe, está malformada, ou tem prefixo sem o módulo M-FED. |
| **V5 · Cobertura** | A4 | Um item do inventário não é alvo de nenhuma entrada ativa. |
| **V6 · Órfãos** | A4 | Uma entrada ativa tem um alvo que não está no inventário. |
| **V7 · Universo** | A4 | O universo, o inventário ou as normalizações não existem ou não têm a forma de S1. |

Os módulos declarados acrescentam as suas próprias verificações (seção 9).

### Regras para verificadores

- **VF1 · Núcleo.** Um verificador DEVE executar V1 a V7.
- **VF2 · Módulos.** Um verificador DEVERIA conferir os módulos declarados que conhece, e DEVE avisar sobre os que não confere. Ele DEVE procurar ligações só no `resumo` e nos campos de texto dos módulos declarados.
- **VF3 · Linha de base explícita.** A falta de linha de base DEVE ser explícita. Na primeira verificação, quem verifica declara que é a primeira. Se uma linha de base foi indicada e não pode ser lida, o resultado é um erro do verificador, e não "conforme".
- **VF4 · Erros próprios.** Um erro do verificador (arquivo ilegível, falha interna) DEVE ser informado como erro, e nunca como "não conforme". Na linha de comando, a convenção é: 0 conforme, 1 não conforme, 2 erro.
- **VF5 · Sem correção silenciosa.** Um verificador NÃO DEVE corrigir o documento para fazê-lo passar, por exemplo aparando espaços de um `id` dentro de uma ligação.

*Sustentação:* P5 (VF1 a VF4); P4 (VF5).

### Resultado

- **Conforme:** todas as verificações passam.
- **Avisos** (não impedem a conformidade): ligação para entrada removida; mais de uma entrada ativa com o mesmo alvo; módulo declarado que o verificador não confere; V3 não executada.
- **Cobertura:** o verificador DEVERIA informar a cobertura do inventário, que é o número de itens com entrada ativa dividido pelo total de itens. *Sustentação:* P5.
- **Relatório de alteração:** o verificador DEVERIA listar as entradas criadas, alteradas, removidas e reativadas em relação à linha de base. *Sustentação:* P5.

## 9. Módulos opcionais

Cada módulo acrescenta uma capacidade sem mudar o Núcleo. *Sustentação de todas as regras desta seção:* P1, P2.

- Um módulo DEVE declarar o seu código, a sua versão, os módulos de que depende e os campos que reserva.
- Um módulo DEVE depender só do Núcleo ou de módulos que ele declara.
- Um módulo NÃO DEVE mudar o significado de um campo do Núcleo nem de outro módulo, nem acrescentar restrições ao Núcleo.
- Dois módulos oficiais nunca reservam o mesmo campo. Um módulo não oficial DEVERIA usar nomes qualificados (S5).
- Quem adota escolhe quais módulos usar. Um módulo adotado DEVE ser cumprido por inteiro.

| Módulo | Depende de | Campos reservados | O que acrescenta e regras principais |
|---|---|---|---|
| **M-PAG · Página Padrão** | Núcleo | `secoes` (entrada) | Página de 11 seções em ordem fixa (lista abaixo). `secoes` é um objeto de chave para texto, com só as 7 chaves próprias do módulo. As outras seções são montadas a partir de campos que já existem. Uma seção só é omitida quando não se aplica. |
| **M-CAT · Categorias** | Núcleo | `categoria` (entrada), `taxonomia` (documento) | Cada entrada ativa tem uma categoria que existe na taxonomia declarada. A taxonomia é hierárquica: cada categoria PODE indicar uma categoria-pai. A categoria fica num campo, nunca no `id`. |
| **M-IDX · Índices** | Núcleo | nenhum | Índice alfabético e, com M-CAT, por categoria. Os índices DEVEM ser gerados a partir das entradas, nunca mantidos à mão. |
| **M-HIS · Histórico** | Núcleo | `historico` (entrada) | Cada mudança registra data, versão, tipo (`criacao`, `alteracao`, `remocao`, `reativacao`) e descrição. Uma remoção é uma mudança como qualquer outra. A descrição é campo de texto para A3. |
| **M-SUC · Sucessão** *(novo)* | Núcleo | `sucessores` (entrada) | Uma entrada removida PODE indicar as entradas que a substituem: uma, em fusão ou troca; várias, em divisão. `sucessores` é uma lista não vazia de ids. Só entradas removidas têm sucessores. Cada sucessor DEVE resolver (A3) e NÃO DEVE ser a própria entrada. Ligações para uma entrada removida são sinalizadas junto com os sucessores. |
| **M-COD · Vínculo com código** | Núcleo | nenhum | O inventário DEVE ser gerado varrendo o código, e `universo.fonte` DEVE ser `gerado`. Anotações no código (por exemplo, `@dic k7f2q9w3mx`) DEVEM apontar para ids existentes. |
| **M-GLO · Glosas (marcador "i")** | Núcleo | `glosas` (documento) | Termos marcados no texto da aplicação apontam para um `id`, que DEVE resolver. Passar o mouse mostra o resumo; clicar abre a entrada. `glosas.limite_resumo` declara o tamanho máximo, em caracteres, de um resumo exibido como glosa. Resumo maior gera aviso. |
| **M-NAV · Navegação** | Núcleo | nenhum | O Dicionário como aplicação própria: busca, voltar e avançar, trilha de localização. Como isso é exibido é livre. |
| **M-MIN · Ligação com Miniabas** | M-NAV | nenhum | Cada entrada abre numa miniaba. Seguir uma ligação abre outra miniaba em modo de navegação, deixando a anterior como lombada. |
| **M-FLX · Fluxogramas** | Núcleo | `diagrama` (entrada) | Diagramas em vários níveis de abstração. Cada diagrama é uma entrada, com alvo no inventário. Cada elemento aponta para um `id` e segue a regra de resolução de A3. |
| **M-I18N · Idiomas** | Núcleo | `idioma` (documento), `traducoes` (entrada) | `idioma` declara o idioma principal (etiqueta BCP 47, como `pt-BR`). `traducoes` é um objeto do tipo `{"en": {"nome": "...", "resumo": "..."}}`, e os textos traduzidos são campos de texto para A3. Tradução ausente gera aviso. |
| **M-FED · Federação** | Núcleo | `federacao` (documento) | Ligações entre dicionários, no formato `[[prefixo:id]]`. Cada prefixo usado DEVE estar declarado em `federacao`, com o local do export do outro dicionário. Se o outro dicionário estiver acessível e o `id` não existir nele, é falha; se não estiver acessível, é aviso. |

### Seções do M-PAG

A ordem e os nomes são os da seção D.4 do prompt-mestre v2.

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

Sem M-CAT, a categoria não aparece na seção 1. Sem M-HIS, a seção 11 não se aplica. Os textos de `secoes` são campos de texto para A3.

## 10. Perfis e declaração de conformidade

Um perfil é só um nome para uma combinação comum de módulos. Os perfis não criam regras novas.

| Perfil | Módulos | Para quem |
|---|---|---|
| **Átomo** | Nenhum, só o Núcleo | Quem quer apenas a garantia de que nada fica sem definição. |
| **Referência** | M-PAG, M-CAT, M-IDX, M-HIS | Documentação formal no estilo dos manuais de referência da SAS, publicada ou impressa. |
| **Vivo** | Referência + M-COD | Projetos de software em que o Dicionário acompanha o código automaticamente. |
| **Integrado** | Vivo + M-GLO, M-NAV, M-MIN, M-FLX | Aplicações em que o Dicionário é navegável, aparece como glosa no texto do próprio sistema e é ilustrado por diagramas. |

M-SUC, M-I18N e M-FED não fazem parte de nenhum perfil e se somam a qualquer um.

**Forma de declarar:** "Conforme ao Protocolo do Dicionário 0.3, perfil Vivo" ou, para uma combinação própria, "Conforme ao Protocolo do Dicionário 0.3 + M-GLO, M-HIS". Nos dados, por `conformidade` (S7).

**Em adoção.** Um projeto que ainda não cobre todo o inventário não é conforme, mas PODE declarar o progresso assim: "Em adoção ao Protocolo do Dicionário 0.3, cobertura de 62%", usando a cobertura calculada pelo verificador (seção 8). Essa declaração NÃO DEVE ser usada se alguma verificação além de V5 falhar. *Sustentação:* P2, P5.

## 11. Extensões, versões e governança

O protocolo cresce de fora para dentro: primeiro como extensão livre, depois como módulo e, só em último caso, no Núcleo.

**Extensões**

- Qualquer pessoa PODE criar campos, seções, normalizações ou módulos próprios sem pedir permissão (P2).
- Campos e módulos de extensão DEVERIAM usar nomes qualificados (S5).
- Uma extensão muito usada PODE ser proposta como módulo oficial.

**Versões**

- **Versão maior** (1.0 → 2.0): qualquer mudança no Núcleo ou na definição. Deve ser rara.
- **Versão menor** (1.0 → 1.1): módulo novo ou regra nova dentro de um módulo ou de uma classe, sem quebrar quem já cumpria.
- **Correção** (1.0.0 → 1.0.1): texto mais claro, sem mudar nenhuma regra.
- Antes da 1.0, qualquer versão menor pode mudar o Núcleo.
- Módulos têm versão própria.

**Governança**

1. Mudanças entram por propostas numeradas e públicas (issues com o título `Proposta NNN: <assunto>`).
2. Toda proposta para o Núcleo DEVE passar pelo teste de atomicidade, dizer qual cláusula da definição ela realiza e qual princípio a sustenta.
3. Toda versão publicada DEVE vir com o esquema da serialização, o conjunto de verificações atualizado e uma implementação de referência que passa nele.
4. Uma versão publicada não é editada. Correções vão para uma versão nova (P5).
5. O próprio protocolo DEVERIA ser documentado como um dicionário conforme ao perfil Referência.

## 12. Questões em aberto *(informativo)*

Herdadas da 0.1 e ainda sem decisão:

- **Nome próprio** para o protocolo, que ajude na adoção e na busca.
- **O lema no texto exibido:** se toda implementação conforme deve exibir o lema.
- **Idioma das chaves** da serialização: português (`resumo`, `alvo`) ou inglês, com traduções oficiais do texto.
- **Licença:** por exemplo, CC-BY para o texto e MIT para a implementação de referência.
- **Protocolo de Miniabas** escrito na mesma estrutura, para encaixar pelo M-MIN.

Novas:

- **Autodocumentação:** o protocolo ainda não é ele mesmo um dicionário conforme (governança, item 5).
- **Normalização Unicode** (NFC) como normalização definida pelo protocolo.
- **Esquemas dos módulos:** o esquema anexo cobre só o Núcleo.

## 13. Mudanças em relação à 0.2 *(informativo)*

| Tema | 0.2 | 0.3 | Origem |
|---|---|---|---|
| Tamanho do Núcleo | 24 palavras normativas em A1–A4 (a 0.1 tinha 14) | 15 | #1 |
| D1 | "se explica sozinha" (mais que A1) | "nomeia e descreve" | #1 |
| Caracteres reservados do `id` | Em A2 | Em S2 (serialização) | #1 |
| Sucessão | Em A2 | Módulo M-SUC | #1 |
| Destinatários das regras | Misturados no Núcleo | Classes de conformidade: documento, implementação, verificador | #2 |
| Linha de base | Guardada pelo verificador | Último export publicado; ausência explícita; leitura impossível é erro | #3 |
| M-PAG | Lista proposta, 11 chaves | Lista original da D.4; 7 chaves próprias, 4 montadas de outros campos | #4 |
| Esquema | `perfil` fechado; `modulos` sem versão aceito | `perfil` livre; versão obrigatória; sem `sucessores` no Núcleo | #5 |
| Verificador | 8 defeitos (ver estudo 04) | Corrigidos, com regras VF1 a VF5 no texto | #5 |
| Completude gradual | Não tratada | Declaração "em adoção" e cobertura no relatório | estudo 04 |
| Questões em aberto da 0.1 | Omitidas | Seção 12 | estudo 04 |
