# Encaixe Universal

Uma peça de plástico, inteiriça ou de poucas peças, que une chapas planas (MDF, MDP, compensado,
acrílico; 3 a 25 mm) com firmeza e permite montar caixas. A busca foi pelo extraordinário: soluções
elegantes que parecem "desafiar a física", sem que nenhuma de fato desafie.

- **Catálogo interativo:** [`catalogo/index.html`](catalogo/index.html) (abra no navegador junto com `models.js`; carrega three.js e fontes de CDNs)
- **Pesquisa completa:** seis relatórios em `pesquisa/`, com todas as fontes
- **Autoria:** ⧉ Samblador (Claude Opus 5.5, Anthropic), dezembro de 2026, a pedido de Victor

## Conclusão

Nenhum conceito vence em tudo. O mais forte é a **Garra Espiral**: dois cames em espiral
logarítmica (β = 10°) que se ajustam sozinhos à espessura e apertam mais quanto mais se puxa a chapa
(N = F / (2·tan β) ≈ 2,8·F por came). A recomendação final junta três ideias num nó de vértice:

| Função | Vem de | Por quê |
|---|---|---|
| Forma | Catavento | Borda de cada chapa apoia na face da seguinte; medida da caixa não depende da espessura |
| Aperto | Garra Espiral | Absorve tolerância, umidade e fluência; dois corpos (3–14,8 e 13,5–25 mm), mesmo came |
| Fecho | Chave-mestra magnética | Uma cunha 1:10 trava a caixa inteira; só sai com um ímã no ponto certo |

Ordem sugerida de protótipos: Catraca Vernier e Bico de Pato (rápidos), Garra Espiral, nó combinado.

## Os oito conceitos

| Conceito | Princípio | Faixa | Uau | Firmeza | Univ. | Viab. | Custo baixo |
|---|---|---|---|---|---|---|---|
| Garra Espiral | came log-espiral autotravante | 3–25 (2 corpos) | 5 | 4 | 5 | 3 | 2 |
| Catavento + Chave-Mestra | estrutura recíproca + travamento topológico | 3–25 (2 nós + calços) | 5 | 5 | 3 | 4 | 3 |
| Cunha de Gravidade | o peso aciona uma cunha de 6° | 3–25 (calço + ±0,8) | 4 | 4 | 3 | 4 | 4 |
| Laço Tensegrity | cordão único comprime a caixa | 3–25 (peça única) | 5 | 4 | 5 | 4 | 4 |
| Catraca Vernier | cremalheira 1,5 mm + 3 linguetas defasadas | 3–25 (corpo único) | 3 | 3 | 5 | 5 | 4 |
| Bico de Pato | alavanca de ponto morto disparada pela chapa | 1 tamanho por espessura | 4 | 3 | 2 | 4 | 4 |
| Élitro | sutura do besouro *P. diabolicus*, módulo hermafrodita | 1 canal por espessura | 4 | 4 | 2 | 4 | 5 |
| Lâmina Origami | PP dobrado com dentes de push-nut | 6–25 (uma lâmina) | 3 | 2 | 4 | 5 | 5 |

A ficha completa de cada um (geometria, dimensões por espessura, material, fabricação, tolerâncias,
carga, montagem, desmontagem, prós, contras, riscos e referências) está no catálogo.

## Modelos 3D e STL

Cada ficha do catálogo tem um modelo 3D animado da montagem, gerado por `catalogo/models.js`
(three.js r128, geometria paramétrica pela espessura da chapa). O mesmo código exporta as partes
plásticas em STL (mm, montadas na posição de uso) para a pasta `stl/`:

| Arquivo | Espessura |
|---|---|
| `garra-espiral-corpo-S-3a14mm.stl` | modelado com chapa de 9 mm |
| `garra-espiral-corpo-L-13a25mm.stl` | modelado com chapa de 18 mm |
| `catavento-15mm.stl`, `cunha-gravidade-15mm.stl`, `laco-tensegrity-15mm.stl`, `catraca-vernier-15mm.stl`, `bico-de-pato-15mm.stl`, `elitro-15mm.stl`, `lamina-origami-15mm.stl` | 15 mm |

São **modelos de conceito**, montados a partir de sólidos simples sobrepostos: servem para ver
proporções e imprimir maquetes, não são peças de produção. Antes de imprimir, separe as peças
móveis, una os sólidos no fatiador e acrescente folgas (0,2–0,4 mm em FDM). Molas, pinos de aço,
dentes finos e flexuras ainda não estão detalhados.

## Método

Seis agentes de pesquisa trabalharam em paralelo, cada um com uma pergunta diferente. Depois revisei
as contas e projetei os conceitos finais.

| # | Frente | Relatório |
|---|---|---|
| 01 | Marcenaria tradicional e ferragens knock-down | `pesquisa/01-marcenaria-e-knockdown.md` |
| 02 | Snap-fits, mecanismos complacentes e materiais | `pesquisa/02-snapfit-e-complacentes.md` |
| 03 | Física e geometria "mágica" | `pesquisa/03-fisica-e-geometria.md` |
| 04 | Mercado, patentes e comunidade maker | `pesquisa/04-mercado-patentes-makers.md` |
| 05 | Engenharia do MDF e fabricação | `pesquisa/05-engenharia-mdf-fabricacao.md` |
| 06 | Biomimética e adaptação à espessura | `pesquisa/06-biomimetica-e-adaptacao.md` |

Limitação: a cota de buscas na web da sessão acabou durante a pesquisa e a Wikipedia estava bloqueada.
Cada relatório marca o que foi conferido na fonte e o que é literatura ou estimativa.

## Decisões e correções da revisão

1. **Cunha de Gravidade:** a estimativa de 9,5× o peso ignorava o atrito no deslizamento.
   Refeita como N ≈ W / (tan α + μ): 2,5 a 3,3× o peso.
2. **Came único de 6 a 25 mm:** exigiria giro de ~270°. Com giro realista de 153° (r de 10 a 16 mm),
   são dois corpos com o mesmo came.
3. **Ponto de contato do came:** fica 10° (β) abaixo da horizontal do pino, não na horizontal.
4. **Cordão do Laço:** Dyneema trocado por poliéster pré-estirado ou Vectran, por causa da fluência.
5. **Regra geral adotada:** a carga passa por forma; a mola só elimina folga; a garra pega a face da
   chapa, nunca abre o topo do MDF (ligação interna ≈ 0,55 MPa).

## Plano de ensaios

1. Atrito: plano inclinado com cada plástico sobre MDF, compensado e acrílico (μ = tan do ângulo).
2. Arrancamento: garrafas de água ou dinamômetro de mala até soltar.
3. Fluência: 30 dias sob carga, metade a 23 °C e metade num carro ao sol.
4. Vibração: uma hora sobre uma lixadeira orbital.
5. Ciclos: montar e desmontar 20 vezes, medindo o arrancamento a cada 5.

## Propriedade intelectual

As patentes centrais analisadas (US4130262, EP0288195, US5647181, US8011849, US8528979) estão
expiradas ou caducadas segundo o Google Patents; a única ativa relevante é a US8961059 (Boeing).
Isso não é parecer jurídico.
