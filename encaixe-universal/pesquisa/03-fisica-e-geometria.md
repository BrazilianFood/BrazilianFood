# 03 · Física e geometria "mágica" para o Encaixe Universal

> Frente de pesquisa: princípios físicos e geométricos que dão a impressão de "desafiar a física" e como cada um vira uma peça plástica que une chapas de 3 a 25 mm (MDF, compensado, acrílico).
> Aviso de honestidade: nenhum desses truques viola lei alguma. Todos multiplicam **razões de força** (não energia), e o limite real passa a ser o esmagamento do material (MDF ≈ 8–15 MPa na face, plástico técnico 40–70 MPa), a fluência do plástico e o coeficiente de atrito μ.

---

## 0. Valores de referência usados nos cálculos

| Grandeza | Valor adotado (estimativa de engenharia) |
|---|---|
| μ plástico rígido (PA, PP, PLA) × MDF/compensado (seco) | 0,30 (faixa 0,25–0,40) |
| μ POM (acetal) × MDF | 0,20 |
| μ plástico × acrílico | 0,25–0,35 |
| μ TPU/borracha sobremoldada × qualquer chapa | ≥ 0,6 |
| Compressão admissível na face do MDF | ~10 MPa |
| Cisalhamento de PA6/PETG (projeto) | ~30–40 MPa |
| Força de um dedo / da mão empurrando | 30–50 N / 100–200 N |
| Batida de martelo de borracha (pico) | ~500–1500 N |

As conclusões de "autotravamento" dependem de μ. Por isso, em todos os conceitos abaixo o ângulo crítico fica com folga de 2× em relação a arctan(μ).

---

## 1. Princípios, um por um

