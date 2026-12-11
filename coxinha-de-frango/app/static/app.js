/* Coxinha de Frango — interface (JavaScript puro, sem build) */
"use strict";

// ------------------------------------------------------------------ utilidades
const $ = (sel, el = document) => el.querySelector(sel);
const $$ = (sel, el = document) => [...el.querySelectorAll(sel)];

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function fmtBytes(n) {
  if (!n && n !== 0) return "—";
  const u = ["B", "KB", "MB", "GB", "TB"];
  let i = 0;
  while (n >= 1024 && i < u.length - 1) { n /= 1024; i++; }
  return `${n.toFixed(n >= 100 || i === 0 ? 0 : 1)} ${u[i]}`;
}
function fmtDuration(s) {
  if (!s && s !== 0) return "";
  s = Math.round(s);
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
  return (h ? `${h}:${String(m).padStart(2, "0")}` : `${m}`) + `:${String(sec).padStart(2, "0")}`;
}
function fmtDate(iso) {
  if (!iso) return "";
  const d = new Date(iso.endsWith("Z") || iso.includes("+") ? iso : iso + "Z");
  return isNaN(d) ? iso : d.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}
function fmtPubDate(s) {
  if (!s) return "";
  const [y, m, d] = s.split("-");
  return d ? `${d}/${m}/${y}` : s;
}
function resLabel(h) {
  if (!h) return "";
  if (h >= 4320) return "8K";
  if (h >= 2160) return "4K";
  return `${h}p`;
}

function toast(message, type = "info", ms = 4500, coxinha = false) {
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = message;
  if (coxinha) el.insertAdjacentHTML("afterbegin", '<span class="coxinha" aria-hidden="true"></span>');
  $("#toasts").append(el);
  setTimeout(() => el.remove(), ms);
}

async function api(path, { method = "GET", body, form } = {}) {
  const opts = { method, headers: {} };
  if (form) opts.body = form;
  else if (body !== undefined) { opts.body = JSON.stringify(body); opts.headers["Content-Type"] = "application/json"; }
  const resp = await fetch(path, opts);
  if (resp.status === 401 && path !== "/api/login") { showLogin(); throw new Error("Faça login para continuar."); }
  let data = null;
  try { data = await resp.json(); } catch { /* sem corpo */ }
  if (!resp.ok) {
    let msg = data?.detail ?? `Erro ${resp.status}`;
    if (Array.isArray(msg)) msg = msg.map((d) => d.msg?.replace(/^Value error, /, "") ?? d).join("; ");
    throw new Error(msg);
  }
  return data;
}

// ------------------------------------------------------------------ tema e abas
const THEME_KEY = "coxinha-tema";
function applyTheme(t) { document.documentElement.dataset.theme = t; }
try { applyTheme(localStorage.getItem(THEME_KEY) || "dark"); } catch { applyTheme("dark"); }
$("#theme-toggle").addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
  applyTheme(next);
  try { localStorage.setItem(THEME_KEY, next); } catch { /* ignora */ }
});

const TABS = ["inicio", "baixar", "fila", "biblioteca", "assinaturas", "config"];
function showTab(name) {
  if (!TABS.includes(name)) name = "inicio";
  $$(".tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === name));
  TABS.forEach((t) => ($(`#tab-${t}`).hidden = t !== name));
  if (name === "biblioteca") loadLibrary(true);
  if (name === "assinaturas") loadSubscriptions();
  if (name === "config") loadSettings();
  if (name === "inicio") carregarPainel();
  if (location.hash !== `#${name}`) history.replaceState(null, "", `#${name}`);
}
$$(".tabs button").forEach((b) => b.addEventListener("click", () => showTab(b.dataset.tab)));
window.addEventListener("hashchange", () => showTab(location.hash.slice(1)));

// ------------------------------------------------------------------ login
function showLogin() {
  const dlg = $("#login");
  if (!dlg.open) dlg.showModal();
  $("#login-password").focus();
}
$("#login").addEventListener("cancel", (e) => e.preventDefault());
$("#login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("#login-error").textContent = "";
  try {
    await api("/api/login", { method: "POST", body: { password: $("#login-password").value } });
    $("#login").close();
    boot();
  } catch (err) { $("#login-error").textContent = err.message; }
});

// ------------------------------------------------------------------ estado
const state = {
  settings: null,
  defaults: null,
  analysis: null,
  selectedVideo: null,
  selectedAudio: null,
  jobs: new Map(),
  queueFilter: "",
  lib: { offset: 0, total: 0 },
  subs: [],
  status: null,
};

// ------------------------------------------------------------------ BAIXAR
$("#analyze-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  analyze($("#url-input").value, false);
});

async function analyze(url, asPlaylist) {
  const btn = $("#analyze-btn");
  btn.disabled = true;
  $("#options-panel").hidden = true;
  $("#analysis").innerHTML = `<div class="card loading">Analisando… (playlists e canais grandes podem demorar)</div>`;
  try {
    const data = await api("/api/analyze", { method: "POST", body: { url, as_playlist: asPlaylist } });
    state.analysis = data;
    state.selectedVideo = state.selectedAudio = null;
    renderAnalysis();
    applyDefaultsToForm();
    $("#options-panel").hidden = false;
    updateOptionsUI();
  } catch (err) {
    $("#analysis").innerHTML = `<div class="alert err">❌ ${esc(err.message)}</div>`;
  } finally {
    btn.disabled = false;
  }
}

