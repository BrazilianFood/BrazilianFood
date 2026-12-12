# 06 — Biomimética e adaptação "universal" à espessura

Ângulo desta frente: (A) como a natureza une placas rígidas com firmeza, às vezes de forma reversível, e (B) que mecanismos se ajustam sozinhos a qualquer espessura de chapa (6 a 25 mm) e travam. O relatório termina com 5 conceitos concretos de Encaixe Universal.

> Aviso de método: o limite de buscas web da sessão acabou no meio da pesquisa. Os números marcados **[fonte]** vêm das URLs citadas. Os marcados **[eng.]** são mecânica clássica (cunha, came, espiral logarítmica) que dá para derivar, mas que não verifiquei numa fonte nesta sessão. Os marcados **[estimativa]** são valores típicos (coeficientes de atrito de plástico sobre MDF) que precisam ser medidos em protótipo.

---

## Parte A — Biomimética: como a natureza une placas

### A1. Besouro "diabolical ironclad" (*Phloeodes diabolicus*): suturas em quebra-cabeça laminadas

**O que é.** O besouro não voa. Os dois élitros (asas anteriores endurecidas) estão fundidos numa carapaça unida pela **sutura medial**: uma fileira de "lâminas" (blades) elípticas que se interdigitam como peças de quebra-cabeça. Nas laterais, o élitro se prende ao exoesqueleto ventral por suportes de três tipos: **interdigitado** (rígido), **de trava/latching** (desliza) e **livre**.

**Números [fonte: Rivera et al., *Nature* 586, 2020, texto em eScholarship]:**
- A carapaça inteira aguenta **149 N de pico (média 133 ± 16 N)**, cerca de **39.000 vezes o peso do corpo**. Besouros comparáveis ficam abaixo de 68 N.
- As lâminas são **elipsoidais**, com razão semieixo maior/distância focal de **1,8:1** e **ângulo de contato de 25°** entre as elipses. Nos testes de ângulo (15°, 25° e 50°), o de 25° deu o maior pico de carga normalizado e a maior tenacidade.
- O número de lâminas muda qual propriedade é otimizada: a **tenacidade é máxima com 2 lâminas, o pico de carga com 4 e a rigidez com 5**.
- Uma junta biomimética em compósito de fibra de carbono ligada a alumínio foi comparada com um fixador aeroespacial Hi-Lok. A resistência ficou parecida (**~19 MPa contra ~18 MPa**), mas a **energia dissipada mais que dobrou** (158 contra 76,5 MPa·mm).
- Nas laterais, o suporte interdigitado é o mais rígido. O suporte de trava permite **~40% mais deslocamento** com tensão mínima na interface. As tensões laterais ficam uma ordem de grandeza abaixo das da sutura medial.
- Os microtríquios (pelos microscópicos) da interface medem ~2 × 2 µm, com razão de aspecto **1:1**, contra 1:5 em besouros voadores. Eles dão atrito.

**Por que falha "graciosamente" [fonte: UC press release; Rivera et al.]:** num material homogêneo, a junta em quebra-cabeça rompe no **pescoço**, o ponto mais fino da lâmina, de forma súbita. A lâmina do besouro é **laminada**: tem camadas de fibras de quitina numa matriz proteica que acompanham o contorno da elipse. Sob carga, as camadas **delaminam progressivamente** e a lâmina vai cedendo sem se soltar. A curva força × deslocamento tem patamar, sem queda abrupta, e é isso que dobra a energia absorvida.

**Tradução para plástico/chapas:**
- Na impressão FDM, **as camadas já são uma laminação**. Se a lâmina-elipse for impressa deitada, as camadas ficam paralelas ao plano da junta e o modo de falha tende a ser delaminação/cisalhamento interlaminar em vez de fratura do pescoço. Isso vale para FDM. Em peça injetada, o equivalente seria uma inserção de fibra ou um perfil em camadas co-injetadas.
- Regra de projeto: use **elipse 1,8:1 com flancos a ~25°** e **2 a 4 lâminas por junta** (2 para tenacidade e impacto, 4 para carga).
- Como o pescoço não é o elo fraco, ele pode ser **estreito** sem medo, e isso deixa a peça elegante.

