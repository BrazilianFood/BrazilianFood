/* Coxinha de Frango 🍗 — DICIONÁRIO (documentação interna exibida em miniabas)
 *
 * Marcação usada nos textos das entradas (app/dicionario/*.json):
 *   [[DIC-XXX-0000]] ou [[DIC-XXX-0000|texto]]  → hiperlink (abre miniaba de navegação, C.6)
 *   {{DIC-XXX-0000|texto}}                       → palavra-chave com marcador "i"
 *   `código` · **negrito** · linhas iniciadas por "- " viram lista · linha em branco = parágrafo
 */
"use strict";

/** Rota exibida quando o Dicionário é aberto pelo livrinho. */
const DIC_ROTA_INICIAL = Object.freeze({ tipo: "inicio" });
/** Espaçamento da grade dos fluxogramas (px por coluna/linha). */
const DIC_FLUXO_CELULA = Object.freeze({ largura: 200, altura: 96 });
/** Tamanho dos nós retangulares dos fluxogramas (px). */
const DIC_NO_TAMANHO = Object.freeze({ largura: 170, altura: 52 });

/** Dados carregados de /api/dicionario (uma única vez por página). */
const DadosDicionario = { promessa: null, entradas: [], porId: new Map(), categorias: [], problemas: [], versao: "" };

/** Carrega o Dicionário do servidor (cacheado; `forcar` recarrega). */
function carregarDicionario(forcar = false) {
  if (!DadosDicionario.promessa || forcar) {
    DadosDicionario.promessa = fetch("/api/dicionario").then((r) => {
      if (!r.ok) throw new Error(`Não foi possível carregar o Dicionário (erro ${r.status}).`);
      return r.json();
    }).then((d) => {
      DadosDicionario.entradas = d.entradas;
      DadosDicionario.porId = new Map(d.entradas.map((e) => [e.id, e]));
      DadosDicionario.categorias = d.categorias;
      DadosDicionario.problemas = d.problemas;
      DadosDicionario.versao = d.versao_app;
      return DadosDicionario;
    }).catch((err) => { DadosDicionario.promessa = null; throw err; });
  }
  return DadosDicionario.promessa;
}

/** Entrada pelo ID (ou undefined). */
function entradaDic(id) {
  return DadosDicionario.porId.get(id);
}

/** Escapa texto para HTML. */
function escDic(v) {
  return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/** Converte a marcação das entradas em HTML seguro (escapa tudo antes de aplicar a marcação). */
function textoParaHtml(texto) {
  if (!texto) return "";
  const inline = (s) => escDic(s)
    .replace(/\[\[(DIC-[A-Z]{3}-\d{4})(?:\|([^\]]*))?\]\]/g, (_, id, t) =>
      `<a href="#" class="dic-link" data-dic="${id}">${t || escDic(entradaDic(id)?.nome || id)}</a>`)
    .replace(/\{\{(DIC-[A-Z]{3}-\d{4})\|([^}]*)\}\}/g, (_, id, t) => `<span class="kw" data-dic="${id}">${t}</span>`)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  return String(texto).split(/\n{2,}/).map((bloco) => {
    const linhas = bloco.split("\n");
    if (linhas.every((l) => /^\s*- /.test(l))) return `<ul>${linhas.map((l) => `<li>${inline(l.replace(/^\s*- /, ""))}</li>`).join("")}</ul>`;
    return `<p>${linhas.map(inline).join("<br>")}</p>`;
  }).join("");
}

/** Remove a marcação ([[…]], {{…}}, crases, negrito) e devolve texto puro (listas, balões). */
function textoSimples(texto) {
  return String(texto || "")
    .replace(/\[\[(DIC-[A-Z]{3}-\d{4})(?:\|([^\]]*))?\]\]/g, (_, id, t) => t || entradaDic(id)?.nome || id)
    .replace(/\{\{DIC-[A-Z]{3}-\d{4}\|([^}]*)\}\}/g, "$1")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1");
}

