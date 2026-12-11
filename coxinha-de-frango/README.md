# <img src="app/static/icon.svg" width="40" height="40" alt="" align="top"> Coxinha de Frango

Aplicação web **local** para baixar vídeos do YouTube para armazenamento e backup pessoal,
sempre na **máxima qualidade disponível** — 8K, 4K, 60 fps e HDR quando o vídeo oferecer.
Roda no seu computador (ou num servidor doméstico) e é usada pelo navegador, inclusive no celular.

- Motor: [yt-dlp](https://github.com/yt-dlp/yt-dlp) (como biblioteca) + ffmpeg
- Backend: Python 3.11+ / FastAPI / SQLite · Frontend: HTML + JS puro (sem build)
- Fila com progresso em tempo real (WebSocket), retomada de downloads, tentativas automáticas
- Modo arquivo: nunca baixa o mesmo vídeo duas vezes (`archive.txt`) e **assinaturas** de canais/playlists
- Verificação de integridade com ffprobe, biblioteca com busca, filtros e estatísticas

> Use apenas para conteúdo que você tem direito de guardar (seus vídeos, conteúdo licenciado
> para download, cópias de backup pessoal permitidas na sua jurisdição) e respeite os Termos do YouTube.

## Baixar para Windows (o jeito fácil)

**[⬇ Baixar o CoxinhadeFrango.exe](https://github.com/BrazilianFood/BrazilianFood/raw/main/coxinha-de-frango/baixar/CoxinhadeFrango.exe)** (7 MB · Windows 10/11, 64 bits)

1. Baixe o arquivo e dê **dois cliques** nele (pode ficar na pasta Downloads mesmo).
2. Se aparecer **“O Windows protegeu o computador”**, clique em **Mais informações** → **Executar assim
   mesmo**. O aviso aparece porque o programa não tem assinatura digital paga, não por ter algo errado.
3. Na primeira vez ele instala tudo sozinho, sem pedir administrador: o Python, as peças da Coxinha
   e o ffmpeg (se você ainda não tiver). São cerca de 200 MB de download, com o progresso na janela.
   Cada arquivo baixado é conferido (SHA-256); se vier diferente do esperado, nada é instalado.
4. O navegador abre na Coxinha. Pronto! Também ficam atalhos no **Menu Iniciar** e na **Área de Trabalho**.

- Os vídeos vão para **Vídeos\Coxinha de Frango** (dá para trocar em Configurações).
- O programa fica em `%LOCALAPPDATA%\CoxinhaDeFrango`. Para **desinstalar**, apague essa pasta e os atalhos.
- Fechar a janela preta desliga a Coxinha. Das outras vezes ela abre em segundos.
- O primeiro download pode demorar um ou dois minutos a mais: o YouTube exige um desafio em
  JavaScript, e a primeira resolução prepara um cache.
- Para atualizar, baixe o .exe de novo e abra: o código é trocado e seus dados, fila e biblioteca ficam.

As instruções abaixo são para quem quer rodar a partir do código (Windows, macOS, Linux ou Docker).

---

## Sumário

0. [Baixar para Windows (o jeito fácil)](#baixar-para-windows-o-jeito-fácil)
1. [Instalação](#instalação) — [Windows](#windows) · [macOS](#macos) · [Linux](#linux) · [Docker](#docker)
2. [Uso](#uso)
3. [Qualidade, contêineres e compatibilidade](#qualidade-contêineres-e-compatibilidade)
4. [Cookies (vídeos privados e com restrição de idade)](#cookies-da-sua-conta)
5. [Atualizar o yt-dlp](#atualizar-o-yt-dlp)
6. [Acesso pelo celular / rede local](#acesso-pela-rede-local)
7. [Configuração](#configuração)
8. [Linha de comando](#linha-de-comando)
9. [Solução de problemas](#solução-de-problemas)
10. [Desenvolvimento e testes](#desenvolvimento-e-testes)

---

## Instalação

Requisitos: **Python 3.11+**, **ffmpeg** (com ffprobe). O yt-dlp precisa também de um runtime
JavaScript para o YouTube — o **Deno** já é instalado automaticamente pelo `requirements.txt`
(pacote `yt-dlp[deno]`); se você tiver Node.js, ele também é aproveitado.

### Windows

**Jeito fácil: dê dois cliques em `CoxinhadeFrango.exe`** (na pasta do projeto).

- Na primeira vez, ele cria o `.venv` e instala as dependências sozinho (precisa do Python 3.11+
  instalado: `winget install Python.Python.3.12`). Depois, sobe a Coxinha e abre o navegador.
- Se a Coxinha já estiver rodando, ele só abre o navegador.
- A janela preta mostra o log; **fechar a janela desliga a Coxinha**.
- O `.exe` precisa ficar na pasta do projeto (ao lado da pasta `app`). Para ter um atalho na Área de
  trabalho ou no Menu Iniciar: botão direito no `.exe` → *Mostrar mais opções* → *Enviar para* →
  *Área de trabalho (criar atalho)*, ou *Fixar em Iniciar*.
- Como o executável não é assinado digitalmente, o Windows SmartScreen pode avisar na primeira vez:
  clique em *Mais informações* → *Executar assim mesmo*.
- O ffmpeg instalado pelo `winget` é encontrado automaticamente, mesmo antes de reiniciar o Windows.

Para recompilar o `.exe` (depois de mexer no código: ele leva a pasta `app` dentro dele):

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python launcher\build_exe.py
```

Se o `CoxinhadeFrango.exe` da pasta estiver aberto (travado), gere em outra pasta, por exemplo
`.venv\Scripts\python launcher\build_exe.py dist`. O mesmo `.exe` serve aos dois usos: ao lado da
pasta `app` ele usa o `.venv`; em qualquer outro lugar ele faz a instalação portátil descrita no topo.

**Jeito manual (terminal):**

```powershell
# 1. ffmpeg (uma vez)
winget install Gyan.FFmpeg
# feche e reabra o terminal para o PATH ser atualizado

# 2. Dependências
cd "C:\caminho\para\coxinha-de-frango"
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt

# 3. Rodar
.venv\Scripts\python -m app
```

Abra **http://localhost:8000**.

> Sem `winget`? Baixe o "release essentials" em <https://www.gyan.dev/ffmpeg/builds/>, extraia
> e coloque a pasta `bin` no PATH — ou defina `COXINHA_FFMPEG_LOCATION=C:\ffmpeg\bin` no `.env`.

### macOS

```bash
brew install python@3.12 ffmpeg
cd coxinha-de-frango
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m app
```

### Linux

```bash
# Debian/Ubuntu (Fedora: sudo dnf install ffmpeg python3 · Arch: sudo pacman -S ffmpeg python)
sudo apt install ffmpeg python3 python3-venv
cd coxinha-de-frango
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m app
```

Para iniciar junto com o sistema, um serviço systemd simples:

```ini
# /etc/systemd/system/coxinha.service
[Unit]
Description=Coxinha de Frango
After=network-online.target

[Service]
User=SEU_USUARIO
WorkingDirectory=/home/SEU_USUARIO/coxinha-de-frango
ExecStart=/home/SEU_USUARIO/coxinha-de-frango/.venv/bin/python -m app
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

`sudo systemctl enable --now coxinha`

### Docker

```bash
cp .env.example .env        # opcional: ajuste senha, qualidade padrão etc.
docker compose up -d --build
```

- Interface em http://localhost:8000
- Vídeos em `./downloads`, banco/cookies/logs em `./data`
- A imagem já inclui ffmpeg e Deno.
- Por padrão a porta só é publicada em `127.0.0.1`. Para acessar pela rede, troque para
  `"8000:8000"` no `docker-compose.yml` **e defina `COXINHA_PASSWORD`**.
- Em servidores Linux, se os arquivos ficarem com dono errado, ajuste `chown 1000:1000 data downloads`.

---

## Uso

| Aba | O que faz |
|---|---|
| **Baixar** | Cole a URL (vídeo, playlist, canal, Shorts, YouTube Music) → **Analisar**. Para vídeos mostra miniatura, título, canal, duração, data e o melhor formato disponível; para playlists/canais lista os itens com caixas de seleção. Escolha a qualidade, as opções extras e, se quiser, outra pasta só para este download em **Salvar em → 📁 Selecionar…**; depois clique **Baixar**. |
| **Fila** | Status (aguardando, baixando, processando, concluído, erro…), % , velocidade, tamanho, tempo restante. Pausar, cancelar, retomar, tentar novamente, remover. Concluído: clique no caminho do arquivo ou em **📂 Mostrar na pasta**. |
| **Biblioteca** | Tudo o que foi baixado, com busca e filtros (canal, resolução, data de publicação, vídeo/áudio). Reproduzir no navegador, mostrar na pasta, baixar o arquivo, estatísticas por canal. |
| **Assinaturas** | Canais ou playlists verificados a cada N horas; só vídeos novos entram na fila. |
| **Configurações** | Pasta de destino (digite ou use **📁 Selecionar…**), padrões, downloads simultâneos, limite de velocidade, miniabas e animações, cookies, atualização do yt-dlp. |

### Início (Home)

Clique no ícone ou no nome **Coxinha de Frango** (é também a página inicial). Painéis em tempo real:
fila agora (com gráfico de velocidade), **autocorreção e notificações**, sessão, saúde do sistema,
disco, biblioteca, atividade recente, próximas verificações de assinaturas e dicas.

### Trechos ✂️

Depois de analisar um vídeo, a barra de **trechos** cobre o vídeo inteiro. Arraste as bordas (ou
digite os tempos, ex.: `1:02:03`) para baixar só uma parte; **➕ Adicionar trecho** seleciona várias
partes no mesmo download. Com mais de um trecho, escolha **um arquivo por trecho** ou **tudo num
único arquivo**. Sem “corte preciso” nada é recodificado: o corte cai no quadro-chave mais próximo,
então cada trecho pode começar alguns segundos antes (até ~10 s nos vídeos do YouTube).

### Autocorreção 🔧

Se o YouTube recusar uma análise ou download, a Coxinha tenta resolver sozinha e mostra cada passo
no painel de notificações da Home:
1. outra **rota de rede** (IPv4 ou IPv6) — muitas VPNs só cobrem o IPv4, e o YouTube continua vendo o
   IPv6 do seu provedor; forçar o IPv4 faz o tráfego sair pela VPN;
2. outros “clientes” do YouTube;
3. seus cookies (cookies.txt, ou os do navegador **só se você autorizar** — depois da primeira leitura
   fica uma cópia em `data/cookies_navegador.txt`, que funciona mesmo com o navegador aberto);
4. atualizar o yt-dlp (estável e, se preciso, nightly) **sem reiniciar**;
5. se for o bloqueio “confirme que você não é um robô” (é do seu endereço de internet e costuma
   passar sozinho), os downloads ficam aguardando e tentam de novo sozinhos (10 min, 20 min… até 1 h).

A forma que funcionar passa a ser usada daí em diante. Para resolver um bloqueio na hora, clique em
**Autorizar cookies do navegador** na notificação, envie seu `cookies.txt` ou configure um **proxy**.

### Dicionário 📖 e miniabas

No canto inferior esquerdo ficam dois botões discretos: **⚙** (Configurações) e **📖** (Dicionário).

- O **Dicionário** é a documentação completa da Coxinha — cada tela, opção, comportamento, mensagem
  de erro, arquivo e cada função do código, com busca, índice A–Z, índice por categoria, fluxogramas
  clicáveis (da visão geral à execução técnica) e voltar/avançar. Ele abre em **miniabas**: painéis
  laterais à direita.
- Palavras com um pequeno **“i”** mostram uma explicação rápida ao passar o mouse; clicar abre a
  explicação completa.
- Botões da miniaba: **amarelo** minimiza (vira uma *abinha* na borda), **verde** maximiza, **vermelho**
  fecha. Arraste pela barra de cima para reordenar. Links dentro do Dicionário abrem uma nova página
  por cima, deixando uma *lombada* à esquerda para voltar.
- As animações e o comportamento das miniabas são configuráveis em Configurações › Miniabas e animações.

Para quem mexe no código: as entradas ficam em `app/dicionario/*.json` e o teste
`tests/test_dicionario.py` falha se algo do código, da interface, da API ou dos arquivos ficar sem
entrada. Toda mudança no código deve atualizar a entrada correspondente (e o histórico dela).

Downloads interrompidos (pausa, queda de energia, reinício) são **retomados** de onde pararam
graças aos arquivos `.part` do yt-dlp. Erros de rede são repetidos automaticamente (3 vezes, com
espera crescente: 5 s, 10 s, 20 s).

Depois de cada download o arquivo é conferido com **ffprobe**: ele precisa abrir, ter faixas de
áudio/vídeo e a duração deve bater com a do YouTube (tolerância de 2%).

### Nome dos arquivos

Padrão: `{canal}/{data_publicacao} - {titulo} [{id}].{ext}` → `jawed/2005-04-24 - Me at the zoo [jNQXAC9IVRw].mkv`

Campos disponíveis: `{canal}` `{data_publicacao}` `{ano}` `{titulo}` `{id}` `{ext}` `{playlist}`
`{indice}` `{resolucao}` `{fps}`. Os nomes são sanitizados (caracteres inválidos no Windows são
trocados) e o caminho fica sempre dentro da pasta de destino.

---

## Qualidade, contêineres e compatibilidade

| Predefinição | Seleção do yt-dlp | Contêiner (auto) |
|---|---|---|
| **Máxima qualidade** (padrão) | `bestvideo*+bestaudio/best`, sem limite | MKV |
| **Máxima compatível** | H.264 + AAC | MP4 |
| **Até 8K/4K/1440p/1080p/720p/480p** | melhor resolução ≤ limite (`-S res:N`, funciona com vídeos verticais) | MKV |
| **Somente áudio** | `bestaudio` → original (Opus/M4A, sem recodificar), MP3 320 kbps ou FLAC | — |
| **Avançado** | tabela com todos os formatos (ID, resolução, fps, codecs, HDR, tamanho) para escolher vídeo + áudio | MKV |

- Acima de 1080p o YouTube normalmente entrega **VP9 ou AV1 + Opus**. Por isso o padrão é **MKV**,
  que aceita tudo sem recodificar. Você pode forçar MP4 (o vídeo continua VP9/AV1 dentro do MP4).
- O vídeo **nunca é recodificado**, apenas remuxado — a não ser que você marque
  “Recodificar para MP4/H.264” nas opções extras (lento e com perda).
- HDR e 60 fps são preservados (o yt-dlp prefere HDR/60fps quando a resolução empata).
- A interface mostra avisos quando o formato pode não tocar em players comuns (AV1 em aparelhos
  antigos, VP9 em Apple antigos, HDR em telas SDR, MKV no iPhone, Opus em MP4).

---

## Cookies da sua conta

Necessários para **seus vídeos privados/não listados**, conteúdo com **restrição de idade**, vídeos
de membros, ou quando o YouTube pedir “confirme que você não é um robô”.

1. Instale no navegador uma extensão que exporte cookies no formato **Netscape `cookies.txt`**:
   - Chrome/Edge/Brave: **“Get cookies.txt LOCALLY”**
   - Firefox: **“cookies.txt”**
   > Prefira extensões de código aberto que funcionem só localmente. Cookies dão acesso à sua conta.
2. Recomendado: abra uma **janela anônima/privada**, faça login no YouTube, acesse `youtube.com`,
   exporte os cookies **desse site** e feche a janela (assim a sessão exportada não é invalidada pela
   navegação normal).
3. Na Coxinha: **Configurações → Cookies da sua conta → Enviar cookies.txt**.

O arquivo fica em `data/cookies.txt`, só na sua máquina, e é usado apenas pelo yt-dlp. Para
parar de usar, desmarque “Usar cookies” ou clique em “Apagar cookies”. Cookies expiram: se os
erros de login voltarem, exporte de novo.

---

## Atualizar o yt-dlp

O YouTube muda com frequência e versões antigas do yt-dlp param de funcionar. A Coxinha verifica
uma nova versão a cada inicialização e mostra um aviso.

- **Pela interface:** Configurações → **⬆ Atualizar yt-dlp** → **↻ Reiniciar a Coxinha**.
- **Manual:**
  ```bash
  .venv/bin/python -m pip install -U "yt-dlp[default,deno,curl-cffi]"     # Linux/macOS
  .venv\Scripts\python -m pip install -U "yt-dlp[default,deno,curl-cffi]"  # Windows
  ```
- **Docker:** o botão funciona, mas a atualização some quando o contêiner é recriado. Para tornar
  permanente: `docker compose build --pull --no-cache && docker compose up -d`.

---

## Acesso pela rede local

Por padrão a Coxinha só escuta em `127.0.0.1` (este computador). Para usar no celular:

```ini
# .env
COXINHA_HOST=0.0.0.0
COXINHA_PASSWORD=uma-senha-forte
```

Acesse `http://IP-DO-COMPUTADOR:8000` no celular (descubra o IP com `ipconfig` no Windows ou
`ip addr` no Linux). Acessos vindos do próprio computador não pedem senha; os da rede pedem uma vez
(cookie de sessão de 30 dias). **Não exponha a Coxinha na internet** — ela não foi feita para isso.
No Windows, o Firewall vai perguntar se pode liberar o Python na rede privada.

Dica: `http://IP:8000/?url=<link do vídeo>` já abre com a URL preenchida (útil para atalhos).

---

## Configuração

Há três camadas (a última vence): valores padrão → variáveis de ambiente / `.env`
(veja [`.env.example`](.env.example)) → alterações feitas na aba **Configurações**
(salvas em `data/settings.json`).

Host, porta, senha, `COXINHA_DATA_DIR` e `COXINHA_FFMPEG_LOCATION` só podem ser definidos pelo
ambiente/`.env`.

Estrutura:

```
coxinha-de-frango/
├── app/
│   ├── main.py         # FastAPI, rotas, WebSocket, login opcional
│   ├── downloader.py   # yt-dlp/ffmpeg: opções, análise, download, integridade, erros em PT
│   ├── queue.py        # fila assíncrona + threads, retomada, tentativas com backoff
│   ├── scheduler.py    # assinaturas (verificação periódica)
│   ├── models.py       # tabelas SQLite (SQLModel)
│   ├── config.py       # configurações, logs com rotação, detecção de ffmpeg/JS
│   ├── pastas.py       # mostrar na pasta, listar/criar pastas, janela nativa de seleção
│   ├── dicionario.py   # carga, varredura do código e verificação de completude do Dicionário
│   ├── dicionario/     # entradas do Dicionário (JSON)
│   └── static/         # index.html, app.js, miniabas.js, dicionario.js, CSS, icon.svg
├── launcher/           # launcher.py (origem do .exe), build_exe.py, ícone
├── CoxinhadeFrango.exe # inicializador para Windows (dois cliques)
├── data/               # coxinha.db, archive.txt, cookies.txt, settings.json, logs/ (fora do git)
├── downloads/          # destino padrão
└── tests/
```

---

## Linha de comando

O núcleo também funciona sem a interface:

```bash
python -m app.downloader "https://youtu.be/jNQXAC9IVRw" --info            # só analisa
python -m app.downloader "https://youtu.be/jNQXAC9IVRw" --qualidade 2160 --legendas
python -m app.downloader "https://youtu.be/jNQXAC9IVRw" --qualidade audio --audio mp3
```

---

## Solução de problemas

| Mensagem / sintoma | O que fazer |
|---|---|
| **ffmpeg não encontrado** | Instale (veja [Instalação](#instalação)), feche e reabra o terminal e reinicie a Coxinha. Ou defina `COXINHA_FFMPEG_LOCATION`. |
| **Vídeo indisponível na sua região** | Restrição geográfica do canal. Não há o que a Coxinha possa fazer. |
| **Este vídeo tem restrição de idade… / vídeo privado / exclusivo para membros** | Configure seus [cookies](#cookies-da-sua-conta) de uma conta com acesso. |
| **O YouTube pediu login/verificação anti-robô** | É um bloqueio do seu endereço de internet (atualizar o yt-dlp não resolve sozinho). A autocorreção espera e tenta de novo; para resolver na hora, autorize os cookies do navegador na notificação da Home, envie seu cookies.txt ou use um proxy. Diminuir os downloads simultâneos ajuda a não ser bloqueado. |
| **Trecho com alguns segundos a mais no início** | Normal sem “corte preciso”: o corte sem perda cai no quadro-chave anterior (até ~10 s). Marque “Corte preciso” para cortar exato (recodifica, é lento). |
| **Bloqueado mesmo trocando de VPN** | A VPN provavelmente só cobre o IPv4 e o YouTube chega a você pelo IPv6 do provedor. Desde a 1.2.3 a autocorreção tenta a rota IPv4 (saindo pela VPN) e a IPv6 e lembra a que funcionou. Se as duas estiverem bloqueadas, troque o servidor da VPN e clique em “Tentar de novo”. Cookies do Edge/Chrome/Brave só podem ser lidos com o navegador **fechado** na primeira vez. Desde a 1.2.4, se o servidor de vídeo indicado pelo YouTube não responder por essa rota (download parado em “Iniciando”), a Coxinha troca sozinha por um servidor alternativo do mesmo link. |
| **Trecho parado em “Conectando ao servidor do YouTube…”** | Corrigido na 1.2.2: o YouTube limitava o pedido único do ffmpeg a ~12 KB/s; agora ele pede em pedaços de 10 MiB e a fila mostra bytes, velocidade e tempo restante do trecho. Se voltar a acontecer, atualize o ffmpeg (versões antigas não têm `-request_size`). |
| **“Conexão lenta com o YouTube — tentando de novo”** | O servidor de vídeo do YouTube demorou a aceitar a conexão; a Coxinha reconecta e tenta de novo sozinha. |
| **Acesso negado (403)** | Quase sempre yt-dlp desatualizado: atualize e reinicie. |
| **Muitas requisições (429)** | Espere algumas horas, use cookies, reduza a concorrência e/ou defina limite de velocidade. |
| **Faltam resoluções altas / só aparece até 360p** | Falta runtime JavaScript: confira em Configurações → Sistema se aparece “deno” ou “node”. Reinstale `requirements.txt`. |
| **Formato solicitado não disponível** | No modo avançado, analise de novo (os IDs mudam) ou use uma predefinição. |
| **Falha na verificação de integridade** | O arquivo veio truncado. Clique em “Tentar novamente” (marque “Baixar mesmo se já baixado antes” se necessário). |
| **Erro de rede** | São feitas 3 novas tentativas automáticas; depois use “Tentar novamente”. O download continua do `.part`. |
| **Não toca no navegador** | MKV/AV1/HEVC dependem do navegador. Use ⬇ para baixar ou 📂 para abrir a pasta e um player como VLC/mpv. |
| **Quero baixar de novo um vídeo** | Marque “Baixar mesmo se já baixado antes”, ou remova a linha `youtube ID` de `data/archive.txt`. |
| **Home com caixas vazias, Dicionário vazio, botões de pasta sem efeito, “Campos não editáveis”** | Uma Coxinha antiga continua aberta (o código foi atualizado, mas o servidor não). Clique em **↻ Reiniciar a Coxinha agora** no aviso amarelo do topo, ou abra pelo `CoxinhadeFrango.exe`, que troca a instância antiga pela atual sozinho. |
| **“Mostrar na pasta” avisa que o arquivo foi movido** | Você moveu ou renomeou o vídeo: a Coxinha o procura pelo nome ou pelo `[ID]` perto das pastas de destino, atualiza o endereço e abre o lugar novo. Se não achar, abre a pasta mais próxima que ainda existe. |
| **“Abrir pasta” não faz nada** | A pasta abre no computador que roda a Coxinha (e não funciona dentro do Docker). |
| **Porta 8000 ocupada** | `COXINHA_PORT=8080` no `.env`. |
| **Esqueci a senha** | Edite `COXINHA_PASSWORD` no `.env` e reinicie. |

Logs detalhados: `data/logs/coxinha.log` (rotação automática, 5 × 2 MB). Para mais detalhes,
`COXINHA_LOG_LEVEL=DEBUG`.

---

## Desenvolvimento e testes

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Os testes cobrem validação de URL, montagem das opções do yt-dlp a partir das escolhas do
usuário, tradução de erros, a fila (concorrência, pausa/retomada, cancelamento, tentativas com
backoff, recuperação após reinício) e as assinaturas — tudo com mocks, sem baixar vídeos.

Documentação interativa da API: http://localhost:8000/api/docs

### Segurança

- Escuta só em `127.0.0.1` por padrão; senha opcional para a rede (cookie HttpOnly assinado com HMAC).
- Nenhum comando de shell é montado com entrada do usuário: o yt-dlp é usado como biblioteca e
  ffmpeg/ffprobe/pip são chamados com listas de argumentos fixos.
- URLs restritas aos domínios do YouTube; IDs de formato e idiomas validados por regex; templates
  de nome sem caminhos absolutos ou `..`; nomes de arquivo sanitizados.
- Apagar arquivos pela biblioteca só é permitido dentro da pasta de destino (ou de uma pasta escolhida num download pela página Baixar).