Fontes: https://escholarship.org/content/qt3wr1t21k/qt3wr1t21k.pdf · https://www.universityofcalifornia.edu/news/what-makes-insect-indestructible · https://engineering.purdue.edu/Engr/AboutUs/News/Spotlights/2020/ironclad-beetles-tough-exoskeleton-could-inspire-stronger-materials · https://als.lbl.gov/wp-content/uploads/2020/12/433.pdf

### A2. Suturas cranianas e hierarquia de dentes

**Princípio.** Os ossos do crânio se unem por suturas em zigue-zague, com dentes dentro de dentes (fractal). Entre os dentes há uma camada fina de tecido mole. Li, Ortiz e Boyce (*Phys. Rev. E* 85, 031901, 2012) modelaram dentes triangulares hierárquicos e concluíram que **rigidez e resistência são muito sensíveis ao número de níveis hierárquicos**. Com o mesmo volume e o mesmo peso, a hierarquia permite ajustar as propriedades numa faixa ampla [fonte: APS synopsis]. Quanto mais agudo o dente, mais a carga de tração vira cisalhamento na camada intermediária. Isso dá mais rigidez, porém mais concentração de tensão.

**Tradução:** uma borda serrilhada com dois níveis (dente macro de ~3 mm e serrilha de ~0,5 mm no flanco) aumenta a área de contato e o atrito sem aumentar o volume da peça. É útil nas faces que mordem a chapa.

Fontes: https://physics.aps.org/articles/v5/s33 · https://dspace.mit.edu/handle/1721.1/71526

### A3. Carapaça de tartaruga: complacente primeiro, rígida depois

**Princípio [fonte: McGill Bioengineering Hyperbook, resumindo Krauss et al. 2009 e Achrai & Wagner 2013]:**
- As costelas da carapaça se unem por pontas ósseas triangulares interdigitadas em 3D. Entre as pontas há uma fresta atravessada por **fibras de colágeno não mineralizadas** (módulo ~1,6 GPa, contra ~16,6 GPa do osso mineralizado).
- Na flexão de 3 pontos, o trecho inicial da curva força × deslocamento é **quase plano**: a sutura se deforma. Depois, a curva **sobe linearmente**: as pontas se tocam, travam e a junta fica rígida.
- Modelo do deslocamento antes da trava: **Δ = (T/2)·sen α**, com 2α = φ − 2θ, θ = ½·arctan(D/L) e φ = arctan(D/((1−ε)L)). Para dentes com D ≈ 230–400 µm e L ≈ 1000–1400 µm, Δ ≈ 70–150 µm, o que bate com o experimento.

**Tradução:** um **"jogo controlado que se fecha sob carga"**. O conector tem dentes com folga e uma ponte elástica (TPU ou living hinge). Na montagem ele é macio e perdoa tolerância. Sob carga, os dentes encostam e a junta fica rígida. É o oposto do que se espera de um encaixe solto, e é por isso que **parece desafiar a física**: a peça é mole na mão e dura na caixa montada.

Fontes: https://www.mcgill.ca/bioengineering-hyperbook/article/physics-organs-and-body-parts-2-2022/carapaces · https://cris.huji.ac.il/en/publications/mechanical-function-of-a-complex-three-dimensional-suture-joining-14/

### A4. Boxfish (peixe-cofre) e armaduras de placas

**Princípio [fonte: UC San Diego, Yang/Meyers 2015]:** a carapaça é feita de **escudos hexagonais (scutes)** unidos por **suturas em zigue-zague** que travam no impacto e impedem que os escudos se separem. Cada escudo tem um **relevo central em estrela** que distribui a tensão até as bordas. Por baixo há uma camada de colágeno flexível. (Quítons usam o mesmo esquema de placas duras sobre um suporte flexível; não levantei números deles nesta sessão.)