/** Busca por nome, ID, resumo, símbolo e texto; devolve entradas ordenadas por relevância. */
function buscarEntradas(consulta) {
  const termos = consulta.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").split(/\s+/).filter(Boolean);
  if (!termos.length) return [];
  const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  const pontuadas = [];
  for (const e of DadosDicionario.entradas) {
    const nome = norm(e.nome), id = norm(e.id), resumo = norm(e.resumo);
    const simbolo = norm(e.localizacao?.simbolo), resto = norm(`${e.descricao} ${e.detalhes || ""} ${e.categoria}`);
    let pontos = 0;
    for (const t of termos) {
      if (nome === t || id === t || simbolo === t) pontos += 50;
      else if (nome.startsWith(t)) pontos += 20;
      else if (nome.includes(t) || simbolo.includes(t)) pontos += 12;
      else if (resumo.includes(t)) pontos += 6;
      else if (resto.includes(t)) pontos += 2;
      else { pontos = 0; break; }
    }
    if (pontos) pontuadas.push([pontos, e]);
  }
  return pontuadas.sort((a, b) => b[0] - a[0] || a[1].nome.localeCompare(b[1].nome)).map((p) => p[1]);
}

// ------------------------------------------------------------------ fluxogramas

/** Quebra um rótulo em linhas de até `max` caracteres. */
function quebrarRotulo(texto, max = 22) {
  const linhas = [];
  let atual = "";
  for (const palavra of String(texto).split(" ")) {
    if ((atual + " " + palavra).trim().length > max && atual) { linhas.push(atual); atual = palavra; }
    else atual = (atual + " " + palavra).trim();
  }
  if (atual) linhas.push(atual);
  return linhas;
}

/** Ponto onde o segmento centro→alvo cruza a borda do nó (para a seta não entrar na caixa). */
function bordaDoNo(no, alvo) {
  const dx = alvo.x - no.cx, dy = alvo.y - no.cy;
  if (!dx && !dy) return { x: no.cx, y: no.cy };
  const hw = no.w / 2 + 3, hh = no.h / 2 + 3;
  const escala = no.forma === "decisao"
    ? 1 / (Math.abs(dx) / hw + Math.abs(dy) / hh)
    : Math.min(Math.abs(dx) ? hw / Math.abs(dx) : Infinity, Math.abs(dy) ? hh / Math.abs(dy) : Infinity);
  return { x: no.cx + dx * escala, y: no.cy + dy * escala };
}