function renderAnalysis() {
  const a = state.analysis;
  if (a.kind === "video") {
    const best = a.best;
    const tags = [];
    if (best?.height) tags.push(`<span class="tag hot">${esc(resLabel(best.height))}</span>`);
    if (best?.fps >= 50) tags.push(`<span class="tag hot">${Math.round(best.fps)}fps</span>`);
    if (best?.dynamic_range && best.dynamic_range !== "SDR") tags.push(`<span class="tag hot">${esc(best.dynamic_range)}</span>`);
    if (best?.vcodec) tags.push(`<span class="tag">${esc(codecName(best.vcodec))}</span>`);
    if (best?.acodec) tags.push(`<span class="tag">${esc(codecName(best.acodec))}</span>`);
    $("#analysis").innerHTML = `
      <div class="card video-head">
        <img src="${esc(a.thumbnail)}" alt="" referrerpolicy="no-referrer">
        <div>
          <h2>${esc(a.title)}</h2>
          <div class="meta">
            <span>📺 ${esc(a.channel || "—")}</span>
            ${a.duration ? `<span>⏱️ ${fmtDuration(a.duration)}</span>` : ""}
            ${a.upload_date ? `<span>📅 ${fmtPubDate(a.upload_date)}</span>` : ""}
            ${a.view_count ? `<span>👁️ ${a.view_count.toLocaleString("pt-BR")}</span>` : ""}
            ${a.chapters ? `<span>📑 ${a.chapters} capítulos</span>` : ""}
            ${a.subtitles?.length ? `<span>💬 legendas: ${esc(a.subtitles.slice(0, 8).join(", "))}${a.subtitles.length > 8 ? "…" : ""}</span>` : ""}
          </div>
          ${best ? `<div class="best-box"><b>Melhor disponível:</b> ${esc(best.resolution)} ${tags.join("")}
             ${best.filesize ? `<span class="muted">· ~${fmtBytes(best.filesize)}</span>` : ""}</div>` : ""}
          ${a.live_status === "is_live" ? `<div class="alert warn">Esta é uma transmissão ao vivo em andamento; o download pode não funcionar até ela terminar.</div>` : ""}
          ${a.has_playlist ? `<button class="btn ghost small" id="as-playlist" style="margin-top:10px">📃 Este link faz parte de uma playlist — analisar a playlist inteira</button>` : ""}
        </div>
      </div>`;
    $("#as-playlist")?.addEventListener("click", () => analyze(a.url, true));
    $("#preset-advanced").hidden = false;
    iniciarTrechos(a.live_status === "is_live" ? 0 : a.duration);
  } else {
    const n = a.entries.length;
    $("#analysis").innerHTML = `
      <div class="card">
        <div class="pl-head">
          <div><h2 style="margin:0">${esc(a.title || "Playlist")}</h2>
            <div class="meta"><span>${a.kind === "channel" ? "📺 Canal" : "📃 Playlist"}</span>${a.channel ? `<span>${esc(a.channel)}</span>` : ""}<span>${n} vídeo(s)</span></div></div>
          <div class="row">
            <button class="btn ghost small" id="sel-all">Marcar todos</button>
            <button class="btn ghost small" id="sel-none">Desmarcar</button>
          </div>
        </div>
        <input type="search" id="pl-filter" placeholder="Filtrar por título…" style="width:100%;margin-bottom:10px">
        <div class="pl-list" id="pl-list">
          ${a.entries.map((e, i) => `
            <label class="pl-item" data-title="${esc((e.title || "").toLowerCase())}">
              <input type="checkbox" data-i="${i}" checked>
              <img src="${esc(e.thumbnail)}" alt="" loading="lazy" referrerpolicy="no-referrer">
              <div><div class="t">${esc(e.title)}</div><small class="muted">${esc(e.channel || "")}${e.upload_date ? " · " + fmtPubDate(e.upload_date) : ""}</small></div>
              <span class="d muted">${fmtDuration(e.duration)}</span>
            </label>`).join("") || `<div class="empty">Nenhum vídeo encontrado.</div>`}
        </div>
      </div>`;
    const boxes = () => $$("#pl-list input[type=checkbox]");
    $("#sel-all").onclick = () => { boxes().forEach((b) => { if (!b.closest(".pl-item").hidden) b.checked = true; }); updateSelectionInfo(); };
    $("#sel-none").onclick = () => { boxes().forEach((b) => (b.checked = false)); updateSelectionInfo(); };
    $("#pl-list").addEventListener("change", updateSelectionInfo);
    $("#pl-filter").addEventListener("input", (ev) => {
      const q = ev.target.value.toLowerCase();
      $$("#pl-list .pl-item").forEach((it) => (it.hidden = q && !it.dataset.title.includes(q)));
    });
    $("#preset-advanced").hidden = true;
    iniciarTrechos(0);
  }
  updateSelectionInfo();
}

function codecName(c) {
  if (!c) return "";
  const l = c.toLowerCase();
  if (l.startsWith("av01")) return "AV1";
  if (l.startsWith("vp09") || l.startsWith("vp9")) return "VP9";
  if (l.startsWith("avc1") || l.startsWith("h264")) return "H.264";
  if (l.startsWith("hev1") || l.startsWith("hvc1")) return "H.265";
  if (l.startsWith("mp4a")) return "AAC";
  if (l.startsWith("opus")) return "Opus";
  return c.split(".")[0];
}

function updateSelectionInfo() {
  const a = state.analysis;
  if (!a || a.kind === "video") { $("#selection-info").textContent = ""; return; }
  const n = $$("#pl-list input:checked").length;
  $("#selection-info").textContent = `${n} de ${a.entries.length} selecionado(s)`;
}

function applyDefaultsToForm() {
  const d = state.defaults;
  if (!d) return;
  const q = document.querySelector(`input[name=quality][value="${d.quality}"]`);
  if (q) q.checked = true;
  $("#opt-container").value = d.container;
  $("#opt-audio").value = d.audio_format;
  $("#opt-sublangs").value = (d.subtitle_langs || ["pt", "en"]).join(",");
  $("#opt-thumb").checked = d.embed_thumbnail;
  $("#opt-meta").checked = d.embed_metadata;
  $("#opt-infojson").checked = d.write_info_json;
  $("#opt-template").placeholder = state.settings?.filename_template || "";
}

$("#presets").addEventListener("change", updateOptionsUI);
$("#opt-container").addEventListener("change", updateOptionsUI);

function currentQuality() {
  return document.querySelector("input[name=quality]:checked")?.value || "best";
}

function updateOptionsUI() {
  const q = currentQuality();
  $("#audio-field").hidden = !(q === "audio" || (q === "advanced" && state.selectedAudio && !state.selectedVideo));
  $("#container-field").hidden = q === "audio";
  $("#advanced-table").hidden = q !== "advanced";
  if (q === "advanced") renderFormatTable();
  renderWarnings();
}

function renderFormatTable() {
  const a = state.analysis;
  if (!a?.formats) return;
  const rows = a.formats.map((f) => {
    const sel = f.format_id === state.selectedVideo || f.format_id === state.selectedAudio;
    return `<tr data-id="${esc(f.format_id)}" data-kind="${f.kind}" class="${sel ? "sel" : ""}">
      <td>${sel ? "✔" : ""}</td>
      <td><code>${esc(f.format_id)}</code></td>
      <td>${f.kind === "audio" ? "🎵 áudio" : f.kind === "both" ? "🎬 vídeo+áudio" : "🎞️ vídeo"}</td>
      <td>${f.height ? esc(`${f.width}x${f.height}`) : "—"}</td>
      <td>${f.fps ? Math.round(f.fps) : "—"}</td>
      <td>${esc(codecName(f.vcodec) || "—")}</td>
      <td>${esc(codecName(f.acodec) || "—")}${f.abr ? ` <small class="muted">${Math.round(f.abr)}k</small>` : ""}</td>
      <td>${f.dynamic_range && f.dynamic_range !== "SDR" ? `<span class="tag hot">${esc(f.dynamic_range)}</span>` : "SDR"}</td>
      <td>${esc(f.ext)}</td>
      <td>${f.filesize ? "~" + fmtBytes(f.filesize) : "—"}</td>
      <td class="muted">${esc(f.language || "")} ${esc(f.note || "")}</td>
    </tr>`;
  }).join("");
  $("#advanced-table").innerHTML = `
    <p class="muted">Clique para escolher <b>um formato de vídeo</b> e <b>um de áudio</b> (ou só um deles). Selecionados:
      vídeo <code>${esc(state.selectedVideo || "—")}</code> · áudio <code>${esc(state.selectedAudio || "—")}</code></p>
    <div class="table-wrap"><table>
      <thead><tr><th></th><th>ID</th><th>Tipo</th><th>Resolução</th><th>FPS</th><th>Vídeo</th><th>Áudio</th><th>HDR</th><th>Ext</th><th>Tamanho</th><th>Obs.</th></tr></thead>
      <tbody>${rows}</tbody></table></div>`;
  $("#advanced-table tbody").addEventListener("click", (e) => {
    const tr = e.target.closest("tr");
    if (!tr) return;
    const id = tr.dataset.id;
    if (tr.dataset.kind === "audio") state.selectedAudio = state.selectedAudio === id ? null : id;
    else state.selectedVideo = state.selectedVideo === id ? null : id;
    updateOptionsUI();
  });
}