**Tradução:** (1) a nervura em estrela/radial no corpo do conector distribui a carga das garras até as bordas, então dá para fazer a peça fina e rígida, com aparência de casco; (2) o hexágono permite um conector de **nó** onde 3 chapas se encontram a 120° (caixas hexagonais) ou a 90°.

Fontes: https://jacobsschool.ucsd.edu/news/release/1781 · https://meyersgroup.ucsd.edu/papers/journals/Meyers%20397.pdf

### A5. Travamento dos élitros por microtríquios (joaninha *Harmonia axyridis*)

**Princípio [fonte: Beilstein J. Nanotechnol. 2018, PMC5852455]:** o élitro fechado fica preso ao corpo por "campos" de microtríquios que se entrelaçam com campos complementares. Em vez de fechos discretos, há pelos de vários níveis: cerdas de 112–125 µm, cones de 17–19 µm, escamas de 5–8 µm com espaçamento de ~2,8 µm e espículas de 6–8 µm. A trava mais forte é o **sulco mesonotal longitudinal**, uma espécie de lingueta-ranhura. O artigo não dá valores de força. O mecanismo é atrito por entrelaçamento: muita resistência ao **deslizamento** e separação fácil na **normal**.

**Tradução:** nas faces que apertam a chapa, uma **textura direcional** de micro-nervuras inclinadas eleva o μ efetivo numa direção. É a mesma lógica das farpas (A7) e do gecko (A8), em escala de textura impressa (0,2–0,4 mm).

Fonte: https://pmc.ncbi.nlm.nih.gov/articles/PMC5852455

### A6. Velcro (carrapicho) e 3M Dual Lock (cabeças de cogumelo)

- **Carrapicho/Velcro:** de Mestral (1941) copiou os ganchos da bardana. A junta é forte em tração normal e em cisalhamento porque milhares de enganches dividem a carga. É fraca em **descascamento (peel)** porque o peel solta poucos enganches por vez. Uma versão em aço chega a **~100 N/cm²** [fonte: Hackaday].
- **3M Dual Lock:** duas fitas idênticas com hastes de cabeça de cogumelo, **~250 hastes/pol²** (~39/cm²), engate com **"clique" audível**, tração **até 5× a do gancho-e-laço** e vida de **até 1.000 ciclos** antes de perder 50% da força [fonte: 3M]. A peça é **hermafrodita**: o mesmo perfil encaixa nele mesmo.

**Tradução:** (1) **hermafroditismo** é uma enorme vantagem para um encaixe universal, porque uma única peça encaixa em si mesma e não existe macho/fêmea; (2) cabeça de cogumelo = snap-fit em massa, onde cada haste é uma mola e o engate é estatístico, então tolera desalinhamento; (3) o ponto fraco é o peel, por isso a junta deve ser carregada em cisalhamento ou tração plana, **nunca em alavanca**.

Fontes: https://www.3m.com/3M/en_US/p/d/b40072056/ · https://hackaday.com/2018/04/19/mechanisms-hook-and-loop-fasteners · https://www.velcro.com/news-and-blog/2023/02/how-do-velcro-brand-fasteners-work/

### A7. Espinho de porco-espinho e ferrão: farpas que só entram

**Números [fonte: Cho et al., PNAS 2012, PMC3535670]:** a ponta tem farpas voltadas para trás, com **100–120 µm de comprimento**, 35–45 µm de largura e **1–5 µm de folga** entre a ponta da farpa e a haste. Resultados:
- a **força de penetração é 54% menor** que a do espinho sem farpas, porque as farpas concentram tensão e cortam ou esticam as fibras localmente;
- a **força de extração vai de 0,11 para 0,44 N (~4×)**, porque as fibras do tecido se enganchando sob as farpas e as farpas se abrem e dobram.

