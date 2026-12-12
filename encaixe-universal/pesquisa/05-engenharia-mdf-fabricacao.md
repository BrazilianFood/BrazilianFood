# 05 — Engenharia: MDF, fabricação do conector, cargas e fluência

**Escopo.** Base numérica para as fichas técnicas do "Encaixe Universal": propriedades das chapas, processos de fabricação do conector, cargas de projeto em caixas e nichos, e o afrouxamento de uniões por pressão ao longo do tempo. Termina com um exemplo resolvido: conector de canto em caixa de MDF 15 mm.

**Como ler a confiabilidade.** Cada número leva uma marca de origem:
- **[F]**: fonte consultada nesta pesquisa (URL ao lado).
- **[L]**: valor clássico de literatura ou de engenharia que não foi conferido aqui. Confirmar antes de publicar.
- **[E]**: estimativa minha, para dimensionamento preliminar. Validar com ensaio.

> Limitação: a cota de busca na web acabou no meio do trabalho. Alguns itens (fluência de PP/POM, PA12, moldes) ficaram como [L] ou [E]. Os PDFs das normas EN 16122/EN 14749 são pagos, então as cargas de ensaio dessas normas aparecem como [L].

---

## 1. Chapas

### 1.1 MDF: requisitos e valores reais

Requisitos mínimos da **ABNT NBR 15316-2** (MDF), conforme as fichas técnicas dos fabricantes. As tabelas das fichas vieram com a formatação embaralhada, então a ligação faixa→valor foi inferida e há pequenas divergências entre fabricantes.

| Espessura (mm) | 6 | 9 | 12 | 15–18 | 25 |
|---|---|---|---|---|---|
| Tração perpendicular / ligação interna (IB), mín. (MPa) | 0,65 | 0,65 | 0,60 | 0,55 | 0,55 |
| Flexão estática (MOR), mín. (MPa) | 23 | 23 | 22 | 20 | 17–18 |
| Módulo de elasticidade (MOE), mín. (MPa) | — | 2.700 | 2.500 | 2.200 | 2.100 |
| Inchamento 24 h, máx. (%) | 30 | 17 | 15 | 12 | 10 |
| Densidade nominal Arauco (kg/m³, ±7%) | 770 | 700 | 690 | 690 | 670 |