/** Avisos de compatibilidade (mesmas regras do backend). */
function compatWarnings(vcodec, acodec, hdr, container) {
  const w = [];
  const v = (vcodec || "").toLowerCase(), a = (acodec || "").toLowerCase();
  if (v.startsWith("av01")) w.push("AV1: pode não tocar em TVs, celulares e computadores mais antigos (sem decodificação AV1).");
  else if (v.startsWith("vp09") || v.startsWith("vp9")) w.push("VP9: não toca em alguns aparelhos Apple antigos e em TVs/players mais simples.");
  if (hdr && hdr !== "SDR") w.push(`${hdr}: em telas sem HDR as cores podem parecer lavadas.`);
  if (container === "mkv") w.push("MKV: ótimo para arquivo, mas iPhone/iPad e alguns navegadores não abrem direto.");
  if (container === "mp4" && a.startsWith("opus")) w.push("Opus dentro de MP4: alguns players antigos não reproduzem o áudio.");
  return w;
}

function predictVideo(q) {
  const a = state.analysis;
  if (!a?.formats) return null;
  const vids = a.formats.filter((f) => f.vcodec);
  const limit = /^\d+$/.test(q) ? Number(q) : Infinity;
  const pref = (c) => { const n = codecName(c); return { AV1: 4, VP9: 3, "H.265": 2, "H.264": 1 }[n] || 0; };
  const ok = vids.filter((f) => Math.min(f.width || f.height || 0, f.height || 0) <= limit);
  const pool = ok.length ? ok : vids;
  pool.sort((x, y) => (Math.min(y.width || 0, y.height || 0) - Math.min(x.width || 0, x.height || 0)) || ((y.fps || 0) - (x.fps || 0))
    || ((y.dynamic_range !== "SDR") - (x.dynamic_range !== "SDR")) || (pref(y.vcodec) - pref(x.vcodec)));
  return pool[0] || null;
}

function renderWarnings() {
  const q = currentQuality();
  const a = state.analysis;
  let warnings = [];
  const cont = $("#opt-container").value;
  const container = q === "audio" ? null : cont === "auto" ? (q === "compatible" ? "mp4" : "mkv") : cont;
  if (a?.kind === "video" && q !== "audio" && q !== "compatible") {
    let v, ac;
    if (q === "advanced") {
      v = a.formats.find((f) => f.format_id === state.selectedVideo);
      ac = a.formats.find((f) => f.format_id === state.selectedAudio);
    } else if (q === "best") {
      v = a.best; ac = a.best;
    } else {
      v = predictVideo(q); ac = a.best;
    }
    if (v || ac) warnings = compatWarnings(v?.vcodec, ac?.acodec, v?.dynamic_range, container);
  } else if (a?.kind !== "video" && container === "mkv" && q !== "compatible") {
    warnings = ["Vídeos acima de 1080p costumam vir em VP9/AV1 + Opus: serão salvos em MKV sem recodificar. Use “Máxima compatível” se precisar tocar em qualquer aparelho."];
  }
  if ($("#opt-recode").checked && q !== "audio") warnings.push("Recodificar leva muito tempo e reduz a qualidade. Só use se realmente precisar.");
  $("#compat-warnings").innerHTML = warnings.length
    ? `<div class="alert warn">⚠️ ${warnings.map(esc).join("\n⚠️ ")}</div>` : "";
}
$("#opt-recode").addEventListener("change", renderWarnings);

function collectOptions() {
  const q = currentQuality();
  const opts = {
    quality: q,
    container: $("#opt-container").value,
    audio_format: $("#opt-audio").value,
    subtitles: $("#opt-subs").checked,
    auto_subtitles: $("#opt-autosubs").checked,
    subtitle_langs: $("#opt-sublangs").value.split(",").map((s) => s.trim()).filter(Boolean),
    subtitle_mode: $("#opt-submode").value,
    subtitle_file_format: $("#opt-subfmt").value,
    embed_thumbnail: $("#opt-thumb").checked,
    embed_metadata: $("#opt-meta").checked,
    write_info_json: $("#opt-infojson").checked,
    recode_video: $("#opt-recode").checked,
    force: $("#opt-force").checked,
    filename_template: $("#opt-template").value.trim() || null,
    trechos: coletarTrechos(),
    trechos_modo: document.querySelector('input[name="trechos-modo"]:checked')?.value || "separados",
    corte_preciso: $("#trecho-preciso").checked,
    pasta_destino: pastaDestinoEscolhida(),
  };
  if (q === "advanced") {
    opts.video_format_id = state.selectedVideo;
    opts.audio_format_id = state.selectedAudio;
  }
  return opts;
}

$("#download-btn").addEventListener("click", async () => {
  const a = state.analysis;
  if (!a) return;
  const options = collectOptions();
  if (options.quality === "advanced" && !options.video_format_id && !options.audio_format_id) {
    toast("No modo avançado, escolha ao menos um formato na tabela.", "warning");
    return;
  }
  let items;
  if (a.kind === "video") {
    items = [{ url: a.url, video_id: a.id, title: a.title, channel: a.channel, duration: a.duration, thumbnail: a.thumbnail }];
  } else {
    items = $$("#pl-list input:checked").map((b) => {
      const e = a.entries[Number(b.dataset.i)];
      return { url: e.url, video_id: e.id, title: e.title, channel: e.channel || a.channel, duration: e.duration, thumbnail: e.thumbnail };
    });
    if (!items.length) { toast("Selecione ao menos um vídeo.", "warning"); return; }
  }
  const btn = $("#download-btn");
  btn.disabled = true;
  try {
    const res = await api("/api/downloads", { method: "POST", body: { items, options } });
    toast(`${res.created.length} vídeo(s) adicionados à fila!`, "success", 4500, true);
    showTab("fila");
  } catch (err) {
    toast(err.message, "error", 7000);
  } finally {
    btn.disabled = false;
  }
});

// ------------------------------------------------------------------ FILA
const STATUS_LABEL = {
  aguardando: "Aguardando", baixando: "Baixando", processando: "Processando", concluido: "Concluído",
  erro: "Erro", pausado: "Pausado", cancelado: "Cancelado", ignorado: "Já baixado",
};

async function loadJobs() {
  try {
    const jobs = await api("/api/jobs");
    state.jobs = new Map(jobs.map((j) => [j.id, j]));
    renderQueue();
  } catch (err) { /* mostrado no login */ }
}

function jobMatches(j) {
  const f = state.queueFilter;
  if (!f) return true;
  if (f === "ativas") return ["aguardando", "baixando", "processando", "pausado"].includes(j.status);
  if (f === "concluido") return ["concluido", "ignorado"].includes(j.status);
  return j.status === f;
}