**Tradução:** a física exige um **meio fibroso** (tecido, MDF, compensado, papelão), onde as fibras se enganchem. Num rasgo de serra (kerf) ou num furo em MDF/compensado, uma lingueta plástica com micro-farpas para trás (passo ~0,5 mm, folga ~0,05–0,1 mm) entra fácil e resiste a sair. **Em acrílico isso não funciona** (não há fibra), então a farpa só pode ser um recurso extra, nunca a base do "universal".

Fontes: https://pmc.ncbi.nlm.nih.gov/articles/PMC3535670 · https://news.mit.edu/2012/inspiration-from-a-porcupines-quills-1210

### A8. Pés de gecko: adesão "friccional" que liga e desliga pelo ângulo

**Números [fonte: Autumn et al., "Frictional adhesion: a new angle on gecko attachment", J. Exp. Biol. 2006]:**
- A adesão **só existe quando há cisalhamento** no sentido da curvatura das cerdas. No sentido contrário não há adesão e μ ≈ 0,31.
- A razão cisalhamento:adesão é de **~2:1**, qualquer que seja a magnitude da força.
- O pé solta quando o ângulo da força resultante passa de um **ângulo crítico**: ~30° para uma seta, ~25° para um conjunto e ~25,5° para o dedo vivo.
- Um conjunto isolado de setas dá ~75 mN de cisalhamento contra ~35 mN de adesão. O modelo usa uma tensão máxima de cisalhamento de ~21 kPa.

**Tradução: o princípio mais "mágico" desta lista.** A trava é **controlada pela direção da carga**: puxar no sentido certo **aumenta** o aperto, e mudar o ângulo **solta sem força**. O equivalente mecânico em escala de chapa é a **placa inclinada** do grampo rápido (B3) ou o **came de escalada** (B2): o peso da caixa aperta a junta, e para soltar basta inclinar ou girar um pouco.

Fonte: https://scispace.com/pdf/frictional-adhesion-a-new-angle-on-gecko-attachment-4kaek4feu2.pdf (redirecionado de typeset.io)

### Síntese biomimética: seis princípios

| # | Princípio | Origem | Uso no encaixe |
|---|---|---|---|
| 1 | Lâmina elíptica 1,8:1 a 25°, laminada, falha por delaminação | *Phloeodes* | junta entre módulos do conector; impressão orientada |
| 2 | Complacente → trava rígida (folga que fecha sob carga) | tartaruga | tolerância na montagem, rigidez em uso |
| 3 | Hermafroditismo + engate estatístico | Dual Lock | uma única peça que encaixa em si mesma |
| 4 | Assimetria de força (entra fácil, sai difícil) | porco-espinho | farpas em MDF/compensado |
| 5 | Aperto que cresce com a carga e solta pelo ângulo | gecko | came / placa inclinada autoenergizante |
| 6 | Hierarquia de dentes e textura direcional | crânio, microtríquios | faces de garra com μ alto numa direção |

---

## Parte B — Adaptação "universal" à espessura (6 a 25 mm)

### B0. O problema central: curso × ângulo de autotravamento

Toda trava por atrito obedece a **tan α ≤ μ** (α = ângulo de rampa, cunha ou came; φ = arctan μ = ângulo de atrito) [fonte: Firgelli, cam clamp; mecânica de cunhas, ex. NPTEL/JoVE]. Com plástico sobre MDF, μ ≈ 0,25–0,4 **[estimativa]**, então φ ≈ 14–22°. Com fator de segurança ~2, a rampa útil fica em **α ≈ 6–10°**.

Uma **cunha linear** com α = 7° precisa de um curso s = Δt / tan α = 19 / 0,123 ≈ **155 mm** para cobrir de 6 a 25 mm, o que é inviável num conector [eng.]. Daí a conclusão-chave:

> **Uma cunha reta não cobre 6–25 mm. Há três saídas:** (1) **enrolar a rampa** numa espiral logarítmica (came de ângulo constante); (2) **separar ajuste grosso e fino**, com catraca ou degrau para o grosso e mola/cunha curta para o fino; (3) usar uma **placa inclinada sobre trilho**, que é contínua em qualquer curso.

