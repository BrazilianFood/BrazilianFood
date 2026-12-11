# 1 · Fundamentos: de onde vem o Protocolo do Dicionário

*Estudo da versão 0.1, feito por ¶ Lexicógrafo antes de escrever a 0.2.*

## O que ele é

Em uma frase: é uma **especificação normativa minimalista, com núcleo axiomático e extensões modulares, para documentação autorreferente com identificadores persistentes**.

Pelo gênero, ele se parece com uma RFC ou uma norma W3C. Não é um manual nem uma ferramenta: define o que é *conformidade* e deixa a implementação livre. Pelo conteúdo, junta três ideias:

- um **dicionário de dados**: cada coisa do sistema tem uma definição;
- um **hipertexto**: as definições se ligam como numa wiki;
- um **contrato verificável**: a máquina confere se nada ficou de fora.

## As escolas por trás de cada parte

### A forma do texto: a tradição das RFCs

- **DEVE / NÃO DEVE / DEVERIA / PODE** é a tradução direta da RFC 2119 (MUST, MUST NOT, SHOULD, MAY).
- A separação entre texto **normativo e informativo** vem das normas ISO e W3C.
- A **governança** por propostas numeradas e públicas segue o modelo das RFCs da IETF, dos PEPs do Python e dos XEPs do XMPP. A exigência de uma implementação de referência que passe nos testes é o "rough consensus and running code" da IETF.

### O lema e o Núcleo: minimalismo e método axiomático

- **Método axiomático** (Euclides; na forma moderna, Hilbert): poucos axiomas independentes. A pergunta do teste de atomicidade, "isso pode ser derivado dos axiomas existentes?", é a exigência de independência dos axiomas.
- **Navalha de Occam** e a máxima de Saint-Exupéry de que a perfeição chega quando não há mais nada a retirar: é o P1.
- **Modelo da "cintura fina"** (hourglass) da Internet, o paralelo mais exato do lema. O IP é mínimo justamente para que tudo acima e abaixo dele seja livre. O Núcleo faz esse papel aqui.
- **Microkernel** e filosofia Unix: núcleo pequeno, funcionalidades em módulos.

### P2, "tudo o que não é proibido é permitido": a tradição jurídica liberal

É o princípio da legalidade aplicado ao particular (no Brasil, art. 5º, II, da Constituição). A regra de justificação, em que toda norma precisa de um princípio que a sustente, lembra a hierarquia normativa de Kelsen.

### A2, identidade perene: identificadores persistentes

- **"Cool URIs don't change"**, de Tim Berners-Lee, e os sistemas DOI e ARK.
- Em bancos de dados, a escolha de **chaves substitutas** (surrogate keys) em vez de chaves naturais. O exemplo `DIC-FUN-0042` da 0.1 é o argumento clássico contra chaves com significado embutido.
- Marcar como removida em vez de apagar segue a ideia de **lápides** (tombstones) e de registros só de acréscimo, como em event sourcing e no histórico do Git.

### A3, ligação: o hipertexto

- A linhagem vai de Vannevar Bush (Memex) a Ted Nelson (Xanadu) e Ward Cunningham (a primeira wiki). A sintaxe `[[id|texto]]` é a do MediaWiki.
- "Toda referência DEVE resolver" é a **integridade referencial** dos bancos relacionais (chave estrangeira), justamente o que Nelson criticava na web por faltar a ela: os links quebrados.
- Ligar pelo id e não pelo título lembra o **Zettelkasten** de Niklas Luhmann.

### A4, completude: rastreabilidade e cobertura

- A **matriz de rastreabilidade** da engenharia de requisitos e a noção de **cobertura** de testes. V5 e V6 são a ida e a volta da mesma relação: nada sem entrada, nenhuma entrada sem alvo.
- Declarar o próprio universo é a ideia de um **mundo fechado e explícito**: a completude só é decidível porque o escopo foi declarado.

### P4 e P5: interoperabilidade e soberania dos dados

- "Preservar e ignorar o que não entende" é a regra *must-ignore* do HTML e do XML, e a preservação de campos desconhecidos do Protocol Buffers.
- P5 vem do movimento por **formatos abertos** e portabilidade de dados, e mais recentemente do software *local-first*.

### O modelo de documentação: docs-as-code e a tradição SAS

- O M-COD (anotação `@dic`, inventário gerado do código) vem do Javadoc e do Doxygen, da **programação literária** de Knuth e do movimento *docs-as-code*.
- O perfil Referência remete aos manuais de referência da SAS, com página de seções fixas.
- Fluxogramas em vários níveis de abstração lembram o **modelo C4** de Simon Brown.
- Verificar "a cada alteração do sistema" é integração contínua aplicada à documentação.

### Módulos, perfis e versões: padrões modulares

- Modularização como no CSS a partir do nível 3.
- Perfis de conformidade como os níveis A/AA/AAA do WCAG e os perfis de normas ISO.
- Versionamento **SemVer**, com a mudança de Núcleo tratada como mudança que quebra compatibilidade.

### Autorreferência

A cláusula final, de que o protocolo DEVERIA ser ele mesmo um dicionário conforme, é *dogfooding*. Também ecoa a metacircularidade de linguagens como Lisp, definidas em si mesmas.

## O que o estudo mostrou

O protocolo é coerente com as suas fontes e o lema é bem aplicado. Os problemas que aparecem (ver [02-analise-da-0.1.md](02-analise-da-0.1.md)) não são de concepção. São pontos em que a 0.1 ainda não leva até o fim as próprias regras: obrigações que não se verificam, uma verificação que depende de algo fora do Núcleo, e referências a documentos externos.