function jobHTML(j) {
  const active = j.status === "baixando" || j.status === "processando";
  const speed = j.speed ? `${fmtBytes(j.speed)}/s` : "";
  const eta = j.eta != null && j.status === "baixando" ? `faltam ${fmtDuration(j.eta)}` : "";
  const size = j.total_bytes ? `${fmtBytes(j.downloaded_bytes || 0)} de ${fmtBytes(j.total_bytes)}` : "";
  const q = j.options?.quality;
  const qLabel = { best: "Máxima", compatible: "Compatível", audio: "Áudio", advanced: "Avançado" }[q] || (q ? `≤${resLabel(Number(q))}` : "");
  const btns = [];
  if (active || j.status === "aguardando") btns.push(`<button class="btn small" data-act="pause">⏸ Pausar</button>`);
  if (active || j.status === "aguardando" || j.status === "pausado") btns.push(`<button class="btn small danger" data-act="cancel">✕ Cancelar</button>`);
  if (j.status === "pausado") btns.push(`<button class="btn small" data-act="retry">▶ Retomar</button>`);
  if (["erro", "cancelado"].includes(j.status)) btns.push(`<button class="btn small" data-act="retry">↻ Tentar novamente</button>`);
  if (j.status === "concluido" && j.filepath) btns.push(`<button class="btn small" data-act="folder">📂 Mostrar na pasta</button>`);
  if (!active) btns.push(`<button class="btn small ghost" data-act="remove">🗑 Remover da lista</button>`);
  return `
    <img src="${esc(j.thumbnail || "/static/icon.svg")}" alt="" loading="lazy" referrerpolicy="no-referrer">
    <div style="min-width:0">
      <div class="title" title="${esc(j.title || j.url)}">${esc(j.title || j.url)}</div>
      <div class="sub">
        <span class="status ${j.status}">${STATUS_LABEL[j.status] || j.status}</span>
        ${j.channel ? `<span>${esc(j.channel)}</span>` : ""}
        ${qLabel ? `<span>${esc(qLabel)}</span>` : ""}
        ${j.options?.trechos?.length ? `<span title="Baixando só parte do vídeo">✂ ${j.options.trechos.length} trecho(s)${j.options.trechos_modo === "unico" && j.options.trechos.length > 1 ? " · arquivo único" : ""}</span>` : ""}
        ${j.stage ? `<span>${esc(j.stage)}</span>` : ""}
      </div>
      <div class="progress"><div style="width:${Math.max(0, Math.min(100, j.progress || 0))}%"></div></div>
      <div class="sub" style="margin-top:4px">
        <span>${(j.progress || 0).toFixed(1)}%</span>${speed ? `<span>⚡ ${speed}</span>` : ""}${size ? `<span>${size}</span>` : ""}${eta ? `<span>⏳ ${eta}</span>` : ""}
        ${j.retry_in ? `<span>nova tentativa em ${j.retry_in}s</span>` : ""}
      </div>
      ${j.error && j.status !== "concluido" ? `<div class="err-msg">${esc(j.error)}</div>` : ""}
      ${j.filepath && j.status === "concluido" ? `<div class="sub"><button class="folder-link" data-act="folder" title="Mostrar na pasta">📁 ${esc(j.filepath)}</button></div>` : ""}
      <div class="btns">${btns.join("")}</div>
    </div>`;
}

function renderQueue() {
  const list = $("#queue-list");
  const jobs = [...state.jobs.values()].sort((a, b) => b.id - a.id).filter(jobMatches);
  if (!jobs.length) {
    list.innerHTML = `<div class="empty"><span class="coxinha big" aria-hidden="true"></span>Nenhum download por aqui. Cole uma URL na aba Baixar!</div>`;
  } else {
    list.innerHTML = jobs.map((j) => `<div class="job" data-id="${j.id}" data-status="${j.status}">${jobHTML(j)}</div>`).join("");
  }
  updateBadge();
}

function updateJob(job) {
  state.jobs.set(job.id, job);
  const el = document.querySelector(`.job[data-id="${job.id}"]`);
  if (el && jobMatches(job)) {
    el.dataset.status = job.status;
    el.innerHTML = jobHTML(job);
    updateBadge();
  } else {
    renderQueue();
  }
}

function updateBadge() {
  const n = [...state.jobs.values()].filter((j) => ["aguardando", "baixando", "processando"].includes(j.status)).length;
  const b = $("#queue-badge");
  b.hidden = !n;
  b.textContent = n;
}

/** Mostra o resultado de "Mostrar na pasta": sucesso simples, ou aviso quando o arquivo tinha sido movido. */
function avisarPastaAberta(r) {
  toast(r.message, r.aviso ? "warning" : "success", r.aviso ? 10000 : 4500);
}

$("#queue-list").addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const id = btn.closest(".job").dataset.id;
  const act = btn.dataset.act;
  btn.disabled = true;
  try {
    if (act === "remove") await api(`/api/jobs/${id}`, { method: "DELETE" });
    else if (act === "folder") {
      const r = await api(`/api/jobs/${id}/open-folder`, { method: "POST" });
      avisarPastaAberta(r);
      btn.disabled = false;
      if (r.aviso) loadJobs(); // o endereço pode ter sido atualizado (arquivo movido)
    } else await api(`/api/jobs/${id}/${act}`, { method: "POST" });
  } catch (err) { toast(err.message, "error"); btn.disabled = false; }
});
$("#queue-filters").addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if (!chip) return;
  $$("#queue-filters .chip").forEach((c) => c.classList.toggle("active", c === chip));
  state.queueFilter = chip.dataset.filter;
  renderQueue();
});
$("#clear-finished").addEventListener("click", async () => {
  const r = await api("/api/jobs-clear", { method: "POST" });
  toast(`${r.removed} tarefa(s) removida(s) da lista.`);
});

// ------------------------------------------------------------------ WebSocket
let ws = null, wsRetry = 1000;
function connectWS() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  ws = new WebSocket(`${proto}://${location.host}/ws`);
  ws.onopen = () => { wsRetry = 1000; loadJobs(); };
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.type === "job") updateJob(msg.job);
    else if (msg.type === "job_removed") { state.jobs.delete(msg.id); renderQueue(); }
    else if (msg.type === "notice") toast(msg.message, msg.level === "warning" ? "warning" : "info", 8000, true);
    else if (msg.type === "notificacao") receberNotificacao(msg.notificacao);
    else if (msg.type === "library_changed" && !$("#tab-biblioteca").hidden) loadLibrary(true);
    else if (msg.type === "subscription" && !$("#tab-assinaturas").hidden) loadSubscriptions();
  };
  ws.onclose = (ev) => {
    if (ev.code === 4401) { showLogin(); return; }
    setTimeout(connectWS, wsRetry);
    wsRetry = Math.min(wsRetry * 2, 15000);
  };
}

// ------------------------------------------------------------------ BIBLIOTECA
let libTimer = null;
$("#library-filters").addEventListener("input", () => { clearTimeout(libTimer); libTimer = setTimeout(() => loadLibrary(true), 250); });
$("#library-filters").addEventListener("submit", (e) => e.preventDefault());
$("#lib-more").addEventListener("click", () => loadLibrary(false));