### B1. Came excêntrico (circular)

- Autotrava se o ângulo de subida α ≤ φ. Recomenda-se α ≈ 5–10°, pois acima de ~12° o came "caminha" e abre sob vibração. O curso útil é ≈ 2e (com e = 3–6 mm tipicamente, e/R ≈ 0,1) [fonte: Firgelli].
- **Problema:** no came circular, **o ângulo de subida varia** ao longo da volta: é zero nos pontos mortos e máximo a 90°. Só um trecho curto do curso é seguro. Cobre ~6 mm, não 19 mm.
- **Vibração:** a vibração reduz a força normal por instantes e o came volta. A correção é aumentar μ (pastilha emborrachada) ou reduzir α em 2–3°.
- Ajuste: **contínuo**, mas com faixa curta.

Fonte: https://www.firgelliauto.com/en-fr/blogs/mechanisms/cam-clamp

### B2. Came de espiral logarítmica (o "Friend" de escalada) — contínuo e de ângulo constante

- Numa espiral logarítmica r = r₀·e^(θ·tan α), o ângulo entre o raio e a normal à superfície é **constante** em toda a volta [eng.]. Os cames de escalada (Friends, Jardine) usam isso com ângulo de came de **~13,75°**: o came morde fendas de largura qualquer dentro da faixa, **sempre com o mesmo fator de segurança**, e **a carga aperta mais** (autoenergização) [eng., fato conhecido do projeto dos cames de escalada].
- **Conta para 6–25 mm [eng.]:** com dois cames opostos, cada um cobre Δr = 9,5 mm. Com α = 8° (tan = 0,14) e 270° de rotação útil, o fator de crescimento é e^(4,71·0,14) ≈ 1,94, então r₀ ≈ 10 mm e r_máx ≈ 19,5 mm. **O mecanismo cabe num corpo de ~45 mm.** Com um came só: r₀ ≈ 20 mm e r_máx ≈ 39 mm.
- Uma mola de torção (ou espiral impressa em living hinge) mantém o came sempre encostado. Isso dá **pré-carga permanente**, que é o que impede o "caminhar" sob vibração.
- Ajuste: **contínuo** em toda a faixa. É a solução mais "universal" encontrada.

### B3. Placa inclinada sobre barra (grampo rápido "quick-grip", sargento de correr, sash clamp)

- Uma placa com furo um pouco maior que a barra fica livre quando perpendicular. Quando a carga a inclina, as duas arestas do furo mordem a barra em pontos opostos (efeito "gaveta emperrada").
- **Condição de trava [fonte: Physics Forums, derivação de jambaugh]:** μ ≥ sen β / (2h₁/h₂ + 1), onde β é a inclinação da placa, h₁ a distância do pivô à linha de carga e h₂ a separação dos pontos de contato. **Exemplo:** com h₁ = 20 mm, h₂ = 40 mm e β = 5°, μ_mín ≈ **0,044**. Mesmo plástico liso trava, com fator de segurança de 5 a 10.
- Ajuste **contínuo em qualquer curso**, limitado só pelo comprimento da barra. Solta-se empurrando a placa de volta à perpendicular, o que é **exatamente o "descolar pelo ângulo" do gecko**.
- **Vibração:** a mola de inclinação mantém a mordida; sob carga reversa a trava pode aliviar. A combinação com uma mola de pressão (pré-carga) resolve.

Fontes: https://www.physicsforums.com/threads/quick-clamp-wedge-friction-lock-calculation.950882/ · https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9211635 (Self-adjusting bar clamp) · https://patents.justia.com/patents-by-us-classification/269/169 (classe US 269/169, "cant lock")

### B4. Cunha deslizante e cunhas opostas