Fontes [F]: [Arauco Melamina MDF 2024](https://arauco-qas.arauco.com/brasil/wp-content/uploads/sites/17/2024/05/ARAUCO-MELAMINA-MDF-1-1-2024.pdf), [Ficha MDF Trupan Arauco 2024](https://arauco-qas.arauco.com/brasil/wp-content/uploads/sites/17/2024/05/FICHA-TECNICA-MDF-TRUPAN-ARAUCO-2024.pdf), [Berneck HDF/MDF 2025, NBR 15316-2:2024](https://www.berneck.com.br/uploads/Ficha_Tecnica_HDF_e_MDF_Portugues_2025_3fc54fffed.pdf).

**Tolerâncias e demais requisitos [F]:**
- Espessura: **±0,2 mm até 19 mm** e **±0,3 mm acima de 19 mm**, pela NBR 15316-2, igual à EN 622-1 ([mdf-info.eu](https://mdf-info.eu/technical/assessing-properties)).
- Densidade: ±7% dentro da chapa.
- Esquadro: ≤ 2 mm/m. Retilineidade: ≤ 1,5 mm/m.
- Umidade de fábrica: 4–11%.
- Espessuras comerciais BP no Brasil: 6, 9, 12, 15, 18 e 25 mm (Arauco, formato 2.750 × 1.850).

**O que MDF de boa qualidade entrega na prática [F].** [Dettmer et al., BioResources 10(3)](https://bioresources.cnr.ncsu.edu/BioRes_10/BioRes_10_3_6032_Dettmer_S_Prop_Compar_North_American_Manuf_MDF_Pt2_7080.pdf) mediu MDF de cinco fabricantes norte-americanos:
- IB: 0,50–0,87 MPa.
- MOR: 20–32 MPa.
- MOE: 2,7–3,5 GPa.
- Densidade média: 665–715 kg/m³.

O **perfil de densidade** é o dado que mais importa para um clipe: as **faces chegam a 950–1.125 kg/m³** e o **miolo fica em 670–715 kg/m³**. Consequências:
- A face é dura e lisa.
- O topo (borda) expõe o miolo poroso. Ali a pressão local esmaga com mais facilidade e um dente de garra "morde" mais, mas o miolo também se desagrega mais fácil.

**Arrancamento de parafuso (EN 320) [F]:**

| Fonte | Face (N) | Topo (N) |
|---|---|---|
| Requisito EN (mdf-info.eu) | ≥ 1.000 | 700–950 |
| Ficha de MDF melamínico 18 mm (EN 320) | ≥ 1.000 | ≥ 900 |
| Dettmer et al. (médias de 5 fabricantes) | 1.200–1.540 | 1.030–1.460 |
| Redalyc 48564750010 (MDF 18 mm, parafuso Ø3,5–4,0, seco) | 1.048–2.076 | 335–1.634 |
| Mesmo estudo, após imersão em água | 695–1.018 | **79–767** |
| hrcak 312962 (MDF 3 camadas) | 650–790 | 490–585 |

Fontes da tabela: [mdf-info.eu](https://mdf-info.eu/technical/assessing-properties), [ficha MDF melamínico 18 mm](https://cdn.shopify.com/s/files/1/2351/4735/files/Melamine-MDF-Panel-18mm.pdf), [Dettmer et al.](https://bioresources.cnr.ncsu.edu/BioRes_10/BioRes_10_3_6032_Dettmer_S_Prop_Compar_North_American_Manuf_MDF_Pt2_7080.pdf), [Redalyc](https://www.redalyc.org/journal/485/48564750010/48564750010.pdf), [hrcak](https://hrcak.srce.hr/file/312962).

Leitura para o projeto:
- No topo, o valor cai muito e varia mais. **Com umidade, o topo pode perder até 90%.**
- Distâncias mínimas: **12 mm da borda e 25 mm do canto na face**. **No topo, 70 mm do canto.**
- Furo-piloto com 85–95% do diâmetro de núcleo, segundo o [mdf-info.eu/screwing](https://mdf-info.eu/using-mdf/fixing/screwing).

Para o encaixe isto vira uma regra: **qualquer elemento que entre no topo do MDF (pino, aleta, garra) é o elo fraco.** Prefira agarrar ou apoiar na face.

**Esmagamento local (bearing) [L/E].** Não achei valor publicado de compressão perpendicular para MDF. Para pré-dimensionar:
- **Face: 4–6 MPa admissível de longa duração [E].** A resistência última de curta duração fica na ordem de 10–20 MPa [L], porque a face densa resiste bem. Aplique kmod = 0,2–0,4 (ver §4).
- **Topo: 2–3 MPa admissível [E].** O miolo é menos denso e se separa em camadas por cunha. Uma garra no topo funciona como cunha e abre a chapa contra o IB, que vale só ~0,55 MPa.
- **Garras com dentes:** a pressão de contato no dente passa do limite e o MDF esmaga localmente até a área crescer. Isso é perda de pré-carga permanente (deformação plástica), não fluência.

**Umidade [F/L]:**
- Inchamento máximo em 24 h de imersão: 12% para chapa de 15–18 mm [F]. MDF comum (não RU) é intolerante a água.
- Expansão linear medida: 0,16–0,27% (Dettmer) [F].
- Equilíbrio higroscópico: ~6% a 35% UR e ~13% a 85% UR ([mdf-info](https://mdf-info.eu/technical/assessing-properties)) [F].
- Espessura entre 35% e 85% UR: varia na ordem de **2–5% [L]**, ou seja, **0,3–0,7 mm numa chapa de 15 mm**. Em ciclos de umidade, isso supera a tolerância de fábrica.

**BP / melamina: espessura real.**
- O substrato tem ±0,2 mm. Cada lado recebe papel melamínico de baixa pressão, com algo como 0,1–0,2 mm [L].
- O resultado é o que marceneiros relatam: **"18 mm" BP medindo 18,2–18,5 mm**, e "15 mm" medindo 15,2–15,4 mm.
- As fichas consultadas não publicam uma tolerância específica para BP.
- **Recomendação:** o encaixe deve tolerar a faixa **t_nom −0,3 / +0,6 mm** sem ferramenta, para cobrir tolerância, revestimento e umidade.

### 1.2 MDP (aglomerado), resumo [F]

Requisitos da [ficha Berneck MDP 2025](https://www.berneck.com.br/uploads/Ficha_Tecnica_MDP_Portugues_2025_ff07a057c1.pdf) para 13–20 mm:
- IB ≥ 0,35 MPa
- MOR ≥ 11 MPa
- MOE ≥ 1.600 MPa
- Inchamento ≤ 22%
- Espessura ±0,3 mm

O IB é cerca de 35% menor que o do MDF, e o topo é grosseiro e esfarela. Garras no topo de MDP são **desaconselhadas**: só abraçar ou apoiar na face.

### 1.3 Compensado, resumo [L/F]
- Muito mais tenaz que MDF no topo. Fluência baixa: kdef = 0,8 contra 2,25 do MDF ([EC5, tabela 9.1](https://www.universityofgalway.ie/media/timberengineeringresearchgroup/Design-of-timber-structures_Volume2_Rules-and-formulas-according-to-Eurocode-5.pdf)) [F].
- Espessura pouco confiável: EN 315 dá ±(0,2 + 0,03·t) para lixado, ou seja ±0,65 mm em 15 mm [L].
- No Brasil, compensado "15" vendido como 14 mm é comum [E].
- Há variação local por emendas de lâmina.

### 1.4 Acrílico (PMMA) [F/L]
- **Acrílico cast tem tolerância enorme**, pela ISO 7823-1 ([Acrylite](https://www.acrylite.co/technology-center/cast-thickness-tolerance/)) [F]:
  - 3 mm nominal = 2,3–3,7 mm
  - 6 mm = 5,0–7,0 mm
  - 9 mm = 7,7–10,3 mm
- O extrudado é bem mais uniforme, ±5–10% [L].
- Conclusão: o encaixe precisa de **complacência real** (mola), não de folga fixa, ou então de insertos/calços por espessura.
- **Fissuração por tensão (crazing) [L]:**
  - O PMMA desenvolve microfissuras sob tensão de tração sustentada, sobretudo na presença de álcool, acetona, limpadores com solvente e alguns plastificantes.
  - Bordas cortadas a laser têm tensão residual.
  - Na ficha: evitar garra com dente ou ponta, distribuir a pressão (≥ 20 mm²/N como regra conservadora [E]), não usar PVC flexível plastificado nem TPU com plastificante em contato, e não limpar com álcool.
  - Tensão sustentada no acrílico ≤ 5–7 MPa [L]; recozer peças cortadas a laser se forem receber clipe.

---

## 2. Fabricação do conector

### 2.1 Impressão FDM

**Folgas, para uma impressora calibrada tipo Prusa MK4 ([UF makerspace](https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/), [zbotic](https://zbotic.in/3d-printing-tolerances-designing-gaps-for-press-fits-threads-and-snap-fits/)) [F]:**

| Ajuste | Folga ou interferência (diametral/total) |
|---|---|
| Solto (tampas) | +0,30–0,40 mm |
| Deslizante padrão (abas, trilhos) | +0,20–0,25 mm |
| Justo / localizador | +0,15–0,20 mm |
| Pressão leve, peça impressa | −0,1 a −0,2 mm |
| Garra de snap: folga do braço | 0,2–0,3 mm |
| Snap: profundidade do dente | 0,5–1,5 mm; braço PETG 1,5–2,5 mm de espessura e 5–15 mm de comprimento; raio de raiz ≥ 0,5 mm |

As referências recomendam **projetar com complacência (braços flexíveis, chanfros de entrada) em vez de perseguir tolerância fina**. Para MDF isso é ainda mais válido, porque a chapa varia ±0,3 a +0,6 mm.

**Anisotropia.** A resistência à tração entre camadas (eixo Z) fica tipicamente em **30–70% da resistência no plano** [L], conforme material, temperatura, altura de camada e ventilação. Exemplo extremo [F]: no Ultem 1010, o Z deu **29,8%** da horizontal e subiu para 82,8% com pré-aquecimento a laser ([Han et al., NSF PAR](https://par.nsf.gov/servlets/purl/10162227)). O DoITPoMS diz que Z é "significativamente mais fraco" ([link](https://www.doitpoms.ac.uk/tlplib/add_manuf/fdm.php)).

Regras de orientação para clipes:
1. O braço flexível deve ficar **deitado no plano XY**, com os filetes ao longo do braço, para que a tensão de flexão seja paralela ao filamento. **Nunca imprimir o braço "em pé"**: a raiz rompe na linha de camada.
2. Faça a raiz do braço com raio ≥ 0,5–1 mm e de 3 a 4 perímetros. Use 100% de preenchimento nas regiões de mola.
3. Em canto em L, imprima a peça deitada para que as duas abas fiquem em XY. Se uma aba precisar subir em Z, coloque uma nervura diagonal (gusset) para que o momento não abra as camadas.
4. Materiais:
   - **PLA:** flui (creep) muito já a 40–50 °C, sendo Tg ≈ 55–60 °C. Ruim para pré-carga permanente e para carro, sol ou janela [L].
   - **PETG:** melhor equilíbrio para protótipo.
   - **ABS/ASA:** bom.
   - **PA (nylon):** o melhor para mola, mas absorve umidade e varia.
   - Para projeto, use σ_adm de longa duração ≈ 15–25% da tensão de ruptura no plano, e ainda × 0,5 se a carga atravessar camadas [E].

### 2.2 SLS / MJF PA12 [L]
- Datasheets da HP/Materialise/Protolabs: tração ~48 MPa, E ~1,7–1,9 GPa, alongamento 15–20% em XY e um pouco menor em Z ([fichas listadas](https://www.materialise.com/en/manufacturing/materials/pa-12-mjf)).
- **Quase isotrópico.** É o melhor processo aditivo para snap-fits e garras: aguenta deformação de 3–5% de curta duração e tem boa fadiga.
- Rugosidade alta (Ra ~6–10 µm): o atrito com melamina sobe, o que ajuda a fixação.
- Custo no Brasil (serviço): ~R$ 15–40 por peça pequena em lote [E].
- Faz sentido para pré-série de 50–1.000 peças.

### 2.3 Resina (SLA/DLP) [L]
- Ótima precisão (±0,05 mm) e bom acabamento.
- Resinas "standard" são frágeis (alongamento 2–6%) e fluem sob carga sustentada.
- Para clipes, só resinas "tough/durable", tipo PP-like. Não recomendado para pré-carga permanente.

### 2.4 Moldagem por injeção

**Regras de projeto ([Protolabs](https://protolabs.com/services/injection-molding/plastic-injection-molding/design-guidelines)) [F]:**
- Espessura de parede recomendada:
  - ABS: 1,1–3,6 mm
  - PP: 0,9–3,8 mm
  - POM: 0,8–3,0 mm
  - PA: 0,8–2,9 mm
  - PC: 1,0–3,8 mm
- **Parede uniforme**; nervura com ~50–60% da parede [L].
- **Ângulo de saída:** 0,5° mínimo, **2° para a maioria dos casos**, 3° em fechamento (shut-off) e textura leve, ≥ 5° em textura média.
- **Rebaixos (undercuts):** o dente de snap e a garra voltada para dentro exigem gaveta (side action), pino lateral, extrator inclinado (lifter) ou "pass-through core". Esta última solução é uma janela no fundo que permite formar o dente sem gaveta, e é a preferida para baratear.
- Cada gaveta acrescenta custo e prazo, tipicamente +10–30% no molde [E].

**Custos (Brasil):**
- TCC UTFPR 2021 ([PDF](https://repositorio.utfpr.edu.br/jspui/bitstream/1/27798/1/analiseinjecaoeimpressao3d.pdf)) [F]: 4 moldes de aço 1020 para peças pequenas de ABS custaram **R$ 61.858**, ou seja **≈ R$ 15.500 por molde simples**. O material da peça ficou na casa de R$ 0,40–1,60 e a energia em ~R$ 0,79 por ciclo. O trabalho tem inconsistências internas: usar só como ordem de grandeza.
- Faixas de mercado [E]:
  - Molde simples de 1 cavidade, sem gaveta, em P20 ou alumínio: **R$ 15–40 mil**.
  - Com 1–2 gavetas ou 2–4 cavidades: **R$ 40–100 mil**.
  - Peça de 10–20 g em PP/POM: **R$ 0,30–1,00** em lote de 10 mil ou mais.
  - Ponto de equilíbrio contra FDM: alguns milhares de peças.

**Materiais para o conector:**
- **PP copolímero:** dobradiça viva, barato, tolerante a deformação de até ~5–8% de curta duração [L]. Mas tem fluência alta.
- **POM (acetal):** melhor mola, atrito baixo (0,2–0,35 contra aço) e fluência moderada. A melhor escolha para clipe com pré-carga.
- **PA6 / PA66 com 15–30% de fibra de vidro:** rígido para cantos estruturais, mas absorve umidade.
- **ABS:** rígido, fácil, aceita deformação de ~2% em snap [L].

### 2.5 Corte a laser 2D (acrílico, POM) [L]
- **POM** em chapa de 2–6 mm cortado a laser gera clipes planos com boa mola.
  - **Atenção:** o corte libera formaldeído. Exige exaustão adequada.
  - A borda fica levemente fundida, sem trincas.
- **Acrílico** corta muito bem, mas é **frágil para mola**: deformação de snap ≤ ~1,5% de curta duração e sujeito a crazing. Serve para peças de apoio e travas sem flexão (cunhas, chavetas), não para garras.
- Vantagem do processo: custo zero de ferramental e geometria paramétrica por espessura de chapa (um arquivo por espessura nominal e real).

---

## 3. Cargas de projeto em caixas e nichos

### 3.1 Cargas típicas
- **Livros:** 9–18 kg por pé linear, ou seja **30–60 kg/m**. Para biblioteca usa-se 35 lb/ft ≈ **52 kg/m** ([Sagulator](https://woodbin.com/calcs/sagulator/), [JLC](https://www.jlconline.com/wp-content/uploads/sites/4/1995/practical-engineering-down-with-sagging-shelves-tcm96-1152873.pdf)) [F]. Uma prateleira de 60 cm recebe 20–30 kg.
- **Latas e mantimentos:** até 60 lb/ft ≈ 90 kg/m [F].
- **Flecha admissível:** ≤ 1,7 mm/m, ou L/400 [F]. Com o tempo, a flecha aumenta ~50% em madeira [F] e muito mais em MDF (kdef = 2,25, ou seja ×3,25; §4).
- **Normas de móveis:**
  - Ensaios: **EN 16122** (armazenamento, métodos de ensaio) e **ISO 7170:2021** (métodos; cargas sugeridas no Anexo B).
  - Requisitos: EN 14749 (doméstico e cozinha) e EN 16121 (não doméstico).
  - No Brasil, do CB-15: **NBR 14033** (armários de cozinha), **NBR 13961** e **NBR 14109** (armários de escritório: estabilidade, resistência e durabilidade) ([normas.com.br](https://normas.com.br/visualizar/abnt-nbr-nm/10827/abnt-nbr14109-moveis-para-escritorio-armarios-ensaios-de-estabilidade-resistencia-e-durabilidade)).
  - Não encontrei a "NBR 15860" como norma de armários. A numeração parece ser de berços infantis: verificar.
  - Carga de prateleira usual nos ensaios europeus: **~1,5 kg/dm²** de área de prateleira [L, conferir na norma]. Uma prateleira de 60 × 30 cm dá 18 dm², ou seja **~27 kg ≈ 265 N**.
  - Os ensaios também incluem força horizontal na estrutura (racking), carga vertical no tampo, tombamento e durabilidade cíclica.

### 3.2 Como a carga chega ao conector

**Cisalhamento vertical.** Uma prateleira ou fundo com carga total W, apoiada em n conectores, dá a cada um:

V = W / n (com n = 4: dois por lateral).

**Momento de engaste.** Só existe se a união for rígida. Num encaixe real ela é semirrígida, então dimensione o conector como **articulado para carga vertical**, com a prateleira se apoiando nele por **forma** (ressalto ou dente), não por atrito.

**Racking: por que uma caixa sem fundo vira paralelogramo.**
- Um quadro de 4 barras com 4 articulações é um **mecanismo**: tem 1 grau de liberdade e rigidez zero ao cisalhamento.
- Toda a rigidez ao racking vem da rigidez rotacional dos cantos (k_θ) ou de um **painel de cisalhamento** (fundo).
- Num pórtico fechado com membros rígidos e força horizontal H no topo de uma caixa de altura h, cada canto recebe aproximadamente:

  **M_canto ≈ H·h / 4**

  e o deslocamento lateral fica em

  **Δ ≈ θ·h = (H·h/4)·h / k_θ** (com os 4 cantos em série na mesma rotação).

- Qualquer **folga** no encaixe vira rotação livre: θ_folga ≈ folga / braço. Por exemplo, 0,2 mm de folga num braço de 30 mm dá θ = 0,0067 rad, ou seja **2,7 mm de deslocamento numa caixa de 400 mm**, antes de qualquer carga. É o "bambo" que o usuário sente.
- **Um fundo resolve com folga enorme.** Um fundo de HDF de 3 mm encaixado ou fixado trabalha em cisalhamento: τ = H / (L·t) = 100 N / (400 mm × 3 mm) = 0,08 MPa, irrisório. A rigidez é ordens de grandeza maior que a de qualquer conector plástico.

**Recomendação de produto:** o sistema deve oferecer ou prever **fundo travado** (ranhura ou clipe no fundo), **diagonal/tirante** ou **cantoneira de alma alta** (gusset ≥ 60–80 mm) para caixas sem fundo. Conectores de canto pequenos dão posição e travamento, não contraventamento.

---

## 4. Fluência, relaxação e afrouxamento

### 4.1 MDF
Valores do Eurocode 5 ([tabelas, U. Galway](https://www.universityofgalway.ie/media/timberengineeringresearchgroup/Design-of-timber-structures_Volume2_Rules-and-formulas-according-to-Eurocode-5.pdf)) [F]:

| Material | kmod Permanente | kmod Longa | kmod Média | kmod Curta | kmod Instantânea | kdef (classe 1) |
|---|---|---|---|---|---|---|
| MDF (EN 622-5), classe de serviço 1 | **0,20** | 0,40 | 0,60 | 0,80 | 1,10 | **2,25** |
| Aglomerado P4/P5 | 0,30 | 0,45 | 0,65 | 0,85 | 1,10 | 2,25 |
| Compensado | 0,60 | 0,70 | 0,80 | 0,90 | 1,10 | 0,80 |

- Para carga permanente (um clipe pré-carregado, um nicho cheio), o MDF resiste a só **~20% do valor de curta duração**.
- A deformação final é u_fin = u_inst · (1 + kdef) = **3,25 × a instantânea**.
- MDF em classe de serviço 2 (úmido) não é permitido para cargas P, L e M.
- Além disso, o MDF tem **fluência mecanossortiva**: ciclos de umidade aceleram a fluência e o esmagamento sob pressão de garra. Cada ciclo de inchar e secar comprimido deixa **deformação residual (compression set)**, e a garra perde pré-carga.

### 4.2 Plásticos [L]
- Numa união por pressão com deslocamento imposto, a tensão no plástico **relaxa**. Valores típicos de ordem de grandeza a 23 °C:
  - PP perde 40–60% da tensão inicial em ~1.000 h.
  - POM e PA perdem ~25–40%.
  - PLA impresso perde mais, e muito mais acima de 40 °C.
- Use o **módulo de fluência** (aparente) do fornecedor para 1 a 10 anos: tipicamente **30–50% do módulo de curta duração** em deformação de 0,5–1%.
- **Deformação admissível em snap:**
  - Bayer/Covestro [F] ([guia snap-fit](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf)): PC 4%; PC/ABS 2,5%; PC com 20% de fibra de vidro 2%.
  - Para montagens repetidas, usar **~60%** desses valores.
  - Para mola **sob deformação permanente**, mire **ε ≤ 1–1,5%** [L].

### 4.3 Por que uniões por pressão afrouxam (soma das perdas)
Uma garra "justa" em MDF 15 mm costuma ter interferência total de ~0,2–0,3 mm. Somando as perdas típicas:

| Perda | Ordem (mm) |
|---|---|
| Esmagamento inicial de rugosidades e melamina | 0,02–0,05 |
| Relaxação do plástico (perda de força a δ constante) | equivale a 30–50% da interferência |
| Fluência e compression set do MDF sob a garra | 0,05–0,15 |
| Ciclo sazonal de espessura (UR 35↔85%) | ±0,15–0,35 |
| Tolerância de chapa e BP | −0,2 / +0,5 |

O resultado é que **uma interferência rígida de décimos de milímetro some em semanas ou meses**. E se o projeto foi feito para a chapa grossa, a peça racha ou não entra na chapa fina.

### 4.4 Como projetar para não afrouxar
1. **Encaixe positivo de forma para a carga principal.** A carga de serviço deve passar por **apoio direto** (ressalto, dente em furo, pino em furo de face, cauda de andorinha), não por atrito. Assim, o atrito e a pré-carga só eliminam folga.
2. **Mola de reserva com curso longo.** Separe as funções: a peça rígida transmite carga e uma mola (braço em balanço, arco ou lingueta) mantém a pré-carga.
   - Flecha da mola em balanço (seção retangular): F = 3·E·I·δ / L³, com I = b·t³/12.
   - Deformação na raiz: ε = 1,5·t·δ / L² (≤ 1–1,5% para regime permanente).
   - Dimensione o **curso útil δ ≥ 1,0–1,5 mm** para cobrir tolerância, BP, umidade e fluência, mantendo a força em F_min… F_max.
   - Exemplo em POM (E_creep ≈ 1.000 MPa), t = 2 mm, δ_max = 1,5 mm, ε = 1,2%: L² ≥ 1,5 × 2 × 1,5 / 0,012 = 375, então **L ≥ 19,4 mm** (use 20–22 mm).
   - Com b = 10 mm: I = 6,67 mm⁴ e F(δ = 1,5) = 3 × 1.000 × 6,67 × 1,5 / 20³ ≈ **3,8 N**. É baixo: para mais força, aumente b ou use várias linguetas. É mola de "eliminar folga", não estrutural.
3. **Cunha.** Ela converte pequeno curso axial em grande aperto transversal e **compensa a fluência ao avançar**, se algo a empurrar: gravidade, mola ou parafuso.
   - Autotravamento: tan α < μ.
   - Plástico sobre melamina: μ ≈ 0,2–0,35 [L] dá **α < 11–19°**. Use **5–8°** para travar com margem.
   - Orientar a cunha para que a **carga de serviço a aperte** (cunha "a favor da gravidade").
4. **Catraca ou dentes de reaperto:** pequenos degraus (0,3–0,5 mm) que o usuário avança com o dedo quando a união afrouxa.
5. **Garra na face, nunca cunha no topo:** pressão distribuída ≤ 4–6 MPa na face e ≤ 2–3 MPa no topo [E].
6. **Material:** para pré-carga permanente, POM > PA > ABS > PETG > PP > PLA.
7. **Ensaio de validação sugerido [E]:** ciclar 10 vezes entre 35% e 85% UR, com 3 dias por patamar, sob carga de serviço, e medir o aperto residual e a folga angular antes e depois.

---

## 5. Exemplo resolvido: conector de canto, caixa de MDF 15 mm

**Caixa (nicho):** largura 600 mm (L), profundidade 300 mm (P), altura 400 mm (h). MDF BP 15 mm, sem fundo. Quatro cantos, cada um com 2 conectores (frente e trás), num total de 8.

**Conector** (moldado em POM ou impresso em PETG):
- Peça em L com duas "luvas" em U que abraçam o topo das chapas: comprimento de abraço a = 40 mm, paredes laterais de 2,5 mm sobre as faces e profundidade de abraço de 12 mm.
- Na luva horizontal, um **ressalto de apoio** sob a chapa: projeção de 10 mm, largura de 40 mm, espessura de 4 mm.
- **Pino de Ø 6 mm** que entra 10 mm num furo de face da chapa lateral.
- Linguetas-mola eliminam folga de espessura.

### 5.1 Carga vertical (prateleira ou base)
- Carga normativa: 1,5 kg/dm² × 18 dm² ≈ 27 kg = **265 N** (equivale a ~44 kg/m de livros).
- Coeficiente de segurança γ = 2 (plástico, longa duração, uso doméstico) [E]: W_d = 530 N.
- Os dois conectores da base não carregam nada, porque a base apoia no chão. Para uma prateleira apoiada por 4 conectores: **V_d = 530 / 4 = 133 N por conector**.

**a) Só atrito (garra por pressão):**
- Para segurar por atrito: N ≥ V/μ = 133 / 0,25 = **530 N** de aperto permanente por conector.
- Uma lingueta de 4 N nunca chega lá. Uma garra rígida chegaria, mas perderia 30–60% por relaxação, além do compression set do MDF (§4.3).
- **Conclusão: não fazer.**
- Para comparação: um único parafuso 4 × 40 na face segura 1.000–1.500 N (§1.1).

**b) Ressalto de apoio (forma):**
- *Esmagamento no MDF (face inferior da prateleira):* A = 10 × 40 = 400 mm², então σ = 133 / 400 = **0,33 MPa**, muito abaixo dos 4–6 MPa admissíveis. OK.
- *Flexão do ressalto (balanço de 10 mm, carga no meio):*
  - M = 133 × 5 = 665 N·mm
  - W = b·t²/6 = 40 × 4² / 6 = 107 mm³
  - **σ = 6,2 MPa**
  - POM: ruptura ~65 MPa, admissível de longa duração ~13–16 MPa. OK.
  - PETG FDM com o ressalto em XY: admissível ~8–10 MPa. OK.
  - **PETG com o ressalto atravessando camadas** (admissível ~4–5 MPa): **NÃO OK**. Imprimir com a aba em XY ou levar t a 6 mm (σ = 2,8 MPa).
- *A carga sobe da luva para a lateral pelo pino Ø6 no furo de face:*
  - Esmagamento no MDF: A_proj = d × prof. = 6 × 10 = 60 mm², então σ = 133/60 = **2,2 MPa**. Dentro dos 4–6 MPa da face, mas o pino precisa de **10–12 mm de profundidade** (num MDF de 15 mm, deixa 3–5 mm de fundo) e furo justo.
  - Alternativa: duas aletas de apoio na face da lateral, sem furo, apertadas pela luva. Também precisam de forma, por exemplo um rebaixo fresado de 1 mm. Senão voltam a depender de atrito.
  - Cisalhamento no pino (POM): τ = 133 / (π × 3²) = **4,7 MPa**, admissível ~8–10. OK.
- **Capacidade estimada por conector**, limitada pelo ressalto em POM a 15 MPa: V_adm ≈ 15 × 107 / 5 ≈ **320 N** de longa duração, ou ~640 N de curta duração. Para a prateleira inteira (4 conectores, γ = 2): ~**65 kg distribuídos**, ou ~**110 kg/m** em 60 cm. Margem confortável para livros.

### 5.2 Racking (caixa sem fundo)
- Força lateral de uso: H = 100 N no topo (empurrão ou arrasto) [E].
- Momento por canto: M = H·h/4 = 100 × 400 / 4 = **10.000 N·mm**. Cada canto tem 2 conectores, então 5.000 N·mm por conector.
- Com braço de alavanca de 30 mm dentro da luva, a força binária é F = 5.000 / 30 ≈ **167 N** de contato nas bordas da luva.
- Pressão na face do MDF numa faixa de 5 × 40 mm (200 mm²): ≈ 0,8 MPa. OK.
- **Rigidez:**
  - Uma folga de 0,2 mm na luva dá θ ≈ 0,2/30 = 0,0067 rad, ou seja **Δ ≈ 2,7 mm de bambo livre**.
  - A deformação elástica da luva (parede de 2,5 mm de POM em flexão) é da mesma ordem.
  - Deslocamento esperado: **3–6 mm sob 100 N**. É perceptível; se a umidade abrir folga, a caixa "dança".
- **Resposta de engenharia:**
  - Para caixa de uso leve sem fundo, linguetas-mola (folga zero) e luvas longas (a ≥ 50 mm).
  - Para estante de livros, **fundo obrigatório** (HDF 3 mm ou MDF 6 mm em ranhura, ou clipes de fundo, a cada ~150 mm) ou **cantoneira-gusset** de 80 mm.

### 5.3 Arrancamento (puxar a lateral para fora)
- Pino de face, ajustado por pressão, em MDF: estimativa de 100–300 N de arrancamento [E], que cai com umidade e ciclos de montagem.
- Um **dente de travamento** (snap) na luva, sobre um rebaixo de 1 mm, dá retenção por forma.
- Força de separação do snap: W = P·(μ + tan α′)/(1 − μ·tan α′) ([guia Bayer](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf)). Com ângulo de retorno α′ = 90°, a união é não desmontável.
- Para desmontável, use α′ ≈ 35–45°.

### 5.4 Resumo do exemplo

| Modo | Solicitação (γ = 2) | Capacidade estimada | Status |
|---|---|---|---|
| Vertical por atrito | 133 N | ~25–50 N após relaxação | **Falha**: não usar |
| Vertical por ressalto (POM, t = 4) | 133 N | ~320 N | OK |
| Esmagamento MDF sob ressalto | 0,33 MPa | 4–6 MPa | OK |
| Pino Ø6 × 10 na face | 2,2 MPa | 4–6 MPa | OK (justo) |
| Racking sem fundo (H = 100 N) | Δ ≈ 3–6 mm | — | **Insuficiente para estante**: exigir fundo ou gusset |

---

## 6. Recomendações para as fichas técnicas
1. Declarar **faixa de espessura aceita** por modelo, por exemplo "MDF/MDP 15 mm: aceita 14,7–15,6 mm". Para compensado e acrílico, insertos ou calços por espessura real.
2. Declarar **carga por conector em longa duração** (ensaio de 1.000 h ou fator kmod = 0,2–0,4 sobre o resultado de curta duração) e a condição: "com fundo" ou "sem fundo".
3. Proibir ou desaconselhar: cunha ou garra no **topo** de MDP; umidade (banheiro, área externa) para MDF comum; álcool e solventes em acrílico.
4. Material: POM para produção; PETG ou PA12 (MJF) para protótipo. **PLA não**, por causa da fluência e da Tg baixa.
5. Ensaios mínimos [E]:
   - carga vertical estática até a ruptura (n ≥ 5);
   - fluência de 1.000 h a 50% da carga de ruptura;
   - racking da caixa montada com e sem fundo (deslocamento sob 100 N);
   - ciclos de umidade;
   - 10 ciclos de montagem e desmontagem.

## Fontes consultadas
- Arauco: [Melamina MDF 2024](https://arauco-qas.arauco.com/brasil/wp-content/uploads/sites/17/2024/05/ARAUCO-MELAMINA-MDF-1-1-2024.pdf) · [Ficha MDF Trupan 2024](https://arauco-qas.arauco.com/brasil/wp-content/uploads/sites/17/2024/05/FICHA-TECNICA-MDF-TRUPAN-ARAUCO-2024.pdf)
- Berneck: [HDF/MDF 2025](https://www.berneck.com.br/uploads/Ficha_Tecnica_HDF_e_MDF_Portugues_2025_3fc54fffed.pdf) · [MDP 2025](https://www.berneck.com.br/uploads/Ficha_Tecnica_MDP_Portugues_2025_ff07a057c1.pdf)
- MDF Info (EPF): [propriedades](https://mdf-info.eu/technical/assessing-properties) · [parafusamento](https://mdf-info.eu/using-mdf/fixing/screwing)
- [Dettmer et al., BioResources 10(3) 2015](https://bioresources.cnr.ncsu.edu/BioRes_10/BioRes_10_3_6032_Dettmer_S_Prop_Compar_North_American_Manuf_MDF_Pt2_7080.pdf)
- [Arrancamento face/topo, Redalyc](https://www.redalyc.org/journal/485/48564750010/48564750010.pdf) · [hrcak 312962](https://hrcak.srce.hr/file/312962) · [ficha MDF melamínico 18 mm](https://cdn.shopify.com/s/files/1/2351/4735/files/Melamine-MDF-Panel-18mm.pdf)
- [Eurocode 5, regras e fórmulas (kmod/kdef)](https://www.universityofgalway.ie/media/timberengineeringresearchgroup/Design-of-timber-structures_Volume2_Rules-and-formulas-according-to-Eurocode-5.pdf)
- [Acrylite, tolerâncias cast](https://www.acrylite.co/technology-center/cast-thickness-tolerance/)
- [UF Makerspace, tolerâncias MK4](https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/) · [zbotic, folgas FDM](https://zbotic.in/3d-printing-tolerances-designing-gaps-for-press-fits-threads-and-snap-fits/) · [Han et al., anisotropia Ultem](https://par.nsf.gov/servlets/purl/10162227) · [DoITPoMS FDM](https://www.doitpoms.ac.uk/tlplib/add_manuf/fdm.php)
- [Protolabs, diretrizes de injeção](https://protolabs.com/services/injection-molding/plastic-injection-molding/design-guidelines) · [TCC UTFPR 2021, custo injeção × 3D](https://repositorio.utfpr.edu.br/jspui/bitstream/1/27798/1/analiseinjecaoeimpressao3d.pdf)
- [Guia snap-fit Bayer (fórmulas, deformações, atrito)](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf)
- [Sagulator](https://woodbin.com/calcs/sagulator/) · [JLC, prateleiras](https://www.jlconline.com/wp-content/uploads/sites/4/1995/practical-engineering-down-with-sagging-shelves-tcm96-1152873.pdf)
- Normas, só referência sem acesso ao texto: EN 16122, EN 14749, EN 16121, [ISO 7170:2021](https://webstore.ansi.org/preview-pages/BSI/preview_30403713.pdf), [ABNT NBR 14109](https://normas.com.br/visualizar/abnt-nbr-nm/10827/abnt-nbr14109-moveis-para-escritorio-armarios-ensaios-de-estabilidade-resistencia-e-durabilidade), NBR 14033, NBR 13961