async function loadLibrary(reset) {
  if (reset) state.lib.offset = 0;
  const p = new URLSearchParams({ limit: 60, offset: state.lib.offset, sort: $("#lib-sort").value });
  if ($("#lib-q").value) p.set("q", $("#lib-q").value);
  if ($("#lib-channel").value) p.set("channel", $("#lib-channel").value);
  if ($("#lib-media").value) p.set("media", $("#lib-media").value);
  if ($("#lib-from").value) p.set("date_from", $("#lib-from").value);
  if ($("#lib-to").value) p.set("date_to", $("#lib-to").value);
  const res = $("#lib-res").value;
  if (res) {
    const [lo, hi] = res.split("-");
    if (lo) p.set("min_height", lo);
    if (hi) p.set("max_height", hi);
  }
  try {
    const [data, stats] = await Promise.all([api(`/api/library?${p}`), reset ? api("/api/library/stats") : null]);
    if (stats) renderStats(stats);
    const html = data.items.map(libItemHTML).join("");
    if (reset) $("#library-list").innerHTML = html || `<div class="empty" style="grid-column:1/-1"><span class="big-emoji">📚</span>Nada encontrado na biblioteca.</div>`;
    else $("#library-list").insertAdjacentHTML("beforeend", html);
    state.lib.offset += data.items.length;
    state.lib.total = data.total;
    $("#lib-more").hidden = state.lib.offset >= data.total;
  } catch (err) { toast(err.message, "error"); }
}

const PLAYABLE = ["mp4", "m4v", "webm", "mkv", "mov", "m4a", "mp3", "opus", "ogg", "flac", "wav"];
function libItemHTML(it) {
  const tags = [];
  if (it.fps >= 50) tags.push(`${Math.round(it.fps)}fps`);
  if (it.dynamic_range && it.dynamic_range !== "SDR") tags.push(it.dynamic_range);
  if (it.vcodec) tags.push(codecName(it.vcodec));
  if (it.acodec) tags.push(codecName(it.acodec));
  if (it.ext) tags.push(it.ext.toUpperCase());
  return `
    <div class="lib-item ${it.exists ? "" : "missing"}" data-id="${it.id}">
      <div class="thumb">
        <img src="${esc(it.thumbnail)}" alt="" loading="lazy" referrerpolicy="no-referrer">
        ${it.height ? `<span class="res">${esc(resLabel(it.height))}</span>` : it.audio_only ? `<span class="res">🎵</span>` : ""}
        ${it.duration ? `<span class="dur">${fmtDuration(it.duration)}</span>` : ""}
      </div>
      <div class="body">
        <div class="t" title="${esc(it.title)}">${esc(it.title)}</div>
        <div class="muted" style="font-size:.85rem">${esc(it.channel || "")}${it.upload_date ? " · " + fmtPubDate(it.upload_date) : ""}</div>
        <div>${tags.map((t) => `<span class="tag">${esc(t)}</span>`).join("")}</div>
        <div class="muted" style="font-size:.8rem">${fmtBytes(it.filesize)} · baixado em ${fmtDate(it.downloaded_at)}
          ${it.integrity === "ok" ? ' · <span title="Verificado com ffprobe">✔ íntegro</span>' : ""}</div>
        <div class="path">${it.exists
          ? `<button class="folder-link" data-act="folder" title="Mostrar na pasta">📁 ${esc(it.filepath)}</button>`
          : `⚠️ arquivo não encontrado · ${esc(it.filepath)}`}</div>
        <div class="btns">
          ${it.exists && PLAYABLE.includes(it.ext) ? `<button class="btn small" data-act="play">▶ Reproduzir</button>` : ""}
          ${it.exists ? `<button class="btn small ghost" data-act="folder">📂 Mostrar na pasta</button>` : ""}
          ${it.exists ? `<a class="btn small ghost" href="/api/library/${it.id}/file?download=true">⬇</a>` : ""}
          <a class="btn small ghost" href="https://www.youtube.com/watch?v=${esc(it.video_id)}" target="_blank" rel="noopener noreferrer" title="Abrir no YouTube">↗</a>
          <button class="btn small ghost danger" data-act="delete" title="Remover">🗑</button>
        </div>
      </div>
    </div>`;
}

function renderStats(s) {
  const channels = s.by_channel.length;
  const top = s.by_height.filter((h) => h.height >= 2160).reduce((acc, h) => acc + h.count, 0);
  $("#library-stats").innerHTML = `
    <div class="stat"><b>${s.count}</b><span>arquivos</span></div>
    <div class="stat"><b>${fmtBytes(s.size)}</b><span>espaço ocupado</span></div>
    <div class="stat"><b>${channels}</b><span>canais</span></div>
    <div class="stat"><b>${top}</b><span>em 4K ou mais</span></div>`;
  const sel = $("#lib-channel"), cur = sel.value;
  sel.innerHTML = `<option value="">Todos os canais</option>` +
    s.by_channel.filter((c) => c.channel !== "—").map((c) => `<option value="${esc(c.channel)}">${esc(c.channel)} (${c.count})</option>`).join("");
  sel.value = cur;
  $("#channel-table").innerHTML = s.by_channel.length ? `<div class="table-wrap"><table>
    <thead><tr><th>Canal</th><th>Vídeos</th><th>Espaço</th><th></th></tr></thead><tbody>
    ${s.by_channel.map((c) => `<tr><td>${esc(c.channel)}</td><td>${c.count}</td><td>${fmtBytes(c.size)}</td>
      <td style="width:40%"><div class="progress"><div style="width:${s.size ? (100 * c.size / s.size).toFixed(1) : 0}%"></div></div></td></tr>`).join("")}
    </tbody></table></div>` : `<p class="muted">Sem dados ainda.</p>`;
}

$("#library-list").addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const card = btn.closest(".lib-item");
  const id = card.dataset.id;
  const title = card.querySelector(".t").textContent;
  try {
    if (btn.dataset.act === "play") openPlayer(id, title, card);
    else if (btn.dataset.act === "folder") {
      const r = await api(`/api/library/${id}/open-folder`, { method: "POST" });
      avisarPastaAberta(r);
      if (r.aviso) loadLibrary(true);
    }
    else if (btn.dataset.act === "delete") {
      if (!confirm(`Remover "${title}" da biblioteca?`)) return;
      const alsoFile = confirm("Também APAGAR o arquivo do disco? Isso não pode ser desfeito.\n\nOK = apagar o arquivo · Cancelar = manter o arquivo");
      const r = await api(`/api/library/${id}?delete_file=${alsoFile}`, { method: "DELETE" });
      toast(r.file_deleted ? "Removido e arquivo apagado." : "Removido da biblioteca (arquivo mantido).", "success");
      loadLibrary(true);
    }
  } catch (err) { toast(err.message, "error"); }
});

function openPlayer(id, title, card) {
  const audio = card.querySelector(".res")?.textContent === "🎵";
  const src = `/api/library/${id}/file`;
  $("#player-title").textContent = title;
  $("#player-body").innerHTML = audio
    ? `<audio src="${src}" controls autoplay></audio>`
    : `<video src="${src}" controls autoplay playsinline></video>
       <p class="muted" style="padding:6px 14px;margin:0">Se não tocar, o navegador não suporta este codec/contêiner (ex.: MKV no Safari, AV1 em aparelhos antigos). Use ⬇ ou 📂.</p>`;
  $("#player").showModal();
}
$("#player-close").addEventListener("click", () => $("#player").close());
$("#player").addEventListener("close", () => ($("#player-body").innerHTML = ""));