- A autotrava exige α ≤ φ por face com atrito. Com atrito nas duas faces, a cunha aceita até ~2φ [eng.]. Uma **cunha dupla oposta** (duas cunhas deslizando uma contra a outra) mantém as faces de aperto paralelas, como o parafuso de calço de caixilho.
- O curso é longo (ver B0). Serve como **ajuste fino** de 1–3 mm sobre um degrau grosso, não como solução para a faixa inteira.

Fontes: https://archive.nptel.ac.in/content/storage2/courses/112105164/lec16.pdf · https://www.jove.com/science-education/v/14317/wedges

### B5. Catraca linear (abraçadeira de nylon / zip tie)

- **Física:** uma lingueta (pawl) flexível no cabeçote desliza sobre a rampa dos dentes num sentido e encosta na face reta no outro. A geometria da lingueta é escolhida para que a tração **a gire para dentro dos dentes**, então a trava se **autoenergiza**: mais força, mais engate [eng.; patentes US 5,642,554, US 4,009,509, US 7,017,237].
- Ajuste **por degraus** de passo p (tipicamente ~1–1,5 mm). O erro máximo de aperto é p.
- **Vernier:** com n linguetas defasadas de p/n, a resolução vira p/n. Com p = 1,5 mm e 3 linguetas, a resolução é 0,5 mm, mantendo dentes robustos [eng.].
- **Vibração:** é trava **positiva** (geométrica, não depende de atrito), então **não caminha**. Sozinha, porém, tem folga de até um passo, que vira chocalho. **A solução é pôr uma mola em série com complacência ≥ p/n**: a catraca segura e a mola elimina a folga.
- Liberação: lingueta com "orelha" para empurrar (abraçadeira reutilizável).

Fontes: https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5642554 · https://patents.google.com/patent/US4009509A/show.php · https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7017237

### B6. Embreagens de rolete, esfera e sprag (trava de atrito unidirecional)

- **Rolete/esfera em rampa:** a esfera é empurrada por mola para uma fresta em cunha. Se a peça tenta sair, a esfera rola para a parte estreita e trava. Para entrar, a esfera rola para a parte larga. A trava é **contínua**, nas duas direções se houver duas rampas, mas como a rampa é curta a faixa é de poucos mm. Esse é o princípio de grampos de cabo e "cam cleats".
- **Sprag:** peças em "8" inclinadas entre duas pistas. A inclinação aumenta com o deslocamento e o próprio desgaste é compensado.
- Para chapas, é uma boa **trava fina** (≤ 3 mm). Em plástico há o problema de **indentação/creep** do rolete em MDF, porque a pressão de contato é alta. Uma esfera de aço sobre acrílico pode trincar o acrílico.

Fontes: https://www.firgelliauto.com/blogs/mechanisms/overrunning-clutch · https://patents.google.com/patent/US9810272 · https://www.gmn.de/en/freewheel-clutches/components/sprags/

### B7. Molas de lâmina em série / grampos de mola (vidro, espelho, mesa de ping-pong)

- **Prendedores de vidro e espelho:** a faixa de cada modelo é estreita (ex.: 8–10 mm) e há pastilhas de borracha intercambiáveis. Há um parafuso de aperto e uma **pastilha elastomérica que absorve a tolerância**. O ajuste é **por kit**, não universal [fonte: anúncios de clamp de prateleira de vidro, ex. Uxcell 8–10 mm].
- **Clamp de rede de ping-pong:** existe em versão de **mola** (abre com a mão e morde) e de **parafuso** (contínuo, faixa típica de até ~50 mm). A versão de mola tem faixa curta. **[Faixa de espessura não verificada; limite de busca atingido.]**
- **Lâminas em série:** N lâminas finas, cada uma com flecha curta, empilhadas para somar curso. A rigidez cai com 1/N. Dá uma **pré-carga quase constante** num curso longo, que é útil para manter aperto sem regular.
- **Grampos de estante metálica (boltless/rebite em fechadura):** o grampo se encaixa num furo em "fechadura" e a carga vertical o empurra para baixo e o trava. É **gravidade autoenergizando**, o mesmo princípio do gecko e da placa inclinada.

