# Protocolo do Dicionário · versão 0.1 (rascunho)

> Texto original da versão 0.1, como foi entregue ao criador do protocolo em 2026-12-11. Redigido por § Relator (Claude Opus 5.5, Anthropic) a pedido do criador, a partir do prompt-mestre do sistema de Miniabas e Dicionário. Colocado aqui sem alterações de conteúdo, só convertido para Markdown, para que as versões fiquem lado a lado.

O Protocolo do Dicionário define o mínimo indivisível para que um sistema documente a si mesmo por completo: entradas com identidade estável, ligadas entre si, cobrindo tudo o que o sistema declara existir. Todo o resto é livre.

## Status e convenções

- **Versão:** 0.1, rascunho para discussão. Nada aqui é definitivo.
- **Escopo:** qualquer sistema (software, produto, organização) que queira um dicionário interno de si mesmo. O protocolo não depende do Protocolo de Miniabas, mas pode se ligar a ele por um módulo.
- **Palavras normativas:** **DEVE** e **NÃO DEVE** indicam obrigação. **DEVERIA** indica recomendação forte, que só se ignora com motivo. **PODE** indica liberdade explícita.
- **Normativo e informativo:** só o texto com essas palavras obriga. Exemplos, justificativas e notas são informativos.
- **Regra de justificação:** toda regra normativa DEVE citar o princípio da seção seguinte que a sustenta. Uma regra sem princípio que a sustente não entra no protocolo.

## O lema: "A essência máxima é a liberdade máxima"

O lema é a regra de construção do protocolo: quanto menor e mais puro o que é obrigatório, mais livre é tudo o que fica fora dele. Ele é aplicado por cinco princípios, e toda regra do protocolo deriva de pelo menos um deles.

| Princípio | Enunciado | Consequência prática |
|---|---|---|
| P1 — Essência | O obrigatório contém só o que é irredutível ao conceito. | O Núcleo tem quatro axiomas e nenhum outro requisito. |
| P2 — Liberdade por omissão | Tudo o que o protocolo não proíbe é permitido. | Campos, seções, formatos e visuais extras são sempre válidos. |
| P3 — Neutralidade | O protocolo não impõe tecnologia, formato, idioma nem estética. | Qualquer serialização que represente o modelo é conforme; o JSON de referência é só um exemplo canônico. |
| P4 — Tolerância | Uma implementação DEVE preservar e ignorar o que não entende. | Dados de extensões nunca são apagados por quem não os conhece. |
| P5 — Liberdade de quem lê | O conhecimento documentado não fica preso a uma ferramenta. | O Dicionário DEVERIA poder ser exportado na serialização de referência e lido sem a aplicação. |

O lema também vale para o próprio protocolo: ele cresce por módulos opcionais, e nunca pelo Núcleo, a não ser que algo se prove essencial (ver o teste de atomicidade).

## O Núcleo atômico

O Núcleo tem quatro axiomas. Um dicionário que cumpre os quatro é conforme ao protocolo, mesmo sem nenhum módulo. "Atômico" quer dizer duas coisas ao mesmo tempo: nada falta (tirar qualquer axioma destrói o conceito) e nada sobra (nenhum outro requisito é necessário para o conceito existir).

### A1 — Entrada

O Dicionário é um conjunto de entradas. Cada entrada DEVE ter quatro coisas:

- **id**: identificador da entrada (ver A2).
- **nome**: como a coisa descrita é chamada.
- **resumo**: uma explicação completa em si mesma, mesmo que curta. Quem lê só o resumo DEVE entender o que a coisa é.
- **alvo**: a referência à coisa descrita no sistema (arquivo, função, componente, conceito, configuração). O formato do alvo é livre (P3), mas ele DEVE ser verificável: dado o sistema, deve ser possível dizer se o alvo existe.

Princípios: P1. O resumo completo é o que torna possível a explicação breve do marcador "i" sem nenhum dado extra.

### A2 — Identidade perene