/** Desenha um fluxograma (nós em grade + setas) como SVG; nós com `dic` são clicáveis. */
function desenharFluxograma(f) {
  const C = DIC_FLUXO_CELULA, N = DIC_NO_TAMANHO, P = 20;
  desenharFluxograma.contador = (desenharFluxograma.contador || 0) + 1;
  const seta = `fx-seta-${desenharFluxograma.contador}`; // id único: nada de DOM compartilhado entre miniabas
  const nos = new Map();
  let maxX = 0, maxY = 0;
  for (const n of f.nos) {
    const forma = n.forma || "processo";
    const w = forma === "decisao" ? N.largura + 10 : N.largura, h = forma === "decisao" ? N.altura + 18 : N.altura;
    const cx = P + n.x * C.largura + N.largura / 2, cy = P + n.y * C.altura + N.altura / 2;
    nos.set(n.id, { ...n, forma, w, h, cx, cy });
    maxX = Math.max(maxX, cx + w / 2);
    maxY = Math.max(maxY, cy + h / 2);
  }
  const L = maxX + P, A = maxY + P;
  const arestas = f.arestas.map((a) => {
    const de = nos.get(a.de), para = nos.get(a.para);
    if (!de || !para) return "";
    const via = (a.via || []).map(([x, y]) => ({ x: P + x * C.largura + N.largura / 2, y: P + y * C.altura + N.altura / 2 }));
    const pontos = [{ x: de.cx, y: de.cy }, ...via, { x: para.cx, y: para.cy }];
    pontos[0] = bordaDoNo(de, pontos[1]);
    pontos[pontos.length - 1] = bordaDoNo(para, pontos[pontos.length - 2]);
    const d = pontos.map((p, i) => `${i ? "L" : "M"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    let rotulo = "";
    if (a.rotulo) {
      const meio = Math.floor((pontos.length - 1) / 2);
      const mx = (pontos[meio].x + pontos[meio + 1].x) / 2, my = (pontos[meio].y + pontos[meio + 1].y) / 2;
      const w = a.rotulo.length * 6.4 + 10;
      rotulo = `<rect class="fx-rotulo-fundo" x="${mx - w / 2}" y="${my - 9}" width="${w}" height="18" rx="4"/>
        <text class="fx-rotulo" x="${mx}" y="${my + 4}">${escDic(a.rotulo)}</text>`;
    }
    return `<g class="fx-aresta${a.tracejada ? " tracejada" : ""}"><path d="${d}" marker-end="url(#${seta})"/>${rotulo}</g>`;
  }).join("");
  const formas = [...nos.values()].map((n) => {
    const x = n.cx - n.w / 2, y = n.cy - n.h / 2;
    let corpo;
    if (n.forma === "decisao") corpo = `<polygon points="${n.cx},${y} ${x + n.w},${n.cy} ${n.cx},${y + n.h} ${x},${n.cy}"/>`;
    else if (n.forma === "dados") corpo = `<polygon points="${x + 12},${y} ${x + n.w},${y} ${x + n.w - 12},${y + n.h} ${x},${y + n.h}"/>`;
    else corpo = `<rect x="${x}" y="${y}" width="${n.w}" height="${n.h}" rx="${{ inicio: 26, fim: 26, estado: 14 }[n.forma] ?? 6}"/>`;
    const linhas = quebrarRotulo(n.rotulo, n.forma === "decisao" ? 18 : 23);
    const texto = linhas.map((l, i) => `<tspan x="${n.cx}" dy="${i ? 14 : -(linhas.length - 1) * 7 + 4}">${escDic(l)}</tspan>`).join("");
    const link = n.dic ? ` data-dic="${n.dic}" tabindex="0" role="link" aria-label="${escDic(n.rotulo)}: abrir no Dicionário"` : "";
    return `<g class="fx-no fx-${n.forma}${n.dic ? " fx-link" : ""}"${link}>${corpo}<text x="${n.cx}" y="${n.cy}">${texto}</text></g>`;
  }).join("");
  return `<div class="fx-moldura"><svg class="fluxograma" viewBox="0 0 ${L} ${A}" width="${L}" height="${A}" role="img" aria-label="${escDic(f.titulo || "Fluxograma")}">
    <defs><marker id="${seta}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" class="fx-seta"/></marker></defs>${arestas}${formas}</svg></div>`;
}

// ------------------------------------------------------------------ a "aplicação" Dicionário

/** Uma instância do Dicionário dentro de uma miniaba (menu, busca, histórico próprios). */
class DicionarioApp {
  constructor(miniaba, rota) {
    this.miniaba = miniaba;
    this.raiz = miniaba.conteudo;
    this.historico = [];
    this.posicao = -1;
    this.raiz.innerHTML = `
      <div class="dic">
        <nav class="dic-menu" aria-label="Menu do Dicionário">
          <button type="button" class="dic-nav" data-nav="voltar" title="Voltar" aria-label="Voltar">←</button>
          <button type="button" class="dic-nav" data-nav="avancar" title="Avançar" aria-label="Avançar">→</button>
          <button type="button" class="dic-ir" data-rota='{"tipo":"inicio"}'>🏠 Início</button>
          <button type="button" class="dic-ir" data-rota='{"tipo":"indice"}'>🔤 Índice</button>
          <button type="button" class="dic-ir" data-rota='{"tipo":"categorias"}'>🗂 Categorias</button>
          <button type="button" class="dic-ir" data-rota='{"tipo":"fluxogramas"}'>🔀 Fluxogramas</button>
          <input type="search" class="dic-busca" placeholder="Buscar no Dicionário…" aria-label="Buscar no Dicionário">
        </nav>
        <div class="dic-migalhas" aria-label="Você está em"></div>
        <article class="dic-corpo"><div class="loading">Carregando o Dicionário…</div></article>
      </div>`;
    this.corpo = this.raiz.querySelector(".dic-corpo");
    this.migalhasEl = this.raiz.querySelector(".dic-migalhas");
    this.buscaEl = this.raiz.querySelector(".dic-busca");
    this.raiz.addEventListener("click", (e) => this.tratarClique(e));
    this.raiz.addEventListener("keydown", (e) => {
      if ((e.key === "Enter" || e.key === " ") && e.target.matches(".fx-link")) { e.preventDefault(); this.tratarClique(e); }
    });
    let espera = null;
    this.buscaEl.addEventListener("input", () => {
      clearTimeout(espera);
      espera = setTimeout(() => {
        const q = this.buscaEl.value.trim();
        if (q) this.ir({ tipo: "busca", q }, { substituir: this.rotaAtual()?.tipo === "busca" });
      }, 200);
    });
    carregarDicionario().then(() => this.ir(rota || DIC_ROTA_INICIAL))
      .catch((err) => { this.corpo.innerHTML = `<div class="alert err">${escDic(err.message)}</div>`; });
  }

  /** Rota exibida agora. */
  rotaAtual() {
    return this.historico[this.posicao];
  }

  /** Navega dentro desta miniaba (registra no histórico voltar/avançar). */
  ir(rota, { substituir = false, registrar = true } = {}) {
    if (registrar) {
      if (substituir && this.posicao >= 0) this.historico[this.posicao] = rota;
      else { this.historico = this.historico.slice(0, this.posicao + 1); this.historico.push(rota); this.posicao += 1; }
    }
    this.renderizar();
  }

  /** Volta uma página no histórico desta miniaba. */
  voltar() {
    if (this.posicao > 0) { this.posicao -= 1; this.renderizar(); }
  }

  /** Avança uma página no histórico desta miniaba. */
  avancar() {
    if (this.posicao < this.historico.length - 1) { this.posicao += 1; this.renderizar(); }
  }

  /** Desenha a página da rota atual, as migalhas e o título da miniaba. */
  renderizar() {
    const r = this.rotaAtual();
    const paginas = {
      inicio: () => this.paginaInicio(),
      indice: () => this.paginaIndice(),
      categorias: () => this.paginaCategorias(),
      categoria: () => this.paginaCategoria(r.prefixo),
      fluxogramas: () => this.paginaFluxogramas(),
      entrada: () => this.paginaEntrada(r.id),
      busca: () => this.paginaBusca(r.q),
    };
    const { titulo, html } = (paginas[r.tipo] || paginas.inicio)();
    this.corpo.innerHTML = html;
    this.corpo.scrollTop = 0;
    this.raiz.closest(".miniaba-conteudo")?.scrollTo?.(0, 0);
    this.migalhasEl.innerHTML = this.migalhas(r).map((m, i, todas) => (i === todas.length - 1
      ? `<span>${escDic(m.texto)}</span>`
      : `<button type="button" class="dic-ir" data-rota='${escDic(JSON.stringify(m.rota))}'>${escDic(m.texto)}</button>`)).join(" › ");
    this.raiz.querySelector('[data-nav="voltar"]').disabled = this.posicao <= 0;
    this.raiz.querySelector('[data-nav="avancar"]').disabled = this.posicao >= this.historico.length - 1;
    if (r.tipo !== "busca") this.buscaEl.value = "";
    this.miniaba.definirTitulo(`📖 ${titulo}`);
  }

  /** Trilha de localização (breadcrumb) da rota. */
  migalhas(r) {
    const trilha = [{ texto: "Dicionário", rota: { tipo: "inicio" } }];
    if (r.tipo === "indice") trilha.push({ texto: "Índice A–Z" });
    if (r.tipo === "categorias") trilha.push({ texto: "Categorias" });
    if (r.tipo === "fluxogramas") trilha.push({ texto: "Fluxogramas" });
    if (r.tipo === "busca") trilha.push({ texto: `Busca: “${r.q}”` });
    if (r.tipo === "categoria") trilha.push({ texto: "Categorias", rota: { tipo: "categorias" } }, { texto: this.nomeCategoria(r.prefixo) });
    if (r.tipo === "entrada") {
      const e = entradaDic(r.id);
      const prefixo = r.id.split("-")[1];
      trilha.push({ texto: "Categorias", rota: { tipo: "categorias" } },
        { texto: this.nomeCategoria(prefixo), rota: { tipo: "categoria", prefixo } }, { texto: e?.nome || r.id });
    }
    return trilha;
  }

  /** Nome da categoria a partir do prefixo do ID (ex.: FUN → Função). */
  nomeCategoria(prefixo) {
    return DadosDicionario.categorias.find((c) => c.prefixo === prefixo)?.nome || prefixo;
  }

  /** Cliques: menu/índice navegam aqui; hiperlinks [[...]] e nós de fluxograma abrem navegação (C.6). */
  tratarClique(e) {
    const nav = e.target.closest("[data-nav]");
    if (nav) { this[nav.dataset.nav](); return; }
    const letra = e.target.closest(".dic-letra");
    if (letra) {
      e.preventDefault();
      this.corpo.querySelector(`[data-letra-ancora="${letra.dataset.letra}"]`)?.scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    const ir = e.target.closest(".dic-ir");
    if (ir) {
      e.preventDefault();
      const rota = JSON.parse(ir.dataset.rota);
      // Preferência “abrir tudo numa miniaba própria” (Configurações › Miniabas e animações)
      if (gerenciadorMiniabas.config.navegacaoDicionario === "nova") abrirRotaPorNavegacao(this.miniaba, rota);
      else this.ir(rota);
      return;
    }
    const link = e.target.closest(".dic-link, .fx-link");
    if (link) { e.preventDefault(); abrirEntradaPorNavegacao(this.miniaba, link.dataset.dic); }
  }

  /** Item de lista que navega internamente até uma entrada. */
  itemLista(e) {
    return `<li><button type="button" class="dic-ir dic-item" data-rota='${escDic(JSON.stringify({ tipo: "entrada", id: e.id }))}'>
      <span class="dic-item-nome">${escDic(e.nome)}</span><span class="dic-id">${e.id}</span>
      <span class="dic-item-resumo">${escDic(textoSimples(e.resumo))}</span></button></li>`;
  }

  paginaInicio() {
    const total = DadosDicionario.entradas.length;
    const porCat = (p) => DadosDicionario.entradas.filter((e) => e.id.startsWith(`DIC-${p}-`)).length;
    const problemas = DadosDicionario.problemas;
    const destaques = ["DIC-CON-0001", "DIC-CON-0020", "DIC-CON-0002", "DIC-FLX-0001", "DIC-FLX-0004", "DIC-CON-0010"]
      .map(entradaDic).filter(Boolean);
    return {
      titulo: "Dicionário",
      html: `
        <h1 class="dic-titulo">📖 Dicionário da Coxinha de Frango</h1>
        <p class="dic-resumo">Referência completa da aplicação, no estilo das documentações de referência: cada item tem uma
          <a href="#" class="dic-link" data-dic="DIC-CON-0016">Página Padrão</a> com sintaxe, descrição, parâmetros,
          exemplos, localização no código e itens relacionados.</p>
        <div class="dic-stats">
          <div><b>${total}</b><span>entradas</span></div>
          <div><b>${DadosDicionario.categorias.filter((c) => porCat(c.prefixo)).length}</b><span>categorias</span></div>
          <div><b>${porCat("FLX")}</b><span>fluxogramas</span></div>
          <div class="${problemas.length ? "ruim" : "bom"}"><b>${problemas.length ? problemas.length : "✔"}</b>
            <span>${problemas.length ? "pendências de completude" : "tudo documentado"}</span></div>
        </div>
        <h2>Comece por aqui</h2><ul class="dic-lista">${destaques.map((e) => this.itemLista(e)).join("")}</ul>
        <h2>Categorias</h2>
        <div class="dic-cats">${DadosDicionario.categorias.filter((c) => porCat(c.prefixo)).map((c) =>
          `<button type="button" class="dic-ir dic-cat" data-rota='${escDic(JSON.stringify({ tipo: "categoria", prefixo: c.prefixo }))}'>
            ${escDic(c.nome)}<span>${porCat(c.prefixo)}</span></button>`).join("")}</div>
        ${problemas.length ? `<details class="dic-problemas"><summary>⚠️ ${problemas.length} pendência(s) encontradas pela verificação automática</summary>
          <ul>${problemas.slice(0, 300).map((p) => `<li>${escDic(p)}</li>`).join("")}</ul></details>` : ""}
        <p class="muted dic-rodape">Versão da aplicação ${escDic(DadosDicionario.versao)} · Dica: palavras com o marcador
          <span class="kw" data-dic="DIC-CON-0017">“i”</span> mostram uma explicação rápida ao passar o mouse.</p>`,
    };
  }

  paginaIndice() {
    const grupos = new Map();
    for (const e of [...DadosDicionario.entradas].sort((a, b) => a.nome.localeCompare(b.nome, "pt"))) {
      const letra = e.nome.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/^[^A-Za-z0-9]+/, "").charAt(0).toUpperCase() || "#";
      const chave = /[A-Z]/.test(letra) ? letra : "#";
      if (!grupos.has(chave)) grupos.set(chave, []);
      grupos.get(chave).push(e);
    }
    const letras = [...grupos.keys()].sort();
    return {
      titulo: "Índice A–Z",
      html: `<h1 class="dic-titulo">🔤 Índice alfabético</h1>
        <div class="dic-letras">${letras.map((l) => `<a href="#" class="dic-letra" data-letra="${l}">${l}</a>`).join("")}</div>
        ${letras.map((l) => `<h2 class="dic-letra-titulo" data-letra-ancora="${l}">${l}</h2>
          <ul class="dic-lista">${grupos.get(l).map((e) => this.itemLista(e)).join("")}</ul>`).join("")}`,
    };
  }

  paginaCategorias() {
    return {
      titulo: "Categorias",
      html: `<h1 class="dic-titulo">🗂 Índice por categoria</h1>
        ${DadosDicionario.categorias.map((c) => {
          const itens = DadosDicionario.entradas.filter((e) => e.id.startsWith(`DIC-${c.prefixo}-`));
          return itens.length ? `<details class="dic-grupo"><summary>${escDic(c.nome)} <span class="dic-id">${itens.length}</span></summary>
            <ul class="dic-lista">${itens.map((e) => this.itemLista(e)).join("")}</ul></details>` : "";
        }).join("")}`,
    };
  }

  paginaCategoria(prefixo) {
    const itens = DadosDicionario.entradas.filter((e) => e.id.startsWith(`DIC-${prefixo}-`));
    return {
      titulo: this.nomeCategoria(prefixo),
      html: `<h1 class="dic-titulo">${escDic(this.nomeCategoria(prefixo))}</h1>
        <p class="muted">${itens.length} entrada(s).</p><ul class="dic-lista">${itens.map((e) => this.itemLista(e)).join("")}</ul>`,
    };
  }

  paginaFluxogramas() {
    const itens = DadosDicionario.entradas.filter((e) => e.fluxograma).sort((a, b) => (a.ordem || 0) - (b.ordem || 0));
    return {
      titulo: "Fluxogramas",
      html: `<h1 class="dic-titulo">🔀 Fluxogramas</h1>
        <p class="dic-resumo">Do geral ao detalhado: comece pela visão do usuário e desça até a execução técnica.
          Os blocos dos fluxogramas são clicáveis e abrem a entrada correspondente.</p>
        <ul class="dic-lista">${itens.map((e) => this.itemLista(e)).join("")}</ul>`,
    };
  }

  paginaBusca(q) {
    const achados = buscarEntradas(q);
    return {
      titulo: `Busca: ${q}`,
      html: `<h1 class="dic-titulo">🔎 “${escDic(q)}”</h1><p class="muted">${achados.length} resultado(s).</p>
        <ul class="dic-lista">${achados.slice(0, 200).map((e) => this.itemLista(e)).join("")}</ul>`,
    };
  }

  /** Comentário de documentação e código-fonte reais do símbolo (lidos do código pelo servidor). */
  blocoCodigo(e) {
    if (!e.codigo && !e.doc_codigo) return "";
    const loc = e.localizacao || {};
    const linhas = (e.codigo || "").split("\n").length;
    const faixa = loc.linha ? `linhas ${loc.linha}–${loc.linha_fim || loc.linha}` : "";
    return `${e.doc_codigo ? `<h3>Documentação no código</h3><pre class="dic-codigo dic-doc">${escDic(e.doc_codigo)}</pre>` : ""}
      ${e.codigo ? `<details class="dic-fonte"${linhas <= 25 ? " open" : ""}><summary>Código-fonte <span class="muted">(${faixa}, ${linhas} linha(s))</span></summary>
        <pre class="dic-codigo">${escDic(e.codigo)}</pre></details>` : ""}`;
  }

  /** Página Padrão de uma entrada (mesmo modelo para todas). */
  paginaEntrada(id) {
    const e = entradaDic(id);
    if (!e) return { titulo: id, html: `<div class="alert err">Entrada ${escDic(id)} não encontrada.</div>` };
    const secao = (titulo, conteudo) => (conteudo ? `<section class="dic-secao"><h2>${titulo}</h2>${conteudo}</section>` : "");
    const params = e.parametros?.length ? `<table class="dic-tabela"><thead><tr><th>Nome</th><th>Descrição</th></tr></thead><tbody>
      ${e.parametros.map((p) => `<tr><td><code>${escDic(p.nome)}</code></td><td>${textoParaHtml(p.descricao)}</td></tr>`).join("")}</tbody></table>` : "";
    const retorno = e.retorno ? `<h3>Retorno</h3>${textoParaHtml(e.retorno)}` : "";
    const exemplos = (e.exemplos || []).map((x) => (typeof x === "string"
      ? `<pre class="dic-codigo">${escDic(x)}</pre>`
      : `<h3>${escDic(x.titulo || "")}</h3>${x.texto ? textoParaHtml(x.texto) : ""}${x.codigo ? `<pre class="dic-codigo">${escDic(x.codigo)}</pre>` : ""}`)).join("");
    const loc = e.localizacao || {};
    const local = [
      loc.arquivo ? `<div>📄 <code>${escDic(loc.arquivo)}${loc.linha ? `:${loc.linha}` : ""}</code></div>` : "",
      loc.simbolo ? `<div>🔣 <code>${escDic(loc.simbolo)}</code>${e._tipo_codigo ? ` <span class="muted">(${escDic(e._tipo_codigo)})</span>` : ""}</div>` : "",
      e.rotas?.length ? `<div>🌐 ${e.rotas.map((r) => `<code>${escDic(r)}</code>`).join(" ")}</div>` : "",
      e.elementos?.length ? `<div>🧩 ${e.elementos.map((r) => `<code>${escDic(r)}</code>`).join(" ")}</div>` : "",
      e.evento ? `<div>📡 evento <code>${escDic(e.evento)}</code></div>` : "",
    ].join("");
    const ver = (e.ver || []).map(entradaDic).filter(Boolean);
    return {
      titulo: e.nome,
      html: `
        <header class="dic-cab">
          <h1 class="dic-titulo">${escDic(e.nome)}${e.removida ? ' <span class="pill err">removida</span>' : ""}</h1>
          <div class="dic-meta"><span class="dic-id">${e.id}</span><span class="pill">${escDic(e.categoria)}</span></div>
        </header>
        <p class="dic-resumo">${textoParaHtml(e.resumo).replace(/^<p>|<\/p>$/g, "")}</p>
        ${secao("Sintaxe", e.sintaxe ? `<pre class="dic-codigo">${escDic(e.sintaxe)}</pre>` : "")}
        ${secao("Descrição", textoParaHtml(e.descricao))}
        ${e.fluxograma ? secao("Diagrama", desenharFluxograma({ ...e.fluxograma, titulo: e.nome })) : ""}
        ${secao("Argumentos e retorno", params + retorno)}
        ${secao("Estados, eventos e comportamentos", textoParaHtml(e.estados))}
        ${secao("Exemplos", exemplos)}
        ${secao("Detalhes e observações", textoParaHtml(e.detalhes))}
        ${secao("Localização no código", local + this.blocoCodigo(e))}
        ${e.usado_por?.length ? secao("Usado por (chamadas no código)", `<ul class="dic-ver">${e.usado_por.map(entradaDic).filter(Boolean)
          .map((v) => `<li><a href="#" class="dic-link" data-dic="${v.id}">${escDic(v.nome)}</a> <span class="muted">— ${escDic(textoSimples(v.resumo))}</span></li>`).join("")}</ul>`) : ""}
        ${secao("Ver também", ver.length ? `<ul class="dic-ver">${ver.map((v) => `<li><a href="#" class="dic-link" data-dic="${v.id}">${escDic(v.nome)}</a> <span class="muted">— ${escDic(textoSimples(v.resumo))}</span></li>`).join("")}</ul>` : "")}
        ${secao("Histórico de versões", `<table class="dic-tabela"><thead><tr><th>Versão</th><th>Data</th><th>Alteração</th></tr></thead><tbody>
          ${(e.historico || []).map((h) => `<tr><td>${escDic(h.versao)}</td><td>${escDic(h.data)}</td><td>${escDic(h.nota)}</td></tr>`).join("")}</tbody></table>`)}`,
    };
  }
}

// ------------------------------------------------------------------ abrir o Dicionário em miniabas

/** Abre o Dicionário numa nova miniaba (pelo livrinho ou pelo "i" da janela principal). */
function abrirDicionario(rota = DIC_ROTA_INICIAL, { chave = null } = {}) {
  return gerenciadorMiniabas.abrir({
    titulo: "📖 Dicionário",
    chave,
    renderizar: (_conteudo, miniaba) => { miniaba.app = new DicionarioApp(miniaba, rota); },
  });
}

/** Abre a entrada `id` por navegação a partir de `origem` (a atual vira lombada — C.6/D.7). */
function abrirEntradaPorNavegacao(origem, id) {
  return abrirRotaPorNavegacao(origem, { tipo: "entrada", id });
}

/** Abre qualquer página do Dicionário (índice, categoria, entrada…) numa nova miniaba de navegação. */
function abrirRotaPorNavegacao(origem, rota) {
  const titulo = rota.tipo === "entrada" ? (entradaDic(rota.id)?.nome || rota.id) : "Dicionário";
  return gerenciadorMiniabas.navegar(origem, {
    titulo: `📖 ${titulo}`,
    renderizar: (_conteudo, miniaba) => { miniaba.app = new DicionarioApp(miniaba, rota); },
  });
}

// ------------------------------------------------------------------ palavras-chave com "i"

/** Acrescenta o balão "i" às palavras-chave `.kw[data-dic]` ainda não decoradas dentro de `raiz`. */
function decorarPalavrasChave(raiz = document) {
  const alvos = raiz.matches?.(".kw[data-dic]") ? [raiz] : [];
  alvos.push(...(raiz.querySelectorAll?.(".kw[data-dic]") || []));
  for (const kw of alvos) {
    if (kw.dataset.decorada) continue;
    kw.dataset.decorada = "1";
    const i = document.createElement("button");
    i.type = "button";
    i.className = "kw-i";
    i.dataset.dic = kw.dataset.dic;
    i.textContent = "i";
    i.setAttribute("aria-label", `O que é “${kw.textContent.trim()}”? Abrir no Dicionário`);
    kw.append(i);
  }
}

/** Mostra o balão suspenso com a explicação breve da entrada `id` junto ao elemento `alvo`. */
async function mostrarBalao(alvo, id) {
  let balao = document.querySelector(".balao");
  if (!balao) { balao = document.createElement("div"); balao.className = "balao"; balao.setAttribute("role", "tooltip"); document.body.append(balao); }
  balao.innerHTML = "Carregando…";
  posicionarBalao(balao, alvo);
  try { await carregarDicionario(); } catch { balao.textContent = "Dicionário indisponível."; return; }
  if (!alvo.matches(":hover, :focus")) { balao.remove(); return; }
  const e = entradaDic(id);
  balao.innerHTML = e ? `<b>${escDic(e.nome)}</b>${escDic(textoSimples(e.dica || e.resumo))}<small>Clique no “i” para a explicação completa.</small>`
    : `Entrada ${escDic(id)} não encontrada.`;
  posicionarBalao(balao, alvo);
}

/** Posiciona o balão acima (ou abaixo) do alvo, sem sair da tela. */
function posicionarBalao(balao, alvo) {
  const r = alvo.getBoundingClientRect();
  const largura = Math.min(320, window.innerWidth - 16);
  balao.style.maxWidth = `${largura}px`;
  const b = balao.getBoundingClientRect();
  const x = Math.min(Math.max(8, r.left + r.width / 2 - b.width / 2), window.innerWidth - b.width - 8);
  const y = r.top - b.height - 8 > 8 ? r.top - b.height - 8 : r.bottom + 8;
  balao.style.left = `${x}px`;
  balao.style.top = `${y}px`;
}

/** Remove o balão suspenso. */
function esconderBalao() {
  document.querySelector(".balao")?.remove();
}

/** Liga os comportamentos globais: balões, cliques no "i", livrinho e decoração automática. */
function iniciarDicionarioGlobal() {
  decorarPalavrasChave(document);
  new MutationObserver((mudancas) => {
    for (const m of mudancas) for (const no of m.addedNodes) if (no.nodeType === 1) decorarPalavrasChave(no);
  }).observe(document.body, { childList: true, subtree: true });
  document.addEventListener("pointerover", (e) => { const i = e.target.closest?.(".kw-i"); if (i) mostrarBalao(i, i.dataset.dic); });
  document.addEventListener("pointerout", (e) => { if (e.target.closest?.(".kw-i")) esconderBalao(); });
  document.addEventListener("focusin", (e) => { if (e.target.matches?.(".kw-i")) mostrarBalao(e.target, e.target.dataset.dic); });
  document.addEventListener("focusout", (e) => { if (e.target.matches?.(".kw-i")) esconderBalao(); });
  document.addEventListener("click", (e) => {
    const i = e.target.closest(".kw-i");
    if (!i) return;
    e.preventDefault();
    e.stopPropagation();
    esconderBalao();
    const origem = [...gerenciadorMiniabas.miniabas.values()].find((m) => m.el.contains(i));
    if (origem) abrirEntradaPorNavegacao(origem, i.dataset.dic);
    else abrirDicionario({ tipo: "entrada", id: i.dataset.dic });
  }, true);
}