Fontes: https://www.walmart.com/ip/Uxcell-Glass-Shelf-Bracket-Clamp-Clip-Support-Screws-fit-8mm-10mm-0-31-0-39-Thickness-Shelves-Bathroom-Holder-Gold/13188315824 · https://cdn.shopify.com/s/files/1/0202/8109/8340/files/Table_Tennis_Spring_Clamp_Net_Set.pdf

### B8. Vibração: o que solta e o que não solta

- **O mecanismo do afrouxamento (teste Junker):** um escorregamento transversal repetido zera o atrito por instantes, e qualquer componente da força ao longo da rampa faz a trava "andar" para trás. Por isso **toda trava só de atrito pode caminhar**, e caminha mais quanto mais perto α estiver de φ [fonte: Junker test, Hackaday; Firgelli].
- **O que resiste:**
  - **trava positiva** (dente, catraca, cogumelo, sutura interdigitada);
  - **trava de atrito com pré-carga de mola permanente** (came com mola, placa inclinada com mola);
  - **α bem abaixo de φ** (FS ≥ 2);
  - **trava autoenergizante**, em que a carga de serviço empurra no sentido de fechar.
- **Melhor combinação:** **positiva no grosso + mola/atrito no fino**, ou **came log-espiral com mola**.

Fontes: https://hackaday.com/2017/06/08/nuts-and-bolts-keeping-it-tight · https://www.mattech-journal.org/articles/mattech/full_html/2018/03/mt170052/mt170052.html

### Tabela de mecanismos

| Mecanismo | Faixa | Ajuste | Aguenta vibração? | Cabe num conector? |
|---|---|---|---|---|
| Came circular | ~2e (≈6 mm) | contínuo | médio (precisa de α ≤ 8° + mola) | sim |
| **Came log-espiral** | **6–25 mm com 2 cames** | **contínuo, FS constante** | **bom com mola** | **sim (~45 mm)** |
| **Placa inclinada / trilho** | **qualquer** | **contínuo** | bom com mola | sim, se houver trilho |
| Cunha linear | curta (curso ≈ 8× Δt) | contínuo | médio | só como ajuste fino |
| **Catraca + mola em série** | **qualquer** | **degrau p/n + mola = efetivamente contínuo** | **excelente** | sim |
| Rolete/esfera em rampa | ≤ 3 mm | contínuo | bom | ajuste fino |
| Mola/pastilha (vidro) | 1–2 mm por kit | kit | bom | não universal |

---

## Parte C — Cinco conceitos de Encaixe Universal

### Conceito 1 — **"Friend": nó de canto com cames log-espirais**
- **Geometria:** corpo em L (ou nó de 3 vias) de ~45 × 45 mm, com uma "boca" de 25 mm por chapa. Em cada boca há um **par de cames log-espirais opostos** (r₀ ≈ 10 mm, r_máx ≈ 19,5 mm, α = 8°) sobre pinos, com uma **mola de torção impressa** (espiral de living hinge) que os fecha.
- **Física:** a chapa entra empurrando os cames, que giram para fora. Ao tentar sair, o atrito gira os cames para dentro e a força normal cresce com a carga (autoenergização, como o Friend e como o gecko). O ângulo constante de 8° dá FS ≈ 2–3 em qualquer espessura entre 6 e 25 mm com μ ≈ 0,3 **[estimativa]**. As faces dos cames recebem uma serrilha direcional de microtríquio (0,3 mm) para elevar μ.
- **Soltar:** um gatilho puxa os dois cames juntos, como no Friend.
- **Efeito "mágico":** você enfia a chapa e ela não sai mais; aperta o gatilho e ela cai.