- O id DEVE ser único dentro do Dicionário.
- O id NÃO DEVE mudar enquanto a entrada existir, mesmo que o nome, o alvo ou a categoria mudem.
- O id NÃO DEVE ser apagado nem reaproveitado. Quando a coisa descrita deixa de existir, a entrada é marcada como **removida** e continua no Dicionário como registro.
- O formato do id é livre (P3). Ele DEVERIA ser opaco, sem significado embutido: um id como DIC-FUN-0042 quebra a estabilidade se a coisa deixar de ser uma função.

Princípios: P1, P5. Sem identidade perene, nenhum link sobrevive ao tempo.

### A3 — Ligação

- Uma entrada PODE referenciar outras entradas pelo id, em qualquer parte do texto.
- Toda referência DEVE resolver para uma entrada existente. Referência para entrada removida é permitida, mas DEVERIA ser sinalizada a quem lê.

Princípios: P1. É a ligação que transforma uma lista de definições em uma rede navegável, no estilo da Wikipédia.

### A4 — Completude

- O Dicionário DEVE declarar o seu **universo**: o inventário de tudo o que ele se compromete a documentar. Como o inventário é produzido (lista manual, script que varre o código, outra fonte) é livre.
- Todo item do inventário DEVE ser o alvo de pelo menos uma entrada ativa.
- Toda entrada ativa DEVE ter um alvo presente no inventário. Uma entrada cujo alvo sumiu DEVE ser marcada como removida.

Princípios: P1, P2. Quem adota escolhe livremente o tamanho do universo (só a interface pública, ou cada variável). A essência é que, dentro do universo declarado, nada fica sem entrada.

### O teste de atomicidade

Uma proposta só entra no Núcleo se passar nas duas perguntas:

1. **Sem isso, o conceito de Dicionário deixa de existir?** Se não deixa, a proposta vira módulo opcional.
2. **Isso pode ser expresso como combinação dos axiomas que já existem?** Se pode, não é um axioma novo.

A página padrão, as categorias, os índices, o histórico, os fluxogramas e a navegação falham na primeira pergunta. Por isso são módulos.

## Modelo de dados e serialização de referência

A serialização de referência é JSON. Ela existe para troca e verificação, e não obriga ninguém a guardar os dados assim (P3). Um dicionário mínimo e conforme ao Núcleo tem esta forma:

```json
{
  "protocolo": "dicionario/0.1",
  "universo": {
    "descricao": "Classes, funções e configurações públicas do app",
    "inventario": ["src/miniaba.js#MiniabaManager", "config#animacaoAbrir"]
  },
  "entradas": [
    {
      "id": "k7f2q",
      "nome": "MiniabaManager",
      "resumo": "Gerenciador central que guarda as miniabas, seus estados e sua ordem, e recalcula o Tipo da janela a cada mudança. Ver [[p3x9m|Animação de abrir]].",
      "alvo": "src/miniaba.js#MiniabaManager"
    },
    {
      "id": "p3x9m",
      "nome": "Animação de abrir",
      "resumo": "Configuração que escolhe o efeito visual usado quando uma miniaba abre; o padrão é a persiana.",
      "alvo": "config#animacaoAbrir"
    }
  ]
}
```

Regras da serialização de referência:

- **Ligações** são escritas no texto como `[[id]]` ou `[[id|texto exibido]]`. Uma implementação PODE usar outra sintaxe internamente, mas DEVE converter para esta ao exportar.
- **Entrada removida** recebe `"removida": true`. A ausência do campo quer dizer ativa.
- **Campos desconhecidos** DEVEM ser preservados ao ler e regravar (P4). É isso que permite que módulos e extensões convivam sem acordo prévio.
- **Universo**: `inventario` PODE ser uma lista fixa ou ser gerado na hora da verificação. O que importa é que, no momento da verificação, ele seja uma lista concreta de alvos.

## Verificação de conformidade do Núcleo

Um dicionário é conforme ao Núcleo quando passa nas sete verificações abaixo. Todas podem ser automatizadas. Recomenda-se rodá-las a cada alteração do sistema, para que a completude seja garantida pela máquina, e não pela disciplina de cada pessoa.

