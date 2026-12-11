/* Coxinha de Frango 🍗 — TRECHOS: escolher partes do vídeo para baixar.
 *
 * Após a análise de um vídeo, a barra de seleção cobre o vídeo inteiro. O usuário arrasta as
 * bordas (ou digita os tempos) e pode adicionar vários trechos; com mais de um, escolhe entre
 * um arquivo por trecho ou tudo num único arquivo. Ver Dicionário › Trechos.
 */
"use strict";

/** Cores dos trechos (repetem a partir do 7º). */
const TRECHO_CORES = Object.freeze(["#f5a524", "#5fc27a", "#69a7ff", "#e86fd0", "#ef5b4c", "#3fd0c9"]);
/** Duração mínima de um trecho (s) — a mesma exigida pelo servidor. */
const TRECHO_MINIMO = 1;

/** Estado da seleção: duração do vídeo e lista de trechos `{inicio, fim}` em segundos. */
const trechosEstado = { duracao: 0, lista: [] };

/** Converte segundos em H:MM:SS (ou M:SS). */
function segundosParaTexto(s) {
  s = Math.max(0, Math.round(s));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), seg = s % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(seg).padStart(2, "0")}` : `${m}:${String(seg).padStart(2, "0")}`;
}

/** Converte “1:02:03”, “2:03”, “75” ou “1h2m3s” em segundos (NaN se inválido). */
function textoParaSegundos(texto) {
  const t = String(texto).trim().toLowerCase().replace(",", ".");
  const hms = /^(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+(?:\.\d+)?)s)?$/.exec(t);
  if (hms && (hms[1] || hms[2] || hms[3])) return (+hms[1] || 0) * 3600 + (+hms[2] || 0) * 60 + (+hms[3] || 0);
  const partes = t.split(":");
  if (partes.some((p) => p === "" || isNaN(p))) return NaN;
  return partes.reduce((acc, p) => acc * 60 + Number(p), 0);
}

/** Prepara a seleção para um vídeo recém-analisado: um trecho cobrindo o vídeo todo. */
function iniciarTrechos(duracao) {
  const card = $("#trechos-card");
  trechosEstado.duracao = Math.floor(duracao || 0);
  trechosEstado.lista = trechosEstado.duracao ? [{ inicio: 0, fim: trechosEstado.duracao }] : [];
  card.hidden = !trechosEstado.duracao;
  $("#trecho-preciso").checked = false;
  document.querySelector('input[name="trechos-modo"][value="separados"]').checked = true;
  renderizarTrechos();
}

/** Verdadeiro quando a seleção é o vídeo inteiro (baixa normalmente, sem cortes). */
function trechosSaoVideoInteiro() {
  const l = trechosEstado.lista;
  return l.length === 1 && l[0].inicio <= 0 && l[0].fim >= trechosEstado.duracao;
}

/** Trechos a enviar ao servidor (vazio = vídeo inteiro), ordenados pelo início. */
function coletarTrechos() {
  if (!trechosEstado.duracao || trechosSaoVideoInteiro()) return [];
  return [...trechosEstado.lista].sort((a, b) => a.inicio - b.inicio).map((t) => ({ inicio: t.inicio, fim: t.fim }));
}

/** Desenha a barra (faixas e alças), a régua, a lista editável e o resumo. */
function renderizarTrechos() {
  const { duracao, lista } = trechosEstado;
  if (!duracao) return;
  const pct = (s) => (100 * s) / duracao;
  $("#trechos-barra").innerHTML = lista.map((t, i) => {
    const cor = TRECHO_CORES[i % TRECHO_CORES.length];
    return `<div class="trecho-faixa" data-i="${i}" style="left:${pct(t.inicio)}%;width:${pct(t.fim - t.inicio)}%;--cor:${cor}"
        title="Trecho ${i + 1}: ${segundosParaTexto(t.inicio)} → ${segundosParaTexto(t.fim)} (arraste para mover)">
      <span class="trecho-num">${i + 1}</span>
      <span class="trecho-alca ini" data-i="${i}" data-lado="inicio" tabindex="0" role="slider" aria-label="Início do trecho ${i + 1}"
        aria-valuemin="0" aria-valuemax="${duracao}" aria-valuenow="${Math.round(t.inicio)}" aria-valuetext="${segundosParaTexto(t.inicio)}"></span>
      <span class="trecho-alca fim" data-i="${i}" data-lado="fim" tabindex="0" role="slider" aria-label="Fim do trecho ${i + 1}"
        aria-valuemin="0" aria-valuemax="${duracao}" aria-valuenow="${Math.round(t.fim)}" aria-valuetext="${segundosParaTexto(t.fim)}"></span>
    </div>`;
  }).join("");
  $("#trechos-regua").innerHTML = [0, 0.25, 0.5, 0.75, 1].map((f) =>
    `<span style="left:${f * 100}%">${segundosParaTexto(f * duracao)}</span>`).join("");
  $("#trechos-lista").innerHTML = lista.map((t, i) => `
    <div class="trecho-linha" data-i="${i}" style="--cor:${TRECHO_CORES[i % TRECHO_CORES.length]}">
      <span class="trecho-bolinha">${i + 1}</span>
      <input type="text" class="trecho-tempo" data-lado="inicio" value="${segundosParaTexto(t.inicio)}" aria-label="Início do trecho ${i + 1}">
      <span class="muted">→</span>
      <input type="text" class="trecho-tempo" data-lado="fim" value="${segundosParaTexto(t.fim)}" aria-label="Fim do trecho ${i + 1}">
      <span class="muted trecho-dur">${segundosParaTexto(t.fim - t.inicio)}</span>
      ${lista.length > 1 ? `<button type="button" class="btn small ghost danger" data-remover="${i}" title="Remover trecho">✕</button>` : ""}
    </div>`).join("");
  const total = lista.reduce((acc, t) => acc + (t.fim - t.inicio), 0);
  $("#trechos-resumo").textContent = trechosSaoVideoInteiro()
    ? `vídeo inteiro · ${segundosParaTexto(duracao)}`
    : `${lista.length} trecho(s) · ${segundosParaTexto(total)} de ${segundosParaTexto(duracao)}`;
  $("#trechos-modo").hidden = lista.length < 2;
}

/** Ajusta um trecho respeitando os limites (0…duração, mínimo de 1 s) e redesenha. */
function ajustarTrecho(i, lado, valor) {
  const t = trechosEstado.lista[i];
  const d = trechosEstado.duracao;
  valor = Math.round(valor);
  if (lado === "inicio") t.inicio = Math.min(Math.max(0, valor), t.fim - TRECHO_MINIMO);
  else t.fim = Math.max(Math.min(d, valor), t.inicio + TRECHO_MINIMO);
  renderizarTrechos();
}

/** Acrescenta um trecho no maior espaço livre (ou ~10% do vídeo no fim). */
function adicionarTrecho() {
  const d = trechosEstado.duracao;
  const ocupados = [...trechosEstado.lista].sort((a, b) => a.inicio - b.inicio);
  let melhor = { inicio: 0, fim: 0 }, cursor = 0;
  for (const t of [...ocupados, { inicio: d, fim: d }]) {
    if (t.inicio - cursor > melhor.fim - melhor.inicio) melhor = { inicio: cursor, fim: t.inicio };
    cursor = Math.max(cursor, t.fim);
  }
  const tamanho = Math.max(TRECHO_MINIMO, Math.round(d * 0.1));
  const novo = melhor.fim - melhor.inicio >= TRECHO_MINIMO
    ? { inicio: melhor.inicio, fim: Math.min(melhor.fim, melhor.inicio + tamanho) }
    : { inicio: Math.max(0, d - tamanho), fim: d };
  // o 1º trecho “vídeo inteiro” encolhe para metade, para o novo ficar visível
  if (trechosSaoVideoInteiro()) {
    trechosEstado.lista[0].fim = Math.round(d / 2);
    novo.inicio = Math.round(d * 0.6);
    novo.fim = Math.min(d, novo.inicio + tamanho);
  }
  trechosEstado.lista.push(novo);
  renderizarTrechos();
}

/** Arrastar uma alça (muda início/fim) ou a faixa (move o trecho inteiro). */
function iniciarArrastoTrecho(ev) {
  const alca = ev.target.closest(".trecho-alca");
  const faixa = ev.target.closest(".trecho-faixa");
  if (!faixa || ev.button !== 0) return;
  ev.preventDefault();
  const barra = $("#trechos-barra").getBoundingClientRect();
  const i = Number(faixa.dataset.i);
  const t = trechosEstado.lista[i];
  const d = trechosEstado.duracao;
  const segundosNo = (x) => ((x - barra.left) / barra.width) * d;
  const inicioX = ev.clientX, origem = { ...t };
  const alvo = ev.target;
  alvo.setPointerCapture?.(ev.pointerId);
  document.body.classList.add("arrastando-trecho");
  const mover = (e) => {
    if (alca) { ajustarTrecho(i, alca.dataset.lado, segundosNo(e.clientX)); return; }
    const desloc = segundosNo(e.clientX) - segundosNo(inicioX);
    const tam = origem.fim - origem.inicio;
    const ini = Math.min(Math.max(0, Math.round(origem.inicio + desloc)), d - tam);
    t.inicio = ini;
    t.fim = ini + tam;
    renderizarTrechos();
  };
  const soltar = () => {
    document.removeEventListener("pointermove", mover);
    document.removeEventListener("pointerup", soltar);
    document.body.classList.remove("arrastando-trecho");
  };
  document.addEventListener("pointermove", mover);
  document.addEventListener("pointerup", soltar);
}

/** Liga os controles do cartão de trechos (chamada uma vez pelo app.js). */
function iniciarTrechosUI() {
  $("#trechos-barra").addEventListener("pointerdown", iniciarArrastoTrecho);
  $("#trechos-barra").addEventListener("keydown", (e) => {
    const alca = e.target.closest(".trecho-alca");
    if (!alca || !["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
    e.preventDefault();
    const i = Number(alca.dataset.i), lado = alca.dataset.lado;
    const passo = e.shiftKey ? 10 : 1;
    const atual = trechosEstado.lista[i][lado];
    const novo = { ArrowLeft: atual - passo, ArrowRight: atual + passo, Home: 0, End: trechosEstado.duracao }[e.key];
    ajustarTrecho(i, lado, novo);
    document.querySelector(`#trechos-barra .trecho-alca[data-i="${i}"][data-lado="${lado}"]`)?.focus();
  });
  $("#trechos-lista").addEventListener("change", (e) => {
    const campo = e.target.closest(".trecho-tempo");
    if (!campo) return;
    const i = Number(campo.closest(".trecho-linha").dataset.i);
    const valor = textoParaSegundos(campo.value);
    if (Number.isNaN(valor)) { toast("Tempo inválido. Use, por exemplo, 1:23 ou 1:02:03.", "warning"); renderizarTrechos(); return; }
    ajustarTrecho(i, campo.dataset.lado, valor);
  });
  $("#trechos-lista").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-remover]");
    if (!btn) return;
    trechosEstado.lista.splice(Number(btn.dataset.remover), 1);
    renderizarTrechos();
  });
  $("#trecho-add").addEventListener("click", adicionarTrecho);
  $("#trecho-reset").addEventListener("click", () => iniciarTrechos(trechosEstado.duracao));
}
