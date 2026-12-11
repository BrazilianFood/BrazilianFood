/* Coxinha de Frango 🍗 — INÍCIO (Home): dashboard com painéis em tempo real.
 *
 * Abre ao clicar no ícone/nome da aplicação. Painéis: Agora (fila e gráfico de velocidade ao
 * vivo), Autocorreção e notificações, Sessão, Saúde do sistema, Disco, Biblioteca, Atividade
 * recente, Próximas verificações e Dica. Ver Dicionário › Início.
 */
"use strict";

/** Quantos segundos o gráfico de velocidade mostra. */
const PAINEL_JANELA_GRAFICO = 120;
/** A cada quantos ms o painel é recarregado do servidor enquanto visível. */
const PAINEL_INTERVALO_RECARGA = 15000;
/** Dicas exibidas no painel (com palavra-chave para o Dicionário). */
const PAINEL_DICAS = Object.freeze([
  ["DIC-CON-0061", "Quer só uma parte de um vídeo longo? Depois de analisar, arraste as bordas da barra de trechos."],
  ["DIC-CON-0040", "A Coxinha nunca baixa o mesmo vídeo duas vezes: ela consulta o archive.txt antes."],
  ["DIC-CON-0041", "Cadastre um canal em Assinaturas e os vídeos novos entram na fila sozinhos."],
  ["DIC-CON-0060", "Se o YouTube bloquear, a autocorreção tenta outras formas e reagenda os downloads sozinha."],
  ["DIC-CON-0044", "Vídeos privados ou com restrição de idade? Use os cookies da sua conta."],
  ["DIC-CON-0030", "MKV guarda qualquer codec sem perda; escolha “Máxima compatível” para tocar em qualquer aparelho."],
  ["DIC-CON-0017", "Viu um “i” ao lado de uma palavra? Passe o mouse para uma explicação rápida."],
  ["DIC-COM-0009", "Na fila, clique no caminho de um download concluído para abrir a pasta."],
  ["DIC-CON-0001", "Arraste uma miniaba pela barra de cima para mudar a ordem."],
]);

/** Estado do painel: últimos dados, histórico de velocidade, notificações e dica atual. */
const estadoPainel = { dados: null, recebidoEm: Date.now(), velocidades: [], notificacoes: [], dica: 0, inicioNavegador: Date.now() };

/** Rótulos e ícones dos estados das notificações. */
const NOTIF_ESTILO = Object.freeze({
  trabalhando: ["⏳", "Trabalhando"], resolvido: ["✔", "Resolvido"], acao: ["⚠", "Precisa de você"],
  falhou: ["✖", "Falhou"], info: ["ℹ", "Info"],
});

/** Carrega os dados do servidor e redesenha todos os painéis. */
async function carregarPainel() {
  try {
    const d = await api("/api/painel");
    estadoPainel.dados = d;
    estadoPainel.recebidoEm = Date.now();
    estadoPainel.notificacoes = d.autocorrecao.notificacoes;
    renderPainel();
    $("#painel-atualizado").textContent = `atualizado às ${new Date().toLocaleTimeString("pt-BR")}`;
  } catch (err) { /* login ou servidor fora do ar: o resto da interface avisa */ }
}

/** Redesenha todos os painéis com os dados atuais. */
function renderPainel() {
  if (!estadoPainel.dados) return;
  renderSessao();
  renderAgora();
  renderNotificacoes();
  renderSaude();
  renderDisco();
  renderBibliotecaPainel();
  renderAtividade();
  renderAssinaturasPainel();
}

/** Formata uma duração em segundos como “2 h 05 min” ou “35 s”. */
function fmtUptime(s) {
  s = Math.max(0, Math.floor(s));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
  if (h) return `${h} h ${String(m).padStart(2, "0")} min`;
  if (m) return `${m} min ${String(s % 60).padStart(2, "0")} s`;
  return `${s} s`;
}