| Verificação | Axioma | Falha quando |
|---|---|---|
| V1 — Campos | A1 | Alguma entrada não tem id, nome, resumo ou alvo, ou tem algum deles vazio. |
| V2 — Unicidade | A2 | Dois registros usam o mesmo id. |
| V3 — Perenidade | A2 | Um id que existia na versão anterior do Dicionário sumiu. |
| V4 — Resolução | A3 | Uma ligação aponta para um id que não existe. |
| V5 — Cobertura | A4 | Um item do inventário não é alvo de nenhuma entrada ativa. |
| V6 — Órfãos | A4 | Uma entrada ativa aponta para um alvo que não está no inventário. |
| V7 — Alvo verificável | A1 | Não é possível decidir se o alvo de uma entrada existe. |

Resultado da verificação:

- **Conforme:** todas as verificações passam.
- **Avisos (não impedem a conformidade):** ligação para entrada removida; resumo muito longo para servir de explicação breve.
- **Relatório de alteração:** a cada mudança no sistema, a verificação DEVERIA listar as entradas criadas, alteradas e removidas. Isso cumpre a regra de manutenção do prompt-mestre sem exigir nada a mais do Núcleo.

## Módulos opcionais

Cada módulo acrescenta uma capacidade sem mudar o Núcleo. Um módulo DEVE depender só do Núcleo, ou de outros módulos que ele declara. Quem adota escolhe quais módulos usar, e um módulo adotado DEVE ser cumprido por inteiro.

| Módulo | O que acrescenta | Regras principais |
|---|---|---|
| M-PAG — Página Padrão | Estrutura fixa de seções em cada entrada | As 11 seções do prompt-mestre, identificadas por chaves estáveis (ex.: `sintaxe`, `exemplos`, `ver_tambem`). Uma seção só é omitida quando não se aplica. A seção "Resumo" é o próprio `resumo` do Núcleo. |
| M-CAT — Categorias | Classificação hierárquica | Cada entrada tem uma categoria de uma taxonomia declarada. A categoria fica num campo, nunca no id. |
| M-IDX — Índices | Índice alfabético e por categoria | Os índices DEVEM ser gerados a partir das entradas, nunca mantidos à mão. |
| M-HIS — Histórico | Histórico de versões por entrada | Cada mudança registra data, versão e descrição. Uma remoção é uma mudança como qualquer outra. |
| M-COD — Vínculo com código | Ligação direta com o código-fonte | Anotação no código (ex.: `@dic k7f2q`) e inventário gerado varrendo o código. Liga A4 à realidade sem trabalho manual. |
| M-GLO — Glosas (marcador "i") | Termos marcados no texto da aplicação | Um termo marcado aponta para um id. Passar o mouse mostra o `resumo`; clicar abre a entrada completa. Não precisa de nenhum dado além do Núcleo. |
| M-NAV — Navegação | O Dicionário como aplicação própria | Busca, voltar/avançar e trilha de localização (breadcrumb). Como isso é exibido é livre. |
| M-MIN — Ligação com Miniabas | Exibição dentro do Protocolo de Miniabas | Cada entrada abre numa miniaba. Seguir uma ligação abre outra miniaba em modo de navegação, deixando a anterior como lombada. |
| M-FLX — Fluxogramas | Diagramas em vários níveis de abstração | Cada elemento do diagrama aponta para um id e segue a regra de resolução de A3. Os diagramas entram no universo e passam pela verificação como qualquer entrada. |

## Perfis de conformidade

Um perfil é só um nome para uma combinação comum de módulos. Os perfis não criam regras novas. Eles servem para que alguém diga em poucas palavras o que sua implementação cumpre.

| Perfil | Módulos | Para quem |
|---|---|---|
| Átomo | Nenhum, só o Núcleo | Quem quer apenas a garantia de que nada fica sem definição. |
| Referência | M-PAG, M-CAT, M-IDX, M-HIS | Documentação formal no estilo SAS, publicada ou impressa. |
| Vivo | Referência + M-COD | Projetos de software em que o Dicionário acompanha o código automaticamente. |
| Integrado | Vivo + M-GLO, M-NAV, M-MIN, M-FLX | A aplicação descrita no prompt-mestre v2. |