// ------------------------------------------------------------------ ASSINATURAS
async function loadSubscriptions() {
  try {
    state.subs = await api("/api/subscriptions");
    renderSubs();
  } catch (err) { toast(err.message, "error"); }
}

function renderSubs() {
  const list = $("#sub-list");
  if (!state.subs.length) {
    list.innerHTML = `<div class="empty"><span class="big-emoji">🔔</span>Nenhuma assinatura ainda.</div>`;
    return;
  }
  list.innerHTML = state.subs.map((s) => {
    const q = s.options?.quality;
    const qLabel = { best: "Máxima", compatible: "Compatível", audio: "Áudio" }[q] || `≤${resLabel(Number(q))}`;
    const every = s.interval_hours >= 24 ? `${+(s.interval_hours / 24).toFixed(1)} dia(s)` : `${s.interval_hours} h`;
    return `<div class="subcard ${s.enabled ? "" : "disabled"}" data-id="${s.id}">
      <div style="min-width:0;flex:1 1 260px">
        <div class="name">${s.kind === "playlist" ? "📃" : "📺"} ${esc(s.name || "(nome ao verificar)")}</div>
        <div class="url">${esc(s.url)}</div>
        <div class="info">A cada ${every} · ${esc(qLabel)} ·
          ${s.checking ? `<span class="spin coxinha" aria-hidden="true"></span> verificando…` : s.last_checked ? `última: ${fmtDate(s.last_checked)} — ${esc(s.last_result || "")}` : "ainda não verificada"}
          ${s.next_check && s.enabled ? ` · próxima: ${fmtDate(s.next_check)}` : ""}</div>
      </div>
      <div class="row wrap">
        <button class="btn small" data-act="check" ${s.checking ? "disabled" : ""}>↻ Verificar agora</button>
        <button class="btn small ghost" data-act="toggle">${s.enabled ? "⏸ Desativar" : "▶ Ativar"}</button>
        <button class="btn small ghost danger" data-act="delete">🗑</button>
      </div>
    </div>`;
  }).join("");
}

$("#sub-list").addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const id = btn.closest(".subcard").dataset.id;
  const sub = state.subs.find((s) => String(s.id) === id);
  btn.disabled = true;
  try {
    if (btn.dataset.act === "check") {
      const r = await api(`/api/subscriptions/${id}/check`, { method: "POST" });
      toast(r.message, r.ok ? "success" : "error");
    } else if (btn.dataset.act === "toggle") {
      await api(`/api/subscriptions/${id}`, { method: "PATCH", body: { enabled: !sub.enabled } });
    } else if (btn.dataset.act === "delete") {
      if (!confirm("Remover esta assinatura? Os vídeos já baixados continuam no disco.")) { btn.disabled = false; return; }
      await api(`/api/subscriptions/${id}`, { method: "DELETE" });
    }
    loadSubscriptions();
  } catch (err) { toast(err.message, "error"); btn.disabled = false; }
});

$("#sub-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const options = { ...(state.defaults || {}), quality: $("#sub-quality").value };
  try {
    await api("/api/subscriptions", {
      method: "POST",
      body: {
        url: $("#sub-url").value, interval_hours: Number($("#sub-interval").value), options,
        only_new: $("#sub-onlynew").checked, scan_limit: Number($("#sub-limit").value),
      },
    });
    $("#sub-url").value = "";
    toast("Assinatura criada! Verificando agora…", "success");
    loadSubscriptions();
  } catch (err) { toast(err.message, "error", 7000); }
});

// ------------------------------------------------------------------ CONFIGURAÇÕES
async function loadSettings() {
  try {
    const [cfg, status] = await Promise.all([api("/api/settings"), api("/api/status")]);
    state.settings = cfg.settings;
    state.defaults = cfg.defaults;
    state.status = status;
    fillSettingsForm();
    renderSystemStatus();
  } catch (err) { toast(err.message, "error"); }
}

function fillSettingsForm() {
  const form = $("#settings-form");
  for (const el of form.elements) {
    if (!el.name || !(el.name in state.settings)) continue;
    if (el.type === "checkbox") el.checked = !!state.settings[el.name];
    else el.value = state.settings[el.name] ?? "";
  }
  $("#use-cookies").checked = state.settings.use_cookies;
  const present = state.settings.cookies_present;
  $("#cookie-status").className = `pill ${present ? "ok" : ""}`;
  $("#cookie-status").textContent = present ? "🍪 cookies.txt salvo" : "nenhum cookies.txt";
  $("#cookie-delete").hidden = !present;
}

function renderSystemStatus() {
  const s = state.status;
  const y = s.ytdlp;
  const ff = s.ffmpeg;
  $("#system-status").innerHTML = `
    <h3>Sistema</h3>
    <div class="sys-grid">
      <div><h4>yt-dlp</h4>
        <div>Em uso: <b>${esc(y.loaded)}</b>${y.installed && y.installed !== y.loaded ? ` · instalado: <b>${esc(y.installed)}</b>` : ""}</div>
        <div class="muted">Mais recente: ${esc(y.latest || "desconhecida")}</div>
        <div style="margin-top:8px">${y.restart_required ? `<span class="pill warn">reinicie para usar a nova versão</span>`
          : y.update_available ? `<span class="pill warn">atualização disponível</span>` : y.latest ? `<span class="pill ok">atualizado</span>` : ""}</div>
        <div class="row wrap" style="margin-top:10px">
          <button class="btn small" id="ytdlp-update" data-canal="estavel">⬆ Atualizar (estável)</button>
          <button class="btn small ghost" id="ytdlp-nightly" data-canal="nightly" title="Versão de desenvolvimento, com as correções mais recentes">⬆ Nightly</button>
          ${y.restart_required ? `<button class="btn small primary" id="restart-btn">↻ Reiniciar a Coxinha</button>` : ""}
        </div>
      </div>
      <div><h4>ffmpeg</h4>
        ${ff.ok ? `<span class="pill ok">✔ ffmpeg ${esc(ff.ffmpeg.version || "")}</span><div class="muted" style="margin-top:6px;word-break:break-all">${esc(ff.ffmpeg.path)}</div>`
          : `<span class="pill err">✕ não encontrado</span>`}
      </div>
      <div><h4>JavaScript (YouTube)</h4>
        ${s.js_runtimes.length ? `<span class="pill ok">✔ ${esc(s.js_runtimes.join(", "))}</span>`
          : `<span class="pill warn">nenhum</span><div class="muted" style="margin-top:6px">Instale o Deno ou Node.js para liberar todos os formatos.</div>`}
      </div>
      <div><h4>Aplicação</h4>
        <div>Coxinha ${esc(s.app_version)} · ${esc(s.platform)}${s.docker ? " (Docker)" : ""}</div>
        <div class="muted">Endereço: ${esc(state.settings.host)}:${state.settings.port} · senha ${state.settings.password_enabled ? "ativada" : "desativada"}</div>
      </div>
    </div>
    <pre class="log" id="update-log" hidden></pre>`;
  $("#ytdlp-update").addEventListener("click", () => updateYtdlp("estavel"));
  $("#ytdlp-nightly").addEventListener("click", () => updateYtdlp("nightly"));
  $("#restart-btn")?.addEventListener("click", restartApp);
  renderGlobalAlerts();
}