function renderSessao() {
  const s = estadoPainel.dados.sessao;
  const uptime = s.uptime + (Date.now() - estadoPainel.recebidoEm) / 1000;
  const linhas = [
    ["No ar há", `<span id="sessao-uptime">${fmtUptime(uptime || s.uptime)}</span>`],
    ["Iniciada em", fmtDate(s.inicio)],
    ["Versão", `Coxinha ${esc(s.versao)} · yt-dlp ${esc(s.ytdlp)}`],
    ["Endereço", `${esc(s.host)}:${s.port}`],
    ["Seu acesso", s.acesso === "local" ? "deste computador" : `pela rede${s.senha ? " (com senha)" : ""}`],
    ["Esta aba aberta há", `<span id="sessao-aba">${fmtUptime((Date.now() - estadoPainel.inicioNavegador) / 1000)}</span>`],
    ["Sistema", `${esc(s.sistema)} · Python ${esc(s.python)} · PID ${s.pid}`],
  ];
  $("#sessao-dados").innerHTML = linhas.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
}

/** Painel “Agora”: contagens ao vivo (do WebSocket), velocidade total e tarefas ativas. */
function renderAgora() {
  const jobs = [...state.jobs.values()];
  const conta = (st) => jobs.filter((j) => j.status === st).length;
  const ativos = jobs.filter((j) => ["baixando", "processando"].includes(j.status));
  const vel = ativos.reduce((acc, j) => acc + (j.speed || 0), 0);
  $("#agora-numeros").innerHTML = [
    [ativos.length, "em andamento"], [conta("aguardando"), "aguardando"], [vel ? `${fmtBytes(vel)}/s` : "—", "velocidade total"],
    [conta("concluido"), "concluídos na lista"], [conta("erro"), "com erro"],
  ].map(([n, r]) => `<div><b>${n}</b><span>${r}</span></div>`).join("");
  $("#agora-lista").innerHTML = ativos.length ? ativos.map((j) => `
    <div class="agora-item"><span class="titulo" title="${esc(j.title || j.url)}">${esc(j.title || j.url)}</span>
      <div class="progress"><div style="width:${Math.min(100, j.progress || 0)}%"></div></div>
      <small class="muted">${esc(j.stage || "")} · ${(j.progress || 0).toFixed(1)}%${j.speed ? ` · ${fmtBytes(j.speed)}/s` : ""}</small></div>`).join("")
    : `<p class="muted">Nenhum download em andamento agora.</p>`;
  desenharGraficoVelocidade();
}

/** Guarda a velocidade total a cada segundo (para o gráfico). */
function amostrarVelocidade() {
  const vel = [...state.jobs.values()].filter((j) => j.status === "baixando").reduce((a, j) => a + (j.speed || 0), 0);
  estadoPainel.velocidades.push(vel);
  if (estadoPainel.velocidades.length > PAINEL_JANELA_GRAFICO) estadoPainel.velocidades.shift();
}

/** Desenha o gráfico de área da velocidade total nos últimos 2 minutos. */
function desenharGraficoVelocidade() {
  const c = $("#grafico-velocidade");
  if (!c || !c.isConnected) return;
  const larg = c.clientWidth || 300, alt = c.clientHeight || 90, dpr = window.devicePixelRatio || 1;
  if (c.width !== Math.round(larg * dpr)) { c.width = Math.round(larg * dpr); c.height = Math.round(alt * dpr); }
  const g = c.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, larg, alt);
  const v = estadoPainel.velocidades;
  const cs = getComputedStyle(document.documentElement);
  const ouro = cs.getPropertyValue("--gold").trim() || "#f5a524", linha = cs.getPropertyValue("--line").trim() || "#444";
  g.strokeStyle = linha;
  g.lineWidth = 1;
  g.beginPath(); g.moveTo(0, alt - 0.5); g.lineTo(larg, alt - 0.5); g.stroke();
  const max = Math.max(...v, 1);
  if (v.length < 2) return;
  const x = (i) => (i / (PAINEL_JANELA_GRAFICO - 1)) * larg + (larg * (PAINEL_JANELA_GRAFICO - v.length)) / (PAINEL_JANELA_GRAFICO - 1);
  const y = (val) => alt - 4 - (val / max) * (alt - 18);
  g.beginPath();
  v.forEach((val, i) => (i ? g.lineTo(x(i), y(val)) : g.moveTo(x(i), y(val))));
  g.strokeStyle = ouro; g.lineWidth = 2; g.stroke();
  g.lineTo(x(v.length - 1), alt); g.lineTo(x(0), alt); g.closePath();
  g.globalAlpha = 0.18; g.fillStyle = ouro; g.fill(); g.globalAlpha = 1;
  g.fillStyle = cs.getPropertyValue("--muted").trim() || "#999";
  g.font = "11px system-ui, sans-serif";
  g.fillText(`pico: ${fmtBytes(max)}/s · últimos 2 min`, 6, 12);
}