### 1.1 Autotravamento por cunha e cone de atrito ★ base de quase tudo
- **Física**: uma cunha de meio-ângulo α empurrada com força P gera normal N ≈ P/(tan α + μ₁ + μ₂). Ela **não volta sozinha** se tan α < μ, porque a resultante fica dentro do cone de atrito. A força para soltá-la é P_out ≈ N(μ₁ + μ₂ − tan α).
- **Exemplos**: o cone Morse (~1,5°) segura brocas só por atrito ([Newman Tools – tapers self-holding](https://newmantools.com/tech/taper.htm)). Para μ = 0,3, o limite é α < 16,7°, mas em plástico se usa α ≤ 6° por causa da fluência.
- **Número**: cunha 1:10 (α = 5,7°, tan = 0,10) com μ = 0,3 nas duas faces → N = P/0,70. Uma martelada de 1000 N gera N ≈ 1,4 kN, e para arrancá-la são necessários ≈ 1,4 kN × 0,5 = **700 N**.
- **Como peça**: chave/cavilha cônica que fecha um bloco de canto (o "último elemento que trava tudo"). Vantagem extra: o curso da cunha absorve a tolerância de espessura. Uma cunha 1:10 com 30 mm de curso cobre 3 mm de variação.
- **Problema**: em plástico a pré-carga relaxa com o tempo (fluência). Uma cunha passiva perde 20–50% da força em meses. **Solução**: fazer a carga de serviço empurrar a cunha para dentro (autoaperto, ver 1.2).

### 1.2 Autoaperto ("self-energizing"): rolete, came e sprag ★★★ o mais "mágico" e viável
- **Física**: um rolete ou came preso entre a chapa e uma rampa de ângulo β. Puxar a chapa arrasta o rolete para a parte estreita. O equilíbrio do rolete impõe T/N = tan β, logo **N = F / tan β** (com dois roletes opostos, N = F / (2 tan β) em cada um). O sistema não escorrega se tan β < μ.
  O ponto central é que **a força de aperto é proporcional à carga**. Quanto mais se puxa, mais aperta, e a junta só cede quando o material esmaga.
- **Exemplos reais**:
  - Gripple: rolete serrilhado numa rampa interna segura arame de cerca por puro acunhamento ([patente US5147145](https://patents.google.com/patent/US5147145), [Gripple](https://en.wikipedia.org/wiki/Gripple)).
  - Embreagem sprag / roda livre: catraca sem dentes ([Machine Design – cam clutches](https://www.machinedesign.com/archive/customizing-cam-clutches)).
  - **Friend de escalada (SLCD)**: came em espiral logarítmica que mantém **ângulo de came constante** em toda a abertura. Os comerciais usam β = 12,75° a 15°. A normal é carga/tan β (≈ 4× a carga), e o equipamento falha se μ < tan β. O μ medido de alumínio em granito foi 0,38 ([MIT – Elastic model of SLCD holding power](https://web.mit.edu/people/custer/rocking/cams/cams.body.html), [curva do came](https://web.mit.edu/people/custer/rocking/camcurve.pdf)).
- **Número**: β = 10° (tan = 0,176), dois cames, F = 300 N → N ≈ 850 N por came. Com linha de contato de 20 mm no MDF, a faixa esmagada tem largura ≈ 850/(20 × 10) ≈ 4 mm. É aceitável e o serrilhado "morde" ~0,3 mm.
- **Universalidade de espessura**: a espiral logarítmica r = r₀·e^{θ·tan β} com β = 10° vai de r = 5 mm a ~11,6 mm em 270°. Com came maior (r₀ = 7 mm) dá ~16 mm. **Dois cames opostos cobrem ≈ 22 mm de variação**, ou seja 3 → 25 mm numa só peça. Nenhum outro princípio desta lista entrega isso.
- **Fator uau 5/5 · Viabilidade 4/5.** É o conceito-líder (ver Conceito A).

### 1.3 Esfera que se auto-indenta (ball lock)
- **Física**: é o mesmo acunhamento de 1.2, com uma esfera numa bolsa cônica. O contato pontual tem pressão altíssima, então a esfera **cria o próprio rebaixo no MDF** e o atrito vira travamento de forma.
- **Número**: esfera de aço Ø4 mm sob 300 N em MDF com dureza ~30 MPa → área de impressão ≈ 10 mm². Como A = π·d·h, a profundidade é h ≈ 10/(π·4) ≈ **0,8 mm**, um "dente" gerado na hora.
- **Restrição**: em acrílico a mesma esfera gera trinca (o material é frágil). Só serve para madeira e derivados.
- **Uau 4/5 · Viab. 3/5** (precisa de peça metálica embutida).

### 1.4 Efeito cabrestante (capstan)
- **Física**: T_carga/T_segura = e^{μθ}. Com μ = 0,3: 180° → 2,6×; 360° → 6,6×; 720° → **43×**. Com 3 voltas uma criança segura um barco ([Capstan equation](https://en.wikipedia.org/wiki/Capstan_equation), [MathWorld](https://mathworld.wolfram.com/CapstanEquation.html)).
- **Para chapas**: não prende chapa diretamente, mas é perfeito para **ancorar um cordão de tensionamento** (ver tensegridade). Um poste de 8 mm no canto, com 1,5 volta de cordão, segura a ponta sem nó e sem esforço no fecho final.
- **Uau 3/5 · Viab. 4/5.**

### 1.5 Armadilha chinesa de dedo (trança biaxial) e "pantógrafo plano"
- **Física**: numa trança com fibras a ângulo θ do eixo, a tração axial contrai o diâmetro (D ∝ sen θ) e converte tração em pressão radial que cresce com a carga ([Chinese finger trap](https://en.wikipedia.org/wiki/Chinese_finger_trap); mecânica de tranças em [Int. J. Solids Struct. 2023](https://iris.santannapisa.it/retrieve/0336d2f0-1fc9-44b5-a8e9-44972cb648e2/1-s2.0-S0020768323003487-main-5.pdf)).
- **Versão para chapa**: uma malha losangular plana (sanfona/"lazy tongs") de PP ou TPU que veste a borda da chapa. Numa articulação de losango com hastes a θ do eixo, a força de aperto é N ≈ F·cot θ. Não escorrega se 2μ·cot θ ≥ 1, isto é, **tan θ ≤ 2μ** (θ ≤ 31° para μ = 0,3).
- **Número**: θ = 20° → N = 2,75 F. Puxando com 100 N, o aperto é de 275 N por lado e o atrito disponível é 2 × 0,3 × 275 = 165 N > 100 N. Segura e continua segurando com cargas maiores.
- **Limite**: a faixa de espessura de uma mesma malha é pequena (~2×), e PP flui sob carga contínua.
- **Uau 4/5 · Viab. 3/5.**

### 1.6 Auxéticos (coeficiente de Poisson negativo)
- **Física**: o material **engrossa quando é tracionado**. Um plugue auxético num furo aperta mais ao ser puxado.
- **Dado real**: o fixador de espuma de cobre auxética de Lakes precisou de 70 N para inserir e **160 N para remover** (previsão: 60/210 N). A remoção foi limitada pela ruptura da espuma, não pelo atrito ([Lakes, UW–Madison](https://lakeslab.ep.wisc.edu/PoissonFas.html)). Há também patente recente de fixadores com Poisson negativo ([US 12070104](https://patents.justia.com/patent/12070104)).
- **Para chapas**: uma lingueta de rede reentrante impressa em TPU/PA dentro de um rasgo fresado na chapa. Funciona, mas exige rasgo (o usuário quer chapa crua) e a rede é frágil em fadiga.
- **Uau 4/5 · Viab. 2/5.**

### 1.7 Travamento topológico (Abeille, blocos osteomórficos, Dyskin/Estrin)
- **Física**: blocos com faces côncavo-convexas ou tetraédricas alternadas se impedem mutuamente de sair. **Basta restringir a borda** (moldura, cabo tensionado ou fixadores nos cantos). Não há cola nem pinos entre os blocos ([Djumas, Molotnikov, Simon & Estrin, Sci. Rep. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4877644); [Estrin et al., MRS](https://www.cambridge.org/core/product/554217460B3D758518D5AC6E2FD57736); [comparação mecânica, arXiv 2312.01958](https://arxiv.org/pdf/2312.01958)).
- **Números**: as montagens mantêm a integridade até ~**25% dos elementos falharem** aleatoriamente, e uma trinca não atravessa a fronteira entre blocos. Em híbridos osteomórficos, a tensão de pico e a tenacidade dobraram em relação a "tijolo e argamassa".
- **Abóbada plana de Abeille (1699)**: um teto plano de pedras que se sustentam por geometria ([Nexus Netw. J.](https://link.springer.com/article/10.1007/s00004-020-00541-w), [projeto de abóbadas planas](https://cris.unibo.it/retrieve/ba830055-3fe4-470c-a96d-d448d35a22e6/design%20of%20flat%20vaults.pdf)).
- **Lição para a caixa**: não é preciso que cada conector "segure" sua chapa. **A caixa inteira pode ser um sistema interbloqueado**, em que as chapas se travam entre si e só o contorno ou um único elemento precisa de restrição.
- **Uau 5/5 · Viab. 3/5** para chapas planas cortadas retas (a geometria exige perfis nos cantos, que o conector pode fornecer).

### 1.8 Quebra-cabeças de travamento, tsugite e a "chave final"
- **Princípio**: na montagem interbloqueada, todas as peças ficam imobilizadas, exceto **uma chave** que é a única a ter direção de saída. Travada a chave, o conjunto inteiro fica rígido. Wang, Song e colegas formalizaram isso para móveis com grafos de bloqueio direcional ([Computational Interlocking Furniture Assembly, SIGGRAPH 2015](https://sutd-cgl.github.io/supp/Publication/papers/2015-SIGGRAPH-InterlockFurniture.pdf); [DESIA, SIGGRAPH Asia 2018](https://sutd-cgl.github.io/supp/Publication/papers/2018-SIGAsia-DESIA.pdf); [Reconfigurable interlocking furniture](https://history.siggraph.org/?p=210689)). O software Tsugite gera juntas japonesas fresáveis em CNC ([GitHub](https://github.com/marialarsson/tsugite), [UTokyo](https://www.u-tokyo.ac.jp/focus/en/press/z0508_00138.html)).
- **Aplicação**: 8 nós de canto com rasgos orientados em "catavento" (pinwheel). Cada chapa entra numa direção diferente e a última é a única com saída livre. **Uma única cunha ou trava fecha a caixa inteira.**
- **Uau 5/5 · Viab. 4/5.**

### 1.9 Estruturas recíprocas / nexorades (ponte de Leonardo)
- **Física**: cada elemento apoia o próximo em ciclo fechado. Nenhum é "o primeiro", e o conjunto se autossustenta por atrito e gravidade ([STRUCTURE mag.](https://www.structuremag.org/article/reciprocal-frame-structures/); [Leonardo, análise](https://informesdelaconstruccion.revistas.csic.es/index.php/informesdelaconstruccion/article/view/817); [nexorades, C. R. Mécanique](https://comptes-rendus.academie-sciences.fr/mecanique/articles/10.5802/crmeca.294/)).
- **Uso no canto da caixa**: as 3 chapas de um vértice em catavento. A borda da chapa A encosta na face de B, a de B na face de C e a de C na face de A. Isso é **intrinsecamente independente da espessura**, porque toda chapa "sobra" pela mesma espessura t e a caixa fica simétrica com qualquer t. É a geometria natural de um conector universal.
- **Uau 3/5 · Viab. 5/5** (é mais uma regra de layout que um mecanismo).

### 1.10 Tensegridade
- **Física**: elementos em compressão (as chapas) "flutuam" unidos só por elementos em tração (cordões). A rigidez vem da pré-tensão.
- **Para caixas**: as 6 chapas ficam em compressão e **um único cordão** (Dyneema de 1,5–2 mm, ruptura > 2 kN) percorre os cantos sobre cantoneiras plásticas e é tensionado por um came. A junta só abre se a força de separação na aresta superar a pré-tensão T.
- **Número**: T = 300 N → cada aresta resiste a ~300 N de abertura e cada canto recebe ~√3·T ≈ 520 N de compressão contra as bordas das chapas. Na área de apoio de 15 × 15 mm a tensão fica em ~2,3 MPa, bem abaixo do limite do MDF.
- **Uau 4/5 · Viab. 3/5** (o cordão aparente pode virar estética, mas exige uma etapa a mais).

### 1.11 Ímãs escondidos ("secret lock")
- **Número**: disco NdFeB N52 de 10 × 3 mm ≈ **22,6 N** de adesão em contato e só ~4,5 N ao cisalhamento ([supermagnete S-10-03-N52N](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-10mm-3mm_S-10-03-N52N)). Com 2–3 mm de plástico no meio, cai para ~30–50%.
- **Conclusão**: um ímã **não serve como elemento estrutural**. Serve muito bem como **gatilho**: um ferrolho de aço escondido, empurrado por mola de 2 N, que só um "chave-ímã" externo consegue puxar. Essa é a mecânica das caixas-segredo japonesas modernas.
- **Uau 5/5 · Viab. 4/5** como acessório do conceito com chave.

### 1.12 Efeito "cotter/keystone"
- A pedra de fecho de um arco e a cavilha (cotter) de um mecanismo são cunhas cuja carga de serviço as empurra para dentro. É o caso particular de 1.1 + 1.2 em que a **gravidade** faz o autoaperto, como numa cunha vertical cujo peso da tampa ou da prateleira a crava mais.

---

## 2. Ranking (fator uau × viabilidade)

| # | Princípio | Uau | Viab. | Cobre 3–25 mm? | Comentário |
|---|---|---|---|---|---|
| 1 | Came em espiral log. (autoaperto) | 5 | 4 | **Sim, numa peça** | "Quanto mais puxa, mais aperta" e cobre todas as espessuras |
| 2 | Interbloqueio + chave única (tsugite/burr) | 5 | 4 | Com adaptadores | A caixa inteira trava num gesto |
| 3 | Canto recíproco em catavento | 3 | 5 | **Sim, por geometria** | Regra de layout que todos os conceitos devem usar |
| 4 | Cunha cônica autotravante | 3 | 5 | Faixas de ±3 mm | Barata, mas relaxa: combinar com mola ou gravidade |
| 5 | Ímã como gatilho secreto | 5 | 4 | n/a | Acessório de efeito |
| 6 | Tensegridade (cordão único) | 4 | 3 | Sim | Visual impressionante |
| 7 | Pantógrafo / armadilha de dedo plana | 4 | 3 | ~2× por peça | Fluência do PP |
| 8 | Esfera auto-indentante | 4 | 3 | Faixa via rampa | Só para madeira |
| 9 | Travamento topológico (blocos) | 5 | 3 | — | Mais inspiração sistêmica que peça |
| 10 | Auxético | 4 | 2 | Não | Exige rasgo na chapa |
| 11 | Cabrestante | 3 | 4 | n/a | Coadjuvante (ancoragem de cordão) |

Para referência de mercado, o Lamello Clamex P-14 (metal e plástico, rasgo fresado) segura ~800 N em MDF, e o Tenso P-14 segura 600 N ([dados técnicos Lamello](https://lamello.ch/fileadmin/user_upload/Media/Verbinden/P-System/Flyer/P-System-Verbinder_Tech_Angaben_DE-EN-220131.pdf)). **A meta de 500–1000 N por conector com chapa crua já seria competitiva.**

---

## 3. Conceitos concretos de Encaixe Universal

### Conceito A: "GARRA ESPIRAL" (came logarítmico autoapertante) ★ recomendado
- **Geometria**: cantoneira de canto em L (ou T), cada braço uma "luva" de 30 × 40 mm de seção externa por 45 mm de profundidade. Dentro de cada luva há **dois cames opostos** em espiral logarítmica (β = 10°, r de 7 a ~16 mm) em eixos de 5 mm, com mola de torção leve que os mantém encostados. O perfil do came é serrilhado e tem tira de TPU sobremoldada (μ ≥ 0,6 em acrílico). Há uma alavanca/botão que gira os cames para fora, para soltar.
- **Uso**: empurra-se a chapa (qualquer t entre 3 e 25 mm). Os cames giram, deixam passar e encostam. Puxar para fora faz os cames rolarem para a parte larga da espiral e **morderem mais**.
- **Cálculo**: F = 400 N de arrancamento → N = F/(2 tan 10°) = 400/0,353 ≈ **1,13 kN por came**. A condição de não escorregar é tan 10° = 0,176 < μ = 0,3 (fator 1,7, e > 3 com TPU). O limite é o esmagamento do MDF: com contato de 30 mm de largura, 1130/(30 × 10) ≈ 3,8 mm de faixa. Os braços plásticos de PA6-GF30 precisam aguentar 1,1 kN em flexão, o que pede parede ≥ 3 mm com nervura.
- **Por que parece mágico**: não tem parafuso nem cola, aceita qualquer espessura e "puxar para tirar" só aperta.

### Conceito B: "NÓ CATAVENTO + CHAVE-MESTRA" (interbloqueio da caixa inteira)
- **Geometria**: 8 nós de canto idênticos (cubo de ~35 mm). Cada um tem 3 rasgos em catavento (o canto recíproco de 1.9), e cada chapa encaixa deslizando numa direção diferente. A sequência de montagem é ditada pelo grafo de bloqueio ([Song et al. 2015](https://sutd-cgl.github.io/supp/Publication/papers/2015-SIGGRAPH-InterlockFurniture.pdf)). A última chapa (tampa) tem a única direção livre e é bloqueada por **uma cunha-chave 1:10** que atravessa dois nós.
- **Espessura**: o rasgo nominal é de 25 mm e recebe calços de encaixe ("pentes") para 3/6/9/12/15/18 mm. A cunha absorve ±1,5 mm de tolerância.
- **Cálculo**: as chapas são retidas por forma, não por atrito. Puxando uma chapa de MDF de 15 mm, a carga vai para a aba do rasgo (PA6, 3 mm × 35 mm em cisalhamento): 3 × 35 × 35 MPa ≈ **3,7 kN**. O esmagamento da borda do MDF (15 × 35 × 10 MPa) dá ≈ 5 kN. A cunha recebe apenas a componente na direção livre: com martelada de 800 N, a retenção é ≈ 800/0,7 × 0,5 ≈ 570 N, o que sobra para essa direção.
- **Extra "secret lock"**: a cunha tem um ferrolho de aço com mola e só sai com um ímã-chave encostado num ponto marcado.

### Conceito C: "CUNHA DE GRAVIDADE" (keystone autoapertante para prateleiras e tampas)
- **Geometria**: grampo em U que abraça a chapa horizontal (rasgo de 26 mm) com uma cunha interna inclinada a 6°. A **carga vertical da chapa empurra a cunha para baixo**, contra a chapa vertical, como uma cotter/keystone. Uma mola de compressão leve dá a pré-carga inicial.
- **Cálculo**: peso de 200 N numa prateleira apoiada em 2 conectores = 100 N cada. A normal de aperto é N = 100/tan 6° ≈ **950 N**, e o atrito disponível é 0,3 × 950 ≈ 285 N contra deslizamento lateral. A pré-carga cresce com o peso e compensa a fluência.
- **Faixa**: rampa de 60 mm a 6° cobre 6,3 mm. Daí 4 tamanhos de cunha intercambiáveis (3–9, 9–15, 15–21, 21–27 mm) no mesmo corpo.

### Conceito D: "LAÇO TENSEGRITY" (caixa de cordão único)
- **Geometria**: 8 cantoneiras triangulares (cálice que recebe 3 bordas em catavento, qualquer t) com canaleta externa e um poste-cabrestante de Ø8 mm. Um cordão de Dyneema de 2 mm percorre as 12 arestas e termina num **came-cleat** (mesmo princípio de 1.2) na última cantoneira.
- **Cálculo**: puxando o cordão com 150 N e passando por um "taco" de alavanca 2:1, T ≈ 300 N. Cada aresta fica com ~300 N de fechamento e cada canto com ≈ 520 N de compressão. Com 1,5 volta no poste final (θ = 3π, μ = 0,15 para Dyneema/POM), a força no cleat cai por e^{1,41} ≈ 4×, para ~75 N.
- **Uau**: uma única puxada transforma 6 chapas soltas numa caixa rígida, e soltar o cleat desmonta tudo. Fica visualmente "flutuante".

### Conceito E (variante leve): "MANGA-ARMADILHA"
- **Geometria**: luva de TPU/PP com rede losangular (θ = 20°) que veste a borda da chapa e se prende ao nó por um pino. Ao ser tracionada, estreita e morde (N ≈ 2,75 F).
- **Uso**: juntas de baixo custo, impressas em 3D, um tamanho por par de espessuras (3–6, 9–12, 15–18, 25). Retenção estimada de 150–300 N, limitada pela fluência. Serve como produto "de entrada".

---

## 4. Recomendações de engenharia transversais
1. **Sempre autoaperto, nunca só pré-carga**: plástico flui. As juntas devem tirar a força de aperto da carga de serviço (conceitos A e C) ou de uma mola, não só de interferência.
2. **Canto em catavento como regra base**: resolve a variação de espessura por geometria (1.9) e libera o mecanismo para lidar só com a fixação.
3. **Superfície de contato com TPU sobremoldado** para acrílico (μ baixo, material frágil: nada de serrilhado agressivo nem esferas).
4. **Validar μ real** entre o plástico escolhido e cada chapa (teste de plano inclinado: μ = tan do ângulo de escorregamento) antes de fixar β. É o parâmetro que decide se o "truque" funciona.
5. **Combinação vencedora sugerida**: corpo de canto em catavento (B) + garras espirais (A) nas três luvas + chave-ímã opcional. O resultado é universal 3–25 mm, aperta sozinho, fecha a caixa com um gesto e tem um segredo.