function renderGlobalAlerts() {
  const s = state.status;
  if (!s) return;
  const alerts = [];
  if (s.ffmpeg_instructions) alerts.push(`<div class="alert err">⚠️ ${esc(s.ffmpeg_instructions)}</div>`);
  if (s.ytdlp.update_available && !s.ytdlp.restart_required) alerts.push(`<div class="alert info">🔔 Nova versão do yt-dlp disponível (${esc(s.ytdlp.latest)}). O YouTube muda com frequência — <a href="#config">atualize nas Configurações</a>.</div>`);
  $("#global-alerts").innerHTML = alerts.join("");
}

async function updateYtdlp(canal = "estavel") {
  const btn = $(canal === "nightly" ? "#ytdlp-nightly" : "#ytdlp-update");
  btn.disabled = true;
  btn.textContent = "Atualizando…";
  try {
    const r = await api(`/api/ytdlp/update?canal=${canal}`, { method: "POST" });
    const log = $("#update-log");
    log.hidden = false;
    log.textContent = r.output;
    toast(r.ok ? (r.restart_required ? `yt-dlp ${r.installed} instalado. Reinicie a Coxinha para usar.`
      : `yt-dlp ${r.loaded} em uso (já carregado, sem reiniciar).`) : "Falha ao atualizar o yt-dlp (veja o log).", r.ok ? "success" : "error", 8000);
    const status = await api("/api/status");
    state.status = status;
    renderSystemStatus();
    $("#update-log").hidden = false;
    $("#update-log").textContent = r.output;
  } catch (err) { toast(err.message, "error"); btn.disabled = false; }
}

async function restartApp() {
  if (!confirm("Reiniciar a Coxinha agora? Downloads em andamento serão retomados depois.")) return;
  await api("/api/restart", { method: "POST" });
  toast("Reiniciando… a página recarrega em alguns segundos.");
  const aguardarVolta = () => {
    fetch("/api/auth").then((r) => (r.ok ? location.reload() : setTimeout(aguardarVolta, 1500))).catch(() => setTimeout(aguardarVolta, 1500));
  };
  setTimeout(aguardarVolta, 4000);
}

$("#settings-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  // envia só o que mudou: menos chance de esbarrar num campo que o servidor não conhece
  const changes = {};
  for (const el of e.target.elements) {
    if (!el.name) continue;
    let valor;
    if (el.type === "checkbox") valor = el.checked;
    else if (el.type === "number") valor = Number(el.value);
    else valor = el.value.trim();
    if (state.settings && String(state.settings[el.name] ?? "") === String(valor)) continue;
    changes[el.name] = valor;
  }
  if (!Object.keys(changes).length) { toast("Nada mudou.", "info"); return; }
  const pastaAntiga = state.settings?.download_dir;
  try {
    const r = await api("/api/settings", { method: "PUT", body: changes });
    state.settings = r.settings;
    state.defaults = r.defaults;
    fillSettingsForm();
    if (!pastaDestinoEscolhida() || $("#opt-pasta").value.trim() === pastaAntiga) definirPastaBaixar(r.settings.download_dir);
    toast("Configurações salvas.", "success");
  } catch (err) {
    const velho = /não editáveis/i.test(err.message);
    toast(velho ? `${err.message} — o servidor em execução está desatualizado: reinicie a Coxinha.` : err.message, "error", 9000);
    if (velho) verificarVersao();
  }
});

// ------------------------------------------------------------------ pasta de destino (página Baixar)
/** Pasta escolhida na página Baixar, ou null quando é a mesma das Configurações. */
function pastaDestinoEscolhida() {
  const valor = $("#opt-pasta").value.trim();
  return valor && valor !== state.settings?.download_dir ? valor : null;
}

/** Preenche o campo "Salvar em" e mostra se é a pasta padrão ou uma escolhida só para este download. */
function definirPastaBaixar(caminho) {
  $("#opt-pasta").value = caminho || state.settings?.download_dir || "";
  atualizarInfoPastaBaixar();
}

function atualizarInfoPastaBaixar() {
  const outra = !!pastaDestinoEscolhida();
  $("#opt-pasta-padrao").hidden = !outra;
  $("#opt-pasta-info").textContent = outra
    ? "📌 Pasta escolhida só para este download (a padrão continua a das Configurações)."
    : "Pasta padrão (Configurações). Mude aqui para salvar só este download em outro lugar.";
}

$("#opt-pasta").addEventListener("input", atualizarInfoPastaBaixar);
$("#opt-pasta-padrao").addEventListener("click", () => definirPastaBaixar(state.settings?.download_dir));
$("#opt-pasta-btn").addEventListener("click", async () => {
  const escolhida = await abrirSeletorPasta($("#opt-pasta").value.trim());
  if (escolhida) definirPastaBaixar(escolhida);
});

// ------------------------------------------------------------------ servidor desatualizado
/**
 * Confere se o servidor em execução é o mesmo código que está no disco. Se a Coxinha foi
 * atualizada mas uma instância antiga continua rodando, a página (HTML/JS novos) conversaria
 * com um servidor velho: painéis vazios, Dicionário vazio, botões sem efeito. Mostra um aviso
 * com o botão para reiniciar.
 */
async function verificarVersao() {
  let motivo = null;
  try {
    const resp = await fetch("/api/versao", { cache: "no-store" });
    if (resp.status === 404) motivo = "O servidor em execução é de uma versão antiga da Coxinha.";
    else if (resp.ok) {
      const v = await resp.json();
      const versaoPagina = document.querySelector('meta[name="coxinha-versao"]')?.content;
      if (v.desatualizado) motivo = "O código da Coxinha foi atualizado depois que o servidor iniciou.";
      else if (versaoPagina && versaoPagina !== v.versao) motivo = `A página é da versão ${versaoPagina}, mas o servidor é da ${v.versao}.`;
    }
  } catch { return; /* servidor fora do ar: o WebSocket já avisa */ }
  const alerta = $("#alerta-versao");
  alerta.hidden = !motivo;
  if (!motivo) { alerta.innerHTML = ""; return; }
  alerta.innerHTML = `<div class="alert warn">⚠️ ${esc(motivo)} Por isso partes da página (Home, Dicionário, botões de pasta, configurações novas) podem não funcionar.
    <button type="button" class="btn small primary" id="reiniciar-desatualizado">↻ Reiniciar a Coxinha agora</button></div>`;
  $("#reiniciar-desatualizado").addEventListener("click", restartApp);
}
setInterval(verificarVersao, 60000);
window.addEventListener("focus", verificarVersao);

// ------------------------------------------------------------------ seletor de pasta
const seletorPasta = { atual: "", resolver: null };

/** Abre o seletor de pasta e resolve com o caminho escolhido (ou null se cancelar). */
function abrirSeletorPasta(inicial) {
  return new Promise((resolve) => {
    seletorPasta.resolver = resolve;
    $("#fp-native").hidden = !!state.status?.docker;
    $("#folder-picker").showModal();
    carregarPastas(inicial || "");
  });
}