function renderNotificacoes() {
  const lista = estadoPainel.notificacoes;
  const ac = estadoPainel.dados?.autocorrecao;
  const cabecalho = ac ? `<p class="muted notif-estado">Forma em uso: <b>${esc(ac.estrategia_nome || "Padrão")}</b>${ac.bloqueio_restante
    ? ` · bloqueio do YouTube: nova tentativa em ~${Math.ceil(ac.bloqueio_restante / 60)} min` : ""}</p>` : "";
  $("#notif-lista").innerHTML = cabecalho + (lista.length ? lista.slice(0, 30).map((n) => {
    const [icone, rotulo] = NOTIF_ESTILO[n.status] || NOTIF_ESTILO.info;
    return `<div class="notif notif-${n.status}">
      <span class="notif-icone ${n.status === "trabalhando" ? "spin" : ""}">${icone}</span>
      <div><b>${esc(n.titulo)}</b> <small class="muted">${rotulo} · ${fmtDate(n.hora)}</small>
        <p>${esc(n.mensagem)}</p>
        ${n.acao ? `<button type="button" class="btn small primary" data-acao-notif="${esc(n.acao.tipo)}">${esc(n.acao.rotulo)}</button>` : ""}</div>
    </div>`;
  }).join("") : `<p class="muted">Tudo tranquilo: nenhum problema detectado. ✔</p>`);
  const pendente = lista.some((n) => ["acao", "falhou", "trabalhando"].includes(n.status));
  $("#brand-alerta").hidden = !pendente;
}

/** Recebe uma notificação em tempo real (WebSocket) e atualiza o painel. */
function receberNotificacao(n) {
  const i = estadoPainel.notificacoes.findIndex((x) => x.id === n.id);
  if (i >= 0) estadoPainel.notificacoes[i] = n; else estadoPainel.notificacoes.unshift(n);
  renderNotificacoes();
  if (n.status === "acao" || n.status === "resolvido") toast(`${n.titulo}: ${n.mensagem}`, n.status === "acao" ? "warning" : "success", 9000);
}

/** Executa a ação de uma notificação (ex.: autorizar os cookies do navegador). */
async function executarAcaoNotificacao(tipo) {
  if (tipo === "cookies_navegador") {
    const ok = confirm("Autorizar a Coxinha a usar a sessão do YouTube do seu navegador?\n\n"
      + "Ela vai ler, neste computador, os cookies do seu navegador (Firefox, Edge, Chrome…) e enviá-los "
      + "somente ao YouTube, como o próprio navegador faria. Você pode desligar isso a qualquer momento em Configurações.");
    if (!ok) return;
  }
  try {
    await api("/api/autocorrecao/acao", { method: "POST", body: { tipo } });
    toast(tipo === "limpar" ? "Notificações limpas." : "Pronto: tentando de novo agora.", "success");
    carregarPainel();
  } catch (err) { toast(err.message, "error"); }
}

function renderSaude() {
  const d = estadoPainel.dados;
  const st = d.saude, ac = d.autocorrecao;
  const itens = [
    [st.ffmpeg, "ffmpeg", st.ffmpeg ? "encontrado" : "não encontrado — veja Configurações"],
    [st.js.length > 0, "JavaScript para o YouTube", st.js.join(", ") || "nenhum runtime"],
    [st.ytdlp_atualizado, "yt-dlp", st.ytdlp_atualizado ? `atualizado (${esc(d.sessao.ytdlp)})` : "há versão nova"],
    [!ac.bloqueio_restante, "YouTube", ac.bloqueio_restante ? "bloqueio temporário — corrigindo" : "respondendo"],
    [true, "Cookies", st.cookies ? "cookies.txt ativo" : ac.cookies_navegador ? `do navegador (${esc(ac.cookies_navegador)})` : "não usados"],
    [true, "Proxy", st.proxy ? "ativo" : "não usado"],
  ];
  $("#saude-lista").innerHTML = itens.map(([ok, nome, txt]) =>
    `<li class="${ok ? "ok" : "ruim"}"><span>${ok ? "●" : "▲"}</span><b>${nome}</b><small>${txt}</small></li>`).join("");
}