### Conceito 2 — **"Élitro": conector hermafrodita de lâminas elípticas laminadas**
- **Geometria:** uma única peça-módulo que **encaixa em outra igual** (hermafrodita, à Dual Lock). A borda de união tem **3–4 lâminas elípticas 1,8:1 com flancos a 25°**, que deslizam uma na outra lateralmente (cauda de andorinha curva). Cada módulo tem a garra de chapa (Conceito 1 ou 3).
- **Física:** a sutura transfere cisalhamento e tração. Impressa com as camadas paralelas à junta, ela **falha por delaminação progressiva, não por fratura do pescoço** (Rivera 2020: ~2× energia absorvida). É uma caixa que "cede sem quebrar" quando cai.
- **Uso:** forma cantos, tês e cruzes combinando módulos iguais, o que permite **um só molde**.

### Conceito 3 — **"Abraçadeira Vernier": garra de catraca + mola em série**
- **Geometria:** um mordente fixo e um mordente deslizante com **cremalheira de passo 1,5 mm**. O corpo tem **3 linguetas defasadas de 0,5 mm**, e o mordente móvel tem uma **almofada-mola** (lâmina em S ou TPU) com curso ≥ 0,8 mm. Faixa de 6 a 25 mm.
- **Física:** a catraca é trava positiva autoenergizante e não caminha na vibração. A mola elimina a folga residual de ≤ 0,5 mm e mantém a pré-carga, como na carapaça de tartaruga (complacente e depois rígida). Aperta-se com o polegar, clique-clique, como uma abraçadeira.
- **Soltar:** um botão levanta as 3 linguetas juntas.

### Conceito 4 — **"Gecko": placa inclinada sobre trilho**
- **Geometria:** um trilho quadrado de 6 × 6 mm (nylon com fibra de vidro, ou haste de aço embutida) atravessa o corpo. A **placa-trava** tem 3 mm de espessura, um furo com ~0,3 mm de folga e uma mola que a inclina β ≈ 5°. A geometria usa h₂ ≈ 2·h₁.
- **Física:** pela condição μ ≥ sen β/(2h₁/h₂+1), μ_mín ≈ 0,04. Qualquer plástico trava com FS > 5. A trava é **contínua em qualquer espessura** que o trilho permitir, e a carga da caixa (peso, tração) aumenta a mordida.
- **Soltar:** um toque endireita a placa, como o pé de gecko que solta ao mudar de ângulo.
- **Bônus:** dá para encadear chapas grossas e finas no mesmo conector.

### Conceito 5 — **"Ouriço-tartaruga": clipe de rasgo para MDF/compensado (variante de baixo custo)**
- **Geometria:** uma lingueta de 3 mm entra num rasgo de serra ou fresa de 3,2 mm na borda da chapa. Ela tem **micro-farpas para trás** (passo 0,5 mm, altura 0,15 mm) e **dentes de sutura com folga e uma ponte elástica**. A faixa de espessura é coberta por uma **aba de garra em espiral** (Conceito 1 simplificado) no outro lado.
- **Física:** pelo modelo do porco-espinho, a farpa reduz a força de entrada (~−50%) e multiplica a de saída (~4×) **em materiais fibrosos**. Os dentes com folga dão a rigidez "que trava sob carga" da tartaruga.
- **Limite:** não funciona em acrílico (não há fibra), então serve como opção, não como base.

### Recomendação desta frente
A combinação com maior chance de ser "genial e elegante" é **o Conceito 1 (came log-espiral, contínuo, autoenergizante) num módulo hermafrodita do Conceito 2 (sutura de élitro)**. Isso dá uma peça só, que serve de 6 a 25 mm sem regulagem, aperta mais quanto mais se puxa e solta com um gatilho. O Conceito 3 é a alternativa mais robusta à vibração e mais barata de injetar.

**Validar em protótipo:**
1. μ real de PETG/PLA/nylon sobre MDF, compensado e acrílico, liso e texturizado;
2. creep do plástico sob pré-carga constante (a mola perde força em PLA, então usar PETG, nylon ou mola metálica);
3. indentação do came em MDF macio;
4. teste de vibração de bancada da caixa montada.