/** Carrega as subpastas de `caminho` (pela API do servidor) e desenha a lista. */
async function carregarPastas(caminho) {
  const lista = $("#fp-list");
  lista.innerHTML = `<div class="fp-empty">Carregando…</div>`;
  try {
    const d = await api(`/api/pastas?caminho=${encodeURIComponent(caminho)}`);
    seletorPasta.atual = d.caminho;
    $("#fp-path").value = d.caminho;
    $("#fp-up").disabled = !d.pai;
    $("#fp-up").dataset.caminho = d.pai || "";
    $("#fp-roots").innerHTML = d.raizes.map((r) =>
      `<button type="button" class="chip" data-caminho="${esc(r.caminho)}" title="${esc(r.caminho)}">${esc(r.nome)}</button>`).join("");
    lista.innerHTML = d.pastas.length
      ? d.pastas.map((p) => `<button type="button" class="fp-item" data-caminho="${esc(p.caminho)}">📁 ${esc(p.nome)}</button>`).join("")
      : `<div class="fp-empty">Nenhuma subpasta aqui.${d.gravavel ? "" : "<br>⚠️ Sem permissão de gravação nesta pasta."}</div>`;
  } catch (err) {
    lista.innerHTML = `<div class="fp-empty error">${esc(err.message)}</div>`;
  }
}

/** Fecha o seletor entregando `valor` a quem o abriu. */
function fecharSeletorPasta(valor) {
  const resolver = seletorPasta.resolver;
  seletorPasta.resolver = null;
  if ($("#folder-picker").open) $("#folder-picker").close();
  resolver?.(valor);
}

$("#fp-list").addEventListener("click", (e) => {
  const item = e.target.closest(".fp-item");
  if (item) carregarPastas(item.dataset.caminho);
});
$("#fp-roots").addEventListener("click", (e) => {
  const chip = e.target.closest("[data-caminho]");
  if (chip) carregarPastas(chip.dataset.caminho);
});
$("#fp-up").addEventListener("click", (e) => carregarPastas(e.currentTarget.dataset.caminho));
$("#fp-path-form").addEventListener("submit", (e) => { e.preventDefault(); carregarPastas($("#fp-path").value.trim()); });
$("#fp-ok").addEventListener("click", () => fecharSeletorPasta(seletorPasta.atual));
$("#fp-cancel").addEventListener("click", () => fecharSeletorPasta(null));
$("#fp-close").addEventListener("click", () => fecharSeletorPasta(null));
$("#folder-picker").addEventListener("cancel", () => fecharSeletorPasta(null));
$("#fp-new").addEventListener("click", async () => {
  const nome = prompt("Nome da nova pasta:");
  if (!nome) return;
  try {
    const r = await api("/api/pastas", { method: "POST", body: { pai: seletorPasta.atual, nome } });
    carregarPastas(r.caminho);
  } catch (err) { toast(err.message, "error"); }
});
$("#fp-native").addEventListener("click", async () => {
  const btn = $("#fp-native");
  btn.disabled = true;
  btn.textContent = "Aguardando a janela…";
  try {
    const r = await api(`/api/pastas/dialogo?inicial=${encodeURIComponent(seletorPasta.atual || "")}`, { method: "POST" });
    if (r.caminho) fecharSeletorPasta(r.caminho);
  } catch (err) { toast(err.message, "warning", 7000); }
  btn.disabled = false;
  btn.textContent = "📂 Janela do sistema";
});
$("#pick-folder").addEventListener("click", async () => {
  const input = $("#download-dir-input");
  const escolhida = await abrirSeletorPasta(input.value.trim());
  if (escolhida) {
    input.value = escolhida;
    toast("Pasta escolhida. Clique em “Salvar configurações” para aplicar.", "info", 6000);
  }
});

$("#use-cookies").addEventListener("change", async (e) => {
  try {
    const r = await api("/api/settings", { method: "PUT", body: { use_cookies: e.target.checked } });
    state.settings = r.settings;
    if (e.target.checked && !r.settings.cookies_present) toast("Ativado, mas ainda não há cookies.txt. Envie o arquivo.", "warning");
  } catch (err) { toast(err.message, "error"); }
});
$("#cookie-file").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const fd = new FormData();
  fd.append("file", file);
  try {
    await api("/api/cookies", { method: "POST", form: fd });
    toast("🍪 Cookies salvos e ativados.", "success");
    loadSettings();
  } catch (err) { toast(err.message, "error", 8000); }
  e.target.value = "";
});
$("#cookie-delete").addEventListener("click", async () => {
  if (!confirm("Apagar o cookies.txt salvo?")) return;
  await api("/api/cookies", { method: "DELETE" });
  toast("Cookies apagados.");
  loadSettings();
});

// ------------------------------------------------------------------ miniabas, ⚙ e 📖
/** Gerenciador central das miniabas desta página (ver miniabas.js). */
const gerenciadorMiniabas = new MiniabaManager($("#miniabas"));

/** Preenche o cartão "Miniabas e animações" com as opções e as preferências salvas. */
function preencherConfigMiniabas() {
  const listas = { animAbrir: ANIMACOES_ABRIR, animMinimizar: ANIMACOES_MINIMIZAR, animMaximizar: ANIMACOES_MAXIMIZAR, animFechar: ANIMACOES_FECHAR };
  for (const sel of $$("[data-mcfg]")) {
    const chave = sel.dataset.mcfg;
    if (listas[chave]) sel.innerHTML = Object.entries(listas[chave]).map(([v, a]) => `<option value="${v}">${esc(a.rotulo)}</option>`).join("");
    sel.value = String(gerenciadorMiniabas.config[chave]);
  }
}
$("#miniabas-config").addEventListener("change", (e) => {
  const sel = e.target.closest("[data-mcfg]");
  if (sel) gerenciadorMiniabas.definirConfig(sel.dataset.mcfg, sel.value);
});
$("#mcfg-testar").addEventListener("click", () => abrirDicionario({ tipo: "entrada", id: "DIC-CON-0001" }));
$("#btn-config").addEventListener("click", () => { showTab("config"); window.scrollTo({ top: 0, behavior: "smooth" }); });
$("#btn-dicionario").addEventListener("click", () => abrirDicionario(DIC_ROTA_INICIAL));

// ------------------------------------------------------------------ início
async function boot() {
  try {
    const auth = await api("/api/auth");
    if (auth.required && !auth.authenticated) { showLogin(); return; }
    verificarVersao();
    await loadSettings();
    applyDefaultsToForm();
    definirPastaBaixar(state.settings?.download_dir);
    preencherConfigMiniabas();
    connectWS();
    showTab(location.hash.slice(1) || "inicio");
  } catch (err) {
    toast(err.message, "error");
  }
}

iniciarDicionarioGlobal();
iniciarTrechosUI();
iniciarPainel();

// Permite abrir com ?url=... (ex.: favorito/atalho no celular)
const sharedUrl = new URLSearchParams(location.search).get("url");
if (sharedUrl) $("#url-input").value = sharedUrl;
boot();