function renderDisco() {
  const d = estadoPainel.dados.disco;
  if (!d.total) { $("#disco-dados").innerHTML = `<p class="muted">Não foi possível ler o disco.</p>`; return; }
  const usado = (100 * d.usado) / d.total;
  $("#disco-dados").innerHTML = `
    <div class="disco-livre"><b>${fmtBytes(d.livre)}</b> livres de ${fmtBytes(d.total)}</div>
    <div class="progress grande"><div style="width:${usado.toFixed(1)}%"></div></div>
    <small class="muted" title="${esc(d.pasta)}">📁 ${esc(d.pasta)}</small>
    ${d.livre < 5 * 1024 ** 3 ? `<p class="error">⚠ Pouco espaço livre: vídeos em 4K ocupam vários GB.</p>` : ""}`;
}

function renderBibliotecaPainel() {
  const b = estadoPainel.dados.biblioteca;
  $("#bib-numeros").innerHTML = [[b.total, "arquivos"], [fmtBytes(b.tamanho), "no disco"], [b.alta, "em 4K ou mais"]]
    .map(([n, r]) => `<div><b>${n}</b><span>${r}</span></div>`).join("");
  $("#bib-recentes").innerHTML = b.recentes.length ? b.recentes.map((it) => `
    <button type="button" class="bib-mini" data-ir-biblioteca title="${esc(it.title)}">
      <img src="${esc(it.thumbnail)}" alt="" loading="lazy" referrerpolicy="no-referrer"><span>${esc(it.title)}</span></button>`).join("")
    : `<p class="muted">Nada baixado ainda.</p>`;
}

function renderAtividade() {
  const a = estadoPainel.dados.atividade;
  $("#atividade-lista").innerHTML = a.length ? a.map((j) => `
    <li><span class="status ${j.status}">${STATUS_LABEL[j.status] || j.status}</span>
      <span class="titulo" title="${esc(j.titulo)}">${esc(j.titulo)}</span><small class="muted">${fmtDate(j.fim)}</small></li>`).join("")
    : `<li class="muted">Sem atividade ainda.</li>`;
}

function renderAssinaturasPainel() {
  const s = estadoPainel.dados.assinaturas;
  $("#assin-lista").innerHTML = s.length ? s.map((x) => `
    <li><span class="titulo" title="${esc(x.nome)}">${esc(x.nome)}</span>
      <small class="muted">${x.proxima ? fmtDate(x.proxima) : "verificando em breve"}</small></li>`).join("")
    : `<li class="muted">Nenhuma assinatura. <a href="#assinaturas">Cadastrar</a></li>`;
}

/** Mostra a próxima dica do painel. */
function mostrarDica() {
  const [id, texto] = PAINEL_DICAS[estadoPainel.dica % PAINEL_DICAS.length];
  $("#dica-texto").innerHTML = `${esc(texto)} <span class="kw" data-dic="${id}">saiba mais</span>`;
  estadoPainel.dica += 1;
}

/** Liga os botões do painel e os relógios (chamada uma vez pelo app.js). */
function iniciarPainel() {
  $("#brand-home").addEventListener("click", () => showTab("inicio"));
  $("#notif-tentar").addEventListener("click", () => executarAcaoNotificacao("tentar_agora"));
  $("#notif-limpar").addEventListener("click", () => executarAcaoNotificacao("limpar"));
  $("#notif-lista").addEventListener("click", (e) => {
    const b = e.target.closest("[data-acao-notif]");
    if (b) executarAcaoNotificacao(b.dataset.acaoNotif);
  });
  $("#bib-recentes").addEventListener("click", (e) => { if (e.target.closest("[data-ir-biblioteca]")) showTab("biblioteca"); });
  $("#dica-proxima").addEventListener("click", mostrarDica);
  mostrarDica();
  setInterval(() => {
    amostrarVelocidade();
    if ($("#tab-inicio").hidden || !estadoPainel.dados) return;
    renderAgora();
    const up = $("#sessao-uptime");
    if (up) up.textContent = fmtUptime(estadoPainel.dados.sessao.uptime + (Date.now() - estadoPainel.recebidoEm) / 1000);
    const aba = $("#sessao-aba");
    if (aba) aba.textContent = fmtUptime((Date.now() - estadoPainel.inicioNavegador) / 1000);
  }, 1000);
  setInterval(() => { if (!$("#tab-inicio").hidden) carregarPainel(); }, PAINEL_INTERVALO_RECARGA);
}
