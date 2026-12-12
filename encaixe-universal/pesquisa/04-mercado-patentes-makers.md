# 04 — Estado da arte: mercado, patentes e comunidade maker

*Pesquisa feita em dez/2026 para o projeto "Encaixe Universal".*

**Como ler as fontes.** O nível de confiança vem marcado em cada item:
- **[V]**: verificado na página citada.
- **[S]**: só o título ou trecho da busca.
- **[C]**: conhecimento geral do setor, a confirmar.

O orçamento de WebFetch acabou no meio da pesquisa. Por isso alguns itens ficaram em [S] ou [C].

**Status de patentes.** Vem da página do Google Patents, que avisa que o status "não é conclusão jurídica". Antes de lançar o produto, é preciso uma análise de liberdade de operação (FTO) feita por profissional.

---

## 1. Panorama em uma frase

O mercado se divide em quatro famílias:

1. **Ferragens de marcenaria.** São firmes e invisíveis, mas exigem usinagem e espessura mínima de 12 a 16 mm.
2. **Grampos de painel externos.** Dispensam furação, mas cada modelo serve a uma espessura só.
3. **Conectores lúdicos para papelão e foam.** São baratos e universais em ângulo, mas fracos.
4. **Peças impressas em 3D.** Cada modelo é feito para uma espessura e é "escalável" só no CAD.

**Nenhum produto atende a faixa de 3 a 25 mm com uma peça só, sem furar e sem marcar o MDF.**

---

## 2. Produtos existentes

### 2.1 Grampos ou "clamps" de painel sem furação: a família mais próxima do objetivo