Forma de declarar: "Conforme ao Protocolo do Dicionário 0.1, perfil Vivo" ou, para uma combinação própria, "Conforme ao Protocolo do Dicionário 0.1 + M-GLO, M-HIS".

## Extensões, versões e governança

O protocolo cresce de fora para dentro: primeiro como extensão livre, depois como módulo e, só em último caso, no Núcleo.

**Extensões**

- Qualquer pessoa PODE criar campos, seções ou módulos próprios sem pedir permissão (P2).
- Para não colidir com nomes futuros do protocolo, campos de extensão DEVERIAM usar o prefixo `x-` (ex.: `x-revisor`).
- Uma extensão muito usada PODE ser proposta como módulo oficial.

**Versões** (versionamento semântico do protocolo)

- **Versão maior** (1.0 → 2.0): qualquer mudança no Núcleo. Deve ser rara.
- **Versão menor** (1.0 → 1.1): módulo novo ou regra nova dentro de um módulo, sem quebrar quem já cumpria.
- **Correção** (1.0.0 → 1.0.1): texto mais claro, sem mudar nenhuma regra.
- Módulos têm versão própria, para poderem evoluir sem mexer no resto.

**Governança**

1. Mudanças entram por propostas numeradas e públicas.
2. Toda proposta para o Núcleo DEVE passar pelo teste de atomicidade e dizer qual princípio a sustenta.
3. Toda versão publicada vem com o conjunto de verificações atualizado e uma implementação de referência que passa nele.
4. O próprio protocolo DEVERIA ser documentado como um dicionário conforme ao perfil Referência. Cada axioma, princípio e módulo é uma entrada com id perene.

## Mapeamento com o prompt-mestre v2

Toda exigência da Parte D do prompt-mestre v2 cabe no Núcleo ou em um módulo. Nada do prompt ficou de fora, e nada do prompt precisou entrar no Núcleo sem passar no teste de atomicidade.

| Item do prompt v2 | Onde fica no protocolo |
|---|---|
| D.1.2–3 — explicar tudo; nada sem entrada | Núcleo, A4 (Completude) |
| D.1.4 — explicação completa; hiperlinks estilo Wikipédia | Núcleo, A1 (resumo completo) e A3 (Ligação) |
| D.2.1 — classificação, índices, "Ver também" | M-CAT, M-IDX, M-PAG |
| D.2.2 — id único e estável; localização no código | Núcleo, A2 e A1 (alvo); M-COD |
| D.2.3 — atualizar a cada mudança; informar entradas afetadas | Verificações V1–V7 + relatório de alteração; M-HIS |
| D.2.4 — gerar a partir de fonte estruturada | Serialização de referência |
| D.3 — aplicação própria: menu, busca, voltar/avançar, breadcrumb | M-NAV |
| D.4 — Página Padrão | M-PAG |
| D.5 — marcador "i" | M-GLO |
| D.6 — fluxogramas clicáveis | M-FLX |
| D.7 — navegação com lombada | M-MIN |

Uma mudança de recomendação em relação ao prompt: o formato de id DIC-FUN-0042 continua permitido, mas o protocolo recomenda ids opacos, porque a categoria embutida no id quebra a estabilidade quando a categoria muda.

## Questões em aberto

- **Nome do protocolo:** "Protocolo do Dicionário" é descritivo, mas genérico. Um nome próprio ajudaria na adoção e na busca.
- **O lema no Núcleo:** hoje o lema vive nos princípios e no teste de atomicidade. Ele DEVE também aparecer no texto que toda implementação conforme exibe?
- **Completude estrita ou gradual:** um projeto grande que adota o protocolo só será conforme quando documentar todo o universo. Vale ter um estado "em adoção", com a porcentagem de cobertura?
- **Idioma das chaves da serialização:** manter em português (`resumo`, `alvo`) ou usar inglês para adoção internacional, com traduções oficiais do texto?
- **Licença:** por exemplo, CC-BY para o texto do protocolo e MIT para a implementação de referência.
- **Protocolo de Miniabas:** escrever na mesma estrutura (lema, Núcleo atômico, módulos, perfis), para que os dois se encaixem pelo módulo M-MIN.
