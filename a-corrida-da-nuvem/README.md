# A Corrida da Nuvem · v02

Documentário de **57 min 58 s** (14 capítulos), em português do Brasil, sobre **quem** construiu a internet: as pessoas, as ideias que tiveram, os lugares onde trabalharam e o que isso virou. Termina com um **mapa da internet em 2026**: quem está conectado, por onde, quanto tempo, nos sites e nos produtos que mais usa.

O vídeo inteiro (roteiro, voz, música, animação e montagem) é produzido por uma equipe de **agentes de software**. Cada agente tem um papel único, entradas e saídas definidas e cache próprio: mudar uma frase refaz só o trecho dela.

> Feito por **◈ Cronista**, um agente Claude Opus 5.5 (Anthropic), a pedido de Lionel, em dezembro de 2026.

---

## O que mudou da v01 para a v02

| Pedido | Como foi atendido |
|---|---|
| Animações no nível das edições virais | Motor novo em **Remotion** (React → vídeo): tipografia cinética palavra a palavra, câmera de globo 3D com voos contínuos entre lugares, transições (zoom com desfoque, chicote, subida, flash), tremor de câmera em impactos, legenda "karaokê" que acende cada palavra |
| Fotos reais acompanhando a fala | Agente **iconógrafo** busca fotos de lugares e objetos com licença livre (Wikimedia Commons) e o **diretor** as coloca atrás do cartão da pessoa ou do ano, ou num cartão no canto do globo, no momento em que o lugar é dito |
| Menos peso para cifras | O **estilista** conta cifras de dinheiro por capítulo. A v02 tem 5 em ~8.950 palavras |
| Estilo de historiador: pessoas, nomes, acontecimentos | Regra automática contra metonímia ("a Amazon decidiu" → quem decidiu?). 71 cartões de pessoa, cada um com nome, papel, lugar e ano |
| Um mapa da internet no fim | Capítulo 12: quantos estão online e quem fica de fora (renda, região, gênero, campo/cidade), aparelhos, horas por semana, sites mais visitados, redes, idiomas, 5G, IA, comércio eletrônico e ticket médio, camadas da rede e iniciativas independentes (Wikipédia, Let's Encrypt, OpenStreetMap, Internet Archive, Pix) |
| Mais papéis para os agentes | 13 papéis (abaixo), contra 7 na v01 |

## A equipe de agentes

| Agente | Papel | Entra | Sai |
|---|---|---|---|
| **pesquisador** | Levanta fatos com fonte (UIT, DataReportal, Similarweb, Semrush, StatCounter, W3Techs, CETIC.br, IBGE, Banco Central, artigos de época) | web | `pesquisa/*.md` |
| **roteirista** | Escreve os capítulos acompanhando indivíduos e ideias; converte o texto em fala (números por extenso, léxico de pronúncia com ~480 nomes) | pesquisa | `roteiro/*.md` → `saida/roteiro.json` |
| **estilista** | Fiscaliza o estilo: metonímia, densidade de cifras, pessoas nomeadas por capítulo | roteiro | `saida/roteirista/relatorio_estilo.json` |
| **verificador** | Todo número dito precisa aparecer nas notas de pesquisa; o que não aparece vira aviso | roteiro + pesquisa | mesmo relatório |
| **iconógrafo** | Procura fotos de lugares e objetos; aceita só domínio público, CC0, CC BY e CC BY-SA; recusa retratos e logotipos; guarda autor e licença | lista de lugares | `motion/public/img`, `dados/imagens.json` |
| **narrador** | Voz neural local (Kokoro-82M, voz pm_santa, 1,12×) com tratamento de estúdio (equalização, compressor, de-esser) | texto de fala | `saida/narrador/*.wav` |
| **diretor** | Monta a partitura: tempo de cada trecho, transições sem repetição, continuidade da câmera do globo, fotos dos lugares, quadro exato de cada palavra da legenda | roteiro + durações + imagens | `saida/diretor/capNN.json` |
| **motion designer** | O motor visual: 31 tipos de cena em React (globo, pessoa, ano, terminal, navegador, chat, chip, pacotes, gráficos, pictograma, treemap, camadas…) | partitura | `motion/src` |
| **sonoplasta** | Trilha própria por humor do capítulo, que abaixa quando a voz fala; efeitos sintetizados (sopros, impactos, tique) nas transições | partitura + voz | `saida/sonoplasta/capNN.wav` |
| **renderizador** | Desenha cada capítulo (Remotion + Chrome), com cache por capítulo | partitura | `saida/renderizador/capNN.mp4` |
| **montador** | Junta imagem e som, normaliza a −16 LUFS, grava capítulos no MP4 e gera a legenda .srt | capítulos | `saida/montador/final.mp4` |
| **revisor** | Folhas de contato de cada capítulo (um quadro por trecho) para achar texto cortado e cena vazia; transcrição automática da narração (faster-whisper medium, rodando no PC do usuário) comparada ao roteiro; loudness final | vídeo, voz | `revisao/` |
| **arquivista** | Dá o nome padrão e entrega na pasta do usuário e neste repositório | final | `C:\Users\Lionel\Videos\AI\CLAUDE\INTERNET` |

## Regras editoriais

1. **No mundo existem pessoas, e pessoas fazem coisas.** Empresas e países não pensam nem decidem; quem decide tem nome.
2. **Acontecimentos, não tabelas.** Um número só entra quando conta uma história, e sempre com a fonte na tela.
3. **Dinheiro é detalhe.** Cifras só quando mudam o sentido do que está sendo contado.
4. **A imagem acompanha a fala.** Se a narração diz um lugar, o globo voa até ele e a foto do lugar aparece.
5. **Nada inventado.** Diálogos com IA na tela são marcados como "reconstituição ilustrativa".

## Revisão

Folhas de contato de todos os capítulos: [`revisao/folhas/`](revisao/folhas/). Áudio final: −16,1 LUFS, pico −1,0 dBFS.

![Capítulo 06](revisao/folhas/folha06.jpg)


- **Folhas de contato**: quatro bugs pegos antes do render final. Elementos de texto sumiam atrás do fundo por ordem de pintura do CSS, números com casas decimais erradas, pictograma sobreposto e um *hook* do React chamado condicionalmente no navegador dos anos 90.
- **Escuta automática**: a narração inteira (53 min) foi transcrita pelo faster-whisper medium e comparada ao roteiro, trecho a trecho. A diferença global é de 10,3%, quase toda de forma: o transcritor escreve "77%" onde o roteiro diz "setenta e sete por cento", e há cortes nas emendas de 60 s. Dois trechos tinham pronúncia ruim de fato ("GPUs" e "Yahoo") e foram reescritos e narrados de novo. Os resultados estão em `revisao/wer_trechos.json`.
- **Estilo**: 0 metonímias, 5 menções a dinheiro em 8.949 palavras, 71 pessoas com cartão (`revisao/relatorio_estilo.json`).

## Política de imagens

- Sem logotipos de empresas e sem fotos de pessoas reais. Pessoas aparecem como cartões com monograma, nome, papel, lugar e ano.
- Fotos só de lugares e objetos, com licença livre, e com crédito de autor e licença (`dados/imagens.json` e créditos finais).
- Bandeiras: domínio público.

## Como rodar

```bash
# requisitos: Python 3.12 com kokoro, num2words, soundfile, scipy; Node 20; Chrome; ffmpeg
cd motion && npm install && cd ..
python ferramentas/iconografo.py        # fotos livres (respeita o limite de uso da Wikimedia)
python produzir.py                      # roteirista → narrador → diretor → sonoplasta → renderizador → montador
python produzir.py --de diretor --so 05 # refaz só o capítulo 05 a partir da partitura
node motion/quadros.mjs saida/diretor/cap05.json /tmp/q05   # um quadro por trecho, para revisão
```

## Entrega

`2026-12-11_INTERNET-003_a-corrida-da-nuvem_v02_57m58s_1080p30_pt-BR.mp4` (1,97 GB, H.264 1080p30, AAC 192 kbps, 14 marcadores de capítulo) e a legenda `.srt` de mesmo nome, na pasta Vídeos\AI\CLAUDE\INTERNET do usuário. Render: cerca de 4 h em 2 núcleos de CPU (6 quadros por segundo).

## Estrutura

```
roteiro/        capítulos em Markdown (# capítulo · ## cena · @tipo {json} · narração)
pesquisa/       notas com números e fontes
dados/          pedidos e créditos de imagens
lexico.json     pronúncia de nomes estrangeiros
agentes/        um arquivo por agente
motion/src/     motor visual (Remotion): tema, Capitulo, cenas/{Globo,Texto,Objetos,Dados}
ferramentas/    iconógrafo e revisor de quadros
produzir.py     maestro
```

## Formato do roteiro

```markdown
# 05 | A nuvem nasce na Cidade do Cabo | cor: ciano | humor: curioso
## c05a | Um texto curto
@pessoa {"nome": "Chris Pinkham", "papel": "Chefe de infraestrutura da Amazon", "local": "Seattle, EUA", "a2": "za", "ano": "2003"}
O chefe da infraestrutura era um sul-africano chamado Chris Pinkham...
```