| Produto | Princípio | Espessura | Preço aprox. | Fortes | Fracos |
|---|---|---|---|---|---|
| **PlayWood Connector** (Itália) [V] [Lee Valley](https://www.leevalley.com/en-us/shop/hardware/fasteners/connectors/76909-playwood-connectors), [Modulor](https://www.modulor.de/en/playwood-panel-connector-black.html) | Duas meias-conchas de plástico com fibra de vidro abraçam as duas chapas. Um parafuso com chave Allen aperta o conjunto. Existe em 90°, 105° e 150°. | 16–19 mm | US$ 3–11 o pacote de 4 (em liquidação; consta como **descontinuado** na Lee Valley) | Não fura nem cola. É reutilizável e tem visual "de design", em cores. | Serve a uma faixa estreita. Fica visível e volumoso. O aperto é pontual e marca o MDF. Descontinuado, o que indica que o negócio não se sustentou. |
| **Precious Plastic "Modular Furniture Clip"** [V] [link](https://community.preciousplastic.com/research/modular-furniture-clip) | Clone aberto do PlayWood, injetado em PP reciclado, apertado por um parafuso M8. | Original 16–19 mm. A revisão aceita **9–19 mm, mas com um parafuso diferente por espessura**. | Aberto (projeto livre) | Teste real: 85 kg num canto. PP reciclado rendeu mais que PA6 e PLA. | Apertar por dentro é chato. As nervuras dificultam a desmoldagem. Os moldes não foram publicados. |
| **Ply90** (Kickstarter, 2012) [V] [Digital Trends](https://digitaltrends.com/home/ply90-brackets-let-design-diy-furniture-plywood) | Duas peças de alumínio usinado apertadas por um parafuso, em 90°. | Compensado (a página não informa a faixa) | US$ 30 o pacote de 4 | Robusto. | **A campanha não bateu a meta.** O preço era alto e o produto metálico e industrial. |
| **Modos** (Kickstarter / BackerKit, 2014) [V] [New Atlas](https://newatlas.com/modos-modular-furniture-home/32116), [BackerKit](https://modos.backerkit.com/hosted_preorders/project_updates) | Perfis de alumínio anodizado de cerca de 2,5 cm que flexionam e comprimem a chapa ("friction fit"). Os nós são hexagonais. | 19 mm (só) | Kits de US$ 60 a 850. O pacote só de conectores custa US$ 650. | Montagem sem ferramenta, estética limpa. | Caro. Exige o compensado da própria marca. Uma espessura só. |
| **Wire-cube / "cube storage connectors"** [S] [Walmart](https://www.walmart.com/c/kp/wire-cube-connectors), [Target UbeCube](https://www.target.com/p/ubecube-12pk-snap-fit-connectors/-/A-90515808) | Clipe de plástico de 4 vias que trava arame de 4–6 mm ou painéis de PP. | Arame ou painel fino | Centavos por peça | Custo baixíssimo e escala massiva. | Bambo e feio. Não serve para chapa de madeira. |

### 2.2 Ferragens de marcenaria (industriais, com usinagem)

- **Lamello Clamex P-14 / Tenso P-14 / Divario (P-System)** [V] [Lamello](https://lamello.com/products/p-system/clamex-p-14)
  - **Princípio:** conector de plástico encaixado em ranhura em "P", cortada com fresa própria. O aperto é por alavanca, como um excêntrico, acionada por um furo de 6 mm.
  - **Espessura:** mínimo de 15 mm em topo e 18 mm em meia-esquadria.
  - **Resistência:** 1210 N de tração e 600 N de cisalhamento em MDF.
  - **Fortes:** é invisível e desmontável. É a **referência de firmeza em plástico**.
  - **Fracos:** exige a máquina Zeta P2, que custa milhares de euros. Não atende chapa fina.
- **Lockdowel** [S] [DK Hardware](https://www.dkhardware.com/lockdowel-webso1248569-back-panel-fastener-product-8215833.html): pinos de nylon com aletas "snap" que entram em furos usinados por CNC. Montagem por pressão, mas **praticamente permanente**. [C]
- **Minifix, excêntricos e cavilhas** (Häfele, Hettich) [C]: padrão do móvel planejado. Pede 12 mm ou mais (em geral 15–18 mm). A desmontagem repetida "esfarela" o MDF.
- **OVVO, Knapp, Keku** [C]: conectores ocultos (metálicos ou plásticos) para fixar painéis. Exigem usinagem precisa.

### 2.3 Papelão, foam board e estandes

- **Makedo** (Austrália, desde cerca de 2009) [V/S] [make.do](https://www.make.do/pages/using-the-makedo-tools)
  - **Princípio:** "Scru", um parafuso plástico de rosca grossa, enroscado num furo feito pela ferramenta "Safe-Saw"/punção.
  - **Material:** papelão ondulado.
  - **Fortes:** é universal em ângulo, educativo e seguro.
  - **Fracos:** a firmeza é de brinquedo e o funcionamento depende de furar a chapa.
- **Octa-Clip** [V] [STEM Supplies](https://stem-supplies.com/35-010)
  - **Princípio:** clipes plásticos com 8 ângulos fixos, mais clipes giratórios para portas.
  - **Material:** papelão, foam e compensado fino.
  - **Preço:** US$ 29,95 por 50 peças.
- **COR12 / COR13** (L e T para corflute e foam de 5–6 mm) [V] [Hang & Display](https://www.hanganddisplay.com.au/products/panel-assembly-connector-angle-joiner-cor12-cor13)
  - **Preço:** cerca de AU$ 25–34 por 100 peças, ou seja, cerca de AU$ 0,30 cada.
  - **Leitura:** prova que um **snap de espessura única** pode custar centavos.
- **Foamwerks L-Clips, cantoneiras de foam de 6 mm** [S] [Adorama](https://www.adorama.com/lgw5007.html), [MyBinding](https://www.mybinding.com/products/6mm-plastic-foam-board-corner-protectors-1-4-3-8-boards-50pk). Têm uma faixa nominal de 1/4" a 3/8".
- **Estandes de feira (Octanorm e similares)** [S/C] [ArchiExpo](https://www.archiexpo.com/prod/octanorm-9032.html)
  - **Princípio:** montante de alumínio octogonal com canais. O painel de cerca de 4–5 mm entra no canal e uma trava de tensão (chave) expande o conjunto.
  - **Lição:** um **canal com cunha excêntrica** dá rigidez enorme a chapas finas. É o equivalente industrial do que se busca.

### 2.4 Ecossistema de juntas CNC e laser (sem conector)

- **Opendesk / AtFAB** [S] [Opendesk blog](https://opendesk.cc/blog/digitally-remastered-joinery), [AtFAB](https://opendesk.cc/atfab), [CNC Panel Joinery Notebook – Make](https://makezine.com/article/workshop/cnc-panel-joinery-notebook/)
  - **Princípio:** encaixes macho-fêmea, cunhas, "dogbones" e cavilhas de travamento, cortados na própria chapa.
  - **Fracos:** a folga depende da tolerância real da chapa (MDF "18" varia de 17,4 a 18,6 mm, e a umidade mexe nisso). Cada projeto é feito para uma espessura.
  - **Lição:** o conector impresso pode **absorver a tolerância** que a junta CNC não absorve.
- **Dado furniture** (Allen Kaufmann Architekten, Dezeen Awards 2026) [V] [Dezeen](https://www.dezeen.com/?p=2381790): uma só ranhura a 45° une quatro peças, sem cola nem ferragem, com junta **patenteada**. É madeira maciça usinada. Serve como referência de elegância: "uma junta, muitas funções".
- **OpenStructures** (Thomas Lommée, 2007) [C] [Wikipedia](https://en.wikipedia.org/wiki/OpenStructures): grade modular de 4 × 4 cm como padrão aberto de compatibilidade.
  - **Lição:** o valor está no **padrão compartilhado**, não na peça.
  - Equivalentes atuais: **openGrid / openConnect** [S] [MakerWorld](https://makerworld.com/models/2257440), Multiboard e Gridfinity.
- **Geradores paramétricos** [C]: Boxes.py, MakerCase e o plugin "Joinery" do Fusion 360 geram caixas com finger joints e parâmetro de kerf. São o "universal" **por software**, não por peça.

### 2.5 Comunidade de impressão 3D: o que mais se baixa e por quê

| Modelo | Princípio | Espessura | Popularidade | Por que pegou |
|---|---|---|---|---|
| **Universal Connector System** (mishkin2, Thingiverse) [V] [espelho](https://harktech.co.uk/m/thingiverse/4829709) | Blocos com parafuso M8 escareado e porca, para prateleiras e estantes | 16–22 mm (ótimo em 18) | **5.178 downloads, 1.865 likes** | Usa o MDF/aglomerado padrão de móvel. Ferragem comum (M8). Desmonta para mudança. |
| **Cardbored Clips** (Veerdonk Design, Printables) [V] [link](https://www.printables.com/model/27952-cardbored-clips) | Família de 7 clipes (I, L, T, X, J, Y e dobradiça H), curtos e longos | Papelão de 2–3 mm | Cerca de 1,8 mil downloads, 879 likes, cerca de 10 mil views, 32 makes (rótulos inferidos) | **Família completa de ângulos**, incluindo dobradiça. Impressão rápida, divertida para crianças. |
| **Modular & re-usable plywood furniture connectors** (Keither, MakerWorld) [V] [link](https://makerworld.com/models/1871603) | Conector de painel-a-painel | 12,9 mm. Há versões escaladas de 1/4" a 3/4". | 221 likes | Traz **uma versão por espessura** e documenta a medida real da chapa. |
| **3dqp – Hybrid modular furniture** (Jonas D., Printables) [V] [link](https://www.printables.com/model/1147018-3dqp-hybrid-3d-printed-modular-furniture-wood-conn) | Abraça a madeira sem furo. A peça é **dobrada a quente depois de impressa** para orientar as camadas. | 18 mm (STEP editável) | Cerca de 1,6 mil (rótulo incerto) | Truque inteligente contra a fraqueza entre camadas. |
| **Print To Build** (Ollé Gellért, Cults3D, pago) [V] [3DPrint.com](https://3dprint.com/83723/print-to-build-connectors/) | 25 juntas para 45°, 90° e 120°, até 3 chapas | Cerca de 0,3" (7–8 mm) | Arquivos vendidos por menos de US$ 17 | No teste, **o compensado quebrou antes da junta**. |
| **ConnectorBox** (MakerWorld) [V] [link](https://makerworld.com/sv/models/2887580-connectorbox) | Cantos impressos aparafusados | 3 mm (MDF, compensado, acrílico) | Baixa | Caixas de qualquer tamanho a partir de chapa de laser. |
| **Wood Connector Set LTX (M8)** [S] [Printables](https://www.printables.com/model/892483-wood-connector-set-ltx-heavy-duty-with-m8-screw); **Corner Brackets/Brace – Designed for 3D Printing** [S] [Printables](https://www.printables.com/model/402644-corner-brackets-designed-for-3d-printing) | Cantoneiras aparafusadas | Variada | — | Simplicidade. |

**Padrão do que faz sucesso:**

1. A peça usa ferragem comum (M8, parafuso de madeira).
2. Traz uma família completa de ângulos (L, T, X, Y) e não uma peça isolada.
3. Imprime sem suporte e com orientação de camadas a favor da carga.
4. Resolve um caso real (estante, caixa de laser) **numa espessura popular** (18 mm ou 3 mm).
5. Tem visual "limpo".

Quase nenhum modelo trata a variação de espessura. A solução corrente é "escale o STL", o que também engrossa as paredes e muda o tamanho do parafuso.

---

## 3. Patentes relevantes

| Nº | Ano (prioridade) | Titular | Ideia central | Status | Utilidade para nós |
|---|---|---|---|---|---|
| [US4130262A](https://patents.google.com/patent/US4130262) | 1976 | Burroughs (Unisys) | **Dois membros em L sobrepostos que deslizam um sobre o outro.** Um parafuso trava o conjunto, e o deslizamento ajusta a distância entre mandíbulas **paralelas**. A pressão fica uniforme, para não trincar vidro. | **Expirada** (domínio público) [V] | Princípio-chave para **multi-espessura com mandíbulas paralelas**, sem esmagar a borda. |
| [EP0288195B1](https://patents.google.com/patent/EP0288195B1/de) | 1987 | P. Shewchuk | Perfil em "C". Um parafuso **inclinado** numa aba empurra a chapa contra a aba oposta, **sem perfurar** a chapa. | **Expirada** [V] | Aperto lateral sem furar. Útil para acrílico e para MDF que não aceita reaperto. |
| [US5647181A](https://patents.google.com/patent/US5647181A/en) | 1994 | L. D. Hunts | Bordas com ranhura e conector extrudado com **braços elásticos e dentes** que se encaixam por snap. Blocos de junção definem os ângulos. | **Expirada** [V] | Sistema completo "perfil + nó". Inspira travamento por snap. |
| [US8011849B2](https://patents.google.com/patent/US8011849) | 2008 | D. Williams | Duas tiras em L (canto interno e externo) de PVC extrudado, unidas por snap com abas tipo "remo". **O vão se ajusta entre espessura mínima e máxima.** | **Expirada por falta de taxa** [V] | Precedente direto de **cantoneira ajustável em espessura**, agora livre. |
| [US20130236243A1](https://patents.google.com/patent/US20130236243) | 2010 | Ecosystems Brand LLC | Garras em "U" com **boca mais estreita que o fundo**: a chapa abre as paredes e fica presa. Fita ou tecido opcional aumenta o atrito. A faixa descrita vai de 0,25 a 4". | **Abandonada** (não concedida) [V] | "Friction fit" sem ferramenta, como no Modos. Livre. |
| [US20110058896A1](https://patents.google.com/patent/US20110058896A1/en) | 2009 | P. R. Krige | Conector plástico injetado com lugs que entram num furo na borda. O parafuso entre os lugs os afasta e trava. **Ranhuras múltiplas ou serrilhado para atender 2,5–4 mm** com uma peça. | **Abandonada** [V] | Precedente de **uma peça para várias espessuras finas** por serrilhado. Livre. |
| [US8528979B2](https://patents.google.com/patent/US8528979) | 2011 | P. M. College | Junta sem ferramenta para chapas: inserto com **dedos farpados de tração** (snap num furo) e **dedos de cisalhamento** separados. Desmonta apertando os dedos. | **Caducou em 2025** (taxa) [V] | Separa as funções de tração e cisalhamento. Bom princípio estrutural. |
| [US4702638A](https://patents.google.com/patent/US4702638A/en) | 1986 | American Toy & Furniture | Cantos de móvel infantil feitos de **duas conchas plásticas injetadas** que prendem trilhos e chapa (papelão grosso, aglomerado). | **Expirada** [V] | Prova de "nó de canto em conchas" para caixa. |
| [US3392497A](https://patents.google.com/patent/US3392497A/en) | 1966 | Delron Co. | Painéis com caixas de grampo e ganchos que puxam um painel contra o outro, mais flanges de chaveamento. | **Expirada** [V] | Grampo de tração "over-center" entre painéis. |
| [US20140064833A1 / US8961059B2](https://patents.google.com/patent/US20140064833A1/en) | 2012 | **Boeing** | Espiga com **lábios flexíveis autotravantes** que se encaixam numa mortaja (painéis sanduíche). | **Ativa até cerca de 2032** [V] | Evitar copiar literalmente em painéis sanduíche. O conceito genérico de snap em espiga é antigo. |

**Patentes encontradas, mas não analisadas** [S]:
- [US20200182278A1 "Furniture Snap Connector"](https://patents.google.com/patent/US20200182278A1/en)
- [US20160215801A1 "Clip for a Knock-Down Structure"](https://patents.google.com/patent/US20160215801A1/en)
- [EP2919619A1 "Furniture fitting with tool-free fastening"](https://patents.google.com/patent/EP2919619A1/en)
- [US9714673B2](https://patents.google.com/patent/US9714673B2/en)
- [US11578739B2 "interwoven tab and slot joint"](https://patents.google.com/patent/US11578739)
- [US6557955B2 "Snap together modular storage"](https://patents.google.com/patent/US6557955)
- [US20090269130A1 Corner connector](https://patents.google.com/patent/US20090269130)

Também a verificar: patentes do PlayWood e do Lamello P-System, que **provavelmente estão ativas** [C].

**Conclusão de PI:** os blocos de construção estão **em domínio público**:
- mandíbulas paralelas ajustáveis por deslizamento (US4130262);
- perfil em C com aperto inclinado sem furar (EP0288195);
- boca estreita com friction fit (US20130236243, abandonada);
- serrilhado para várias espessuras (US20110058896, abandonada);
- cantoneira de PVC com vão ajustável (US8011849).

A novidade defensável estará na **combinação** e na geometria específica (por exemplo, cassete de espessura, cunha de duplo estágio ou nó de canto 3D). Não está em nenhum princípio isolado.

---

## 4. Crowdfunding: o que deu certo e o que deu errado

| Projeto | Resultado | Lição |
|---|---|---|
| **Ply90** (Kickstarter, 2012) [V] | **Não financiado.** Alumínio usinado, US$ 45 por 4 na campanha. | Conector **caro e metálico** não convence o maker. O custo por canto precisa ficar perto de 1 dólar. |
| **Modos** (Kickstarter 2014, depois pré-venda BackerKit) [V] | Chegou à produção e à imprensa de design. Kits de US$ 60–850. | Estética e "zero ferramenta" vendem, mas o **lock-in** numa chapa e espessura proprietárias limita o alcance. |
| **Saturday Factory "5 mins DIY, simplest wood connector"** (Japão) [S] [Kicktraq](https://www.kicktraq.com/projects/saturdayfactory/5-mins-diy-simplest-wood-connector-diy/) | Conectores para barrotes 2×4. Resultado não verificado. | Os conectores para **seção padrão** (2×4, como o Ubecube e similares) prosperam porque a madeira é padronizada. A chapa varia mais. |
| **Makedo** (cerca de 2009, com Thingiverse e crowdfunding para escolas) [S] | Sobreviveu como marca educativa. | O nicho educativo e de brinquedo é viável **com ferramenta própria + consumível** (o Scru). |
| **PlayWood** (Itália) [V] | Vendido em Lee Valley, Modulor e Woodcraft, hoje **em liquidação**. | Faltou faixa de espessura e acabamento invisível. |
| **MoCrate** (Indiegogo) [S] [link](https://indiegogo.com/projects/mocrate) | Campanha encerrada, sem detalhes. | — |

**Padrão:** dá certo quem vende **sistema + história** (móvel bonito, educação). Dá errado o conector "nu", caro e de espessura única. Ninguém financiou com sucesso um conector **multi-espessura**. É espaço vazio, ou um sinal de que é difícil de fazer bem.

---

## 5. Lacunas de mercado: o que nenhum produto resolve bem

1. **Multi-espessura real.** Cada produto serve a uma faixa de 2–3 mm (16–19, 5–6, 2–3). O "9–19" do Precious Plastic exige **um parafuso por espessura**. Nada cobre 3 a 25 mm, mesmo com poucos insertos.
2. **Firmeza sem furar e sem colar.** Quem é firme (Clamex, Minifix, Lockdowel) exige usinagem. Quem não fura (PlayWood, clipes) é bambo ou aperta num ponto só.
3. **Desmontar sem desgastar o MDF.** Parafuso de madeira e excêntrico destroem a borda depois de poucos ciclos. Nenhum produto plástico distribui a pressão na **face** com almofada e mandíbula paralela.
4. **Tolerância real da chapa.** O MDF "18" varia cerca de ±0,6 mm, o compensado ainda mais, e o acrílico tem tolerância de cerca de 10%. As juntas CNC e os clipes de snap ou ficam folgados ou não entram. Nada **autoajusta** (cunha ou mola) dentro da faixa.
5. **Aparência.** Os conectores externos são volumosos, "de feira" ou de brinquedo. Os elegantes (Modos, Lamello) são caros ou invisíveis por usinagem. Falta um **conector bonito que assume ser visto** e mostra a borda da chapa como elemento de design.
6. **Nó de canto 3D para caixas.** A maioria une 2 chapas (L) ou 3 coplanares (T). Para uma caixa, o vértice onde se encontram 3 chapas é o ponto crítico de esquadro, e quase ninguém o resolve com uma peça só.
7. **Mistura de materiais e espessuras.** Fundo de 3 mm com laterais de 15 mm, tampa de acrílico de 6 mm sobre caixa de MDF de 18 mm: nenhum sistema prevê espessuras diferentes no mesmo conector.
8. **Padrão aberto.** OpenStructures e openGrid provam o valor de um padrão, mas não existe um "padrão de borda de chapa" aberto com gerador paramétrico e peças compatíveis entre fabricantes e impressoras.
9. **Custo por canto.** Snaps de foam custam cerca de US$ 0,30, enquanto PlayWood, Ply90 e Modos ficam entre US$ 1 e 10 ou mais. Falta o meio-termo de **cerca de R$ 2–5 por canto** com firmeza de móvel.

---

## 6. Conceitos que preencheriam as lacunas

### Conceito A: "Mandíbula paralela com cassete de espessura"
- **Como funciona:**
  - Um corpo único em L (ou nó 3D) tem canais com mandíbulas **paralelas**, inspiradas na US4130262, expirada.
  - A espessura é escolhida por um **inserto cassete** colorido e escalonado (por exemplo 3/6, 9/12, 15/18, 25) que se encaixa no canal.
  - Um **parafuso inclinado ou cunha**, como na EP0288195, também expirada, dá o aperto final de ±1 mm. Isso absorve a tolerância.
  - Almofada de TPU na face distribui a pressão.
- **Lacunas atendidas:** 1, 2, 3, 4 e 7.
- **Risco:** número de peças. Mitigação: os cassetes podem ser impressos ou injetados em "árvore" destacável.

### Conceito B: "Came de duplo estágio" (giro de 90° para travar)
- **Como funciona:** botão excêntrico com rampa em espiral e catraca, que fecha uma mandíbula móvel ao girar.
- **Faixas:** cada tamanho cobre cerca de 8 mm de curso. Três tamanhos (3–9, 9–18, 17–25) cobrem tudo.
- **Uso:** montar e desmontar sem ferramenta. A catraca dá um "clique" de firmeza.
- **Referências:** a trava de tensão dos estandes Octanorm e a alavanca do Clamex, sem a usinagem.
- **Lacunas atendidas:** 1, 2, 3, 4 e 9.

### Conceito C: "Nó de vértice" para caixas
- **Como funciona:** peça de canto que recebe **3 chapas ortogonais** e garante o esquadro.
- **Fixação:** cada soquete usa boca estreita com friction fit (US20130236243, abandonada) e lábios de snap. Uma cunha central opcional trava as três chapas de uma vez.
- **Versões:** uma versão "aberta" deixa a borda da chapa aparente como acabamento.
- **Montagem:** caixa completa com 8 nós e 6 chapas retangulares cortadas em serra comum, **sem CNC, furo nem cola**.
- **Lacunas atendidas:** 2, 5 e 6.

### Conceito D: "Padrão aberto + gerador paramétrico"
- **Como funciona:**
  - Define-se uma **interface de borda** padronizada: canal, cunha e passo de grade.
  - Um gerador web (no estilo Boxes.py) recebe material, espessura **medida** e ângulo.
  - O gerador exporta o STL do conector, já com a folga certa e a orientação de camadas a favor da carga (lição do 3dqp, que dobra a peça a quente), mais o plano de corte das chapas.
- **Lacunas atendidas:** 4, 7 e 8.
- **Ganho:** é o caminho mais rápido para viralizar no Printables e MakerWorld, que premiam famílias completas e parametrizáveis.

### Conceito E: "Clipe serrilhado universal para chapas finas" (3–9 mm)
- **Para quem:** quem corta MDF, compensado e acrílico de 3–6 mm na laser.
- **Como funciona:** clipe de snap com **dentes escalonados** (ideia da US20110058896, abandonada) que travam em 3, 4, 5, 6 mm ou mais, mais um pino-cunha opcional para firmeza.
- **Custo e forma:** centavos por peça, como o COR12, mas multi-espessura. Formatos L, T, X e dobradiça, como nos Cardbored Clips.
- **Lacunas atendidas:** 1, 4 e 9 no segmento de chapas finas.

**Recomendação para o grupo:** combinar **A ou B** (o mecanismo multi-espessura) com **C** (a forma de vértice para caixas), distribuídos como **D** (padrão aberto).

---

## 7. Principais fontes

- Produtos: [PlayWood @ Lee Valley](https://www.leevalley.com/en-us/shop/hardware/fasteners/connectors/76909-playwood-connectors) · [Precious Plastic clip](https://community.preciousplastic.com/research/modular-furniture-clip) · [Ply90](https://digitaltrends.com/home/ply90-brackets-let-design-diy-furniture-plywood) · [Modos](https://newatlas.com/modos-modular-furniture-home/32116) · [Lamello Clamex P-14](https://lamello.com/products/p-system/clamex-p-14) · [COR12/13](https://www.hanganddisplay.com.au/products/panel-assembly-connector-angle-joiner-cor12-cor13) · [Octa-Clip](https://stem-supplies.com/35-010) · [Makedo](https://www.make.do/pages/using-the-makedo-tools) · [Dado furniture](https://www.dezeen.com/?p=2381790)
- Makers: [Universal Connector System](https://harktech.co.uk/m/thingiverse/4829709) · [Cardbored Clips](https://www.printables.com/model/27952-cardbored-clips) · [Keither plywood connectors](https://makerworld.com/models/1871603) · [3dqp](https://www.printables.com/model/1147018-3dqp-hybrid-3d-printed-modular-furniture-wood-conn) · [Print To Build](https://3dprint.com/83723/print-to-build-connectors/) · [ConnectorBox](https://makerworld.com/sv/models/2887580-connectorbox) · [CNC Panel Joinery Notebook](https://makezine.com/article/workshop/cnc-panel-joinery-notebook/)
- Patentes: links na tabela da seção 3.
