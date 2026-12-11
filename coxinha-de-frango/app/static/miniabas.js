/* Coxinha de Frango 🍗 — sistema de MINIABAS (painéis laterais)
 *
 * Termos (ver Dicionário › Conceitos): Janela principal, Miniaba, Abinha, Lombada,
 * Barra superior da miniaba, Pilha de abinhas.
 *
 * Estados de uma miniaba: 0 Fechada · 1 Aberta · 2 Minimizada (abinha ou lombada) · 3 Maximizada.
 * Tipos do conjunto: 0, 1, 2.1, 2.2, 3, 4, 5, 6, 7.1, 7.2 — calculados por MiniabaManager.calcularTipo().
 */
"use strict";

/** Preferências padrão (persistidas em localStorage na chave MINIABA_CONFIG_CHAVE). */
const MINIABA_CONFIG_PADRAO = Object.freeze({
  animAbrir: "persiana",
  animMinimizar: "reverso",
  animMaximizar: "persiana",
  animFechar: "subir",
  ladoAbinhasMax: "direita",
  outrasAoMaximizar: "manter",
  posicaoNovaAbinha: "topo",
  limiteManual: 0,
  navegacaoDicionario: "mesma",
});
const MINIABA_CONFIG_CHAVE = "coxinha-miniabas";
/** Largura mínima de uma miniaba no desktop (px). */
const MINIABA_LARGURA_MIN = 340;
/** Largura máxima da aplicação central (deve bater com `main { max-width }` em styles.css). */
const MINIABA_APP_LARGURA = 1100;
/** Abaixo desta largura de janela a miniaba ocupa a tela inteira (celular). */
const MINIABA_LARGURA_CELULAR = 700;
/** Quanto cada lombada mais antiga aparece atrás da mais recente (px). */
const LOMBADA_DESLOCAMENTO = 14;
/** Arquitetura pronta para "empurrar para cima fecha" (versão futura): desligado. */
const MINIABA_FECHAR_EMPURRANDO = false;
/** Distância (px) de arrasto para cima que fecharia a miniaba quando o recurso for ligado. */
const MINIABA_DISTANCIA_EMPURRAR = 140;

/** Animações de abertura. `quadros` vão do estado inicial (escondida) ao final (visível). */
const ANIMACOES_ABRIR = {
  persiana: { rotulo: "Persiana (padrão)", duracao: 340, curva: "cubic-bezier(0.22, 0.8, 0.24, 1)",
    quadros: [{ clipPath: "inset(0 0 0 100%)" }, { clipPath: "inset(0 0 0 0%)" }] },
  deslizar: { rotulo: "Deslizar", duracao: 320, curva: "cubic-bezier(0.2, 0.8, 0.2, 1)",
    quadros: [{ transform: "translateX(100%)" }, { transform: "translateX(0)" }] },
  fade: { rotulo: "Esmaecer (fade)", duracao: 260, curva: "cubic-bezier(0, 0, 0.58, 1)",
    quadros: [{ opacity: 0 }, { opacity: 1 }] },
  escala: { rotulo: "Escala", duracao: 280, curva: "cubic-bezier(0.2, 0.8, 0.2, 1)",
    quadros: [{ opacity: 0, transform: "scale(0.92)" }, { opacity: 1, transform: "scale(1)" }] },
  mola: { rotulo: "Mola suave", duracao: 520, curva: "cubic-bezier(0.34, 1.36, 0.64, 1)",
    quadros: [{ transform: "translateX(100%)" }, { transform: "translateX(0)" }] },
};

/** Animações de minimizar (`reverso` = abertura escolhida tocada de trás para frente). */
const ANIMACOES_MINIMIZAR = {
  reverso: { rotulo: "Reverso exato da abertura (padrão)" },
  deslizar: { rotulo: "Deslizar para a direita", duracao: 300, curva: "cubic-bezier(0.4, 0, 0.9, 0.4)",
    quadros: [{ transform: "translateX(0)" }, { transform: "translateX(100%)" }] },
  fade: { rotulo: "Esmaecer (fade)", duracao: 220, curva: "cubic-bezier(0.42, 0, 1, 1)",
    quadros: [{ opacity: 1 }, { opacity: 0 }] },
  encolher: { rotulo: "Encolher até a abinha", duracao: 300, curva: "cubic-bezier(0.4, 0, 0.9, 0.4)",
    quadros: [{ opacity: 1, transform: "scale(1)", transformOrigin: "right center" },
      { opacity: 0, transform: "scale(0.15)", transformOrigin: "right center" }] },
};

/** Animações de maximizar. Quadros dependem da posição anterior → função `quadros(r)`. */
const ANIMACOES_MAXIMIZAR = {
  persiana: { rotulo: "Persiana continua (padrão)", duracao: 360, curva: "cubic-bezier(0.22, 0.8, 0.24, 1)",
    quadros: (r) => [{ clipPath: `inset(0 ${r.direita}px 0 ${r.esquerda}px)` }, { clipPath: "inset(0 0 0 0)" }] },
  escala: { rotulo: "Expandir (escala)", duracao: 320, curva: "cubic-bezier(0.2, 0.8, 0.2, 1)",
    quadros: (r) => [{ transform: `translateX(${r.esquerda}px) scaleX(${r.fracao})`, transformOrigin: "left center" },
      { transform: "translateX(0) scaleX(1)", transformOrigin: "left center" }] },
  fade: { rotulo: "Esmaecer (fade)", duracao: 240, curva: "cubic-bezier(0, 0, 0.58, 1)",
    quadros: () => [{ opacity: 0.3 }, { opacity: 1 }] },
  instantaneo: { rotulo: "Instantâneo", duracao: 0, curva: "linear", quadros: () => [{}, {}] },
};

/** Animações de fechar (Estado 0). */
const ANIMACOES_FECHAR = {
  subir: { rotulo: "Subir e desaparecer (padrão)", duracao: 380, curva: "cubic-bezier(0.55, 0, 0.85, 0.35)",
    quadros: [{ transform: "translateY(0)", opacity: 1 }, { transform: "translateY(-100%)", opacity: 0.35 }] },
  subir_desintegrar: { rotulo: "Subir + desintegrar (de baixo para cima)", duracao: 520,
    curva: "cubic-bezier(0.55, 0, 0.85, 0.35)", classe: "desintegrando",
    quadros: [{ transform: "translateY(0)", "--desintegrar": "0%", opacity: 1 },
      { transform: "translateY(-60%)", "--desintegrar": "100%", opacity: 0 }] },
  como_minimizar: { rotulo: "Igual ao minimizar" },
  fade: { rotulo: "Esmaecer (fade)", duracao: 220, curva: "cubic-bezier(0.42, 0, 1, 1)",
    quadros: [{ opacity: 1 }, { opacity: 0 }] },
  encolher: { rotulo: "Encolher", duracao: 260, curva: "cubic-bezier(0.4, 0, 0.9, 0.4)",
    quadros: [{ opacity: 1, transform: "scale(1)" }, { opacity: 0, transform: "scale(0.85)" }] },
};

const CURVAS_NOMEADAS = {
  linear: [0, 0, 1, 1], ease: [0.25, 0.1, 0.25, 1], "ease-in": [0.42, 0, 1, 1],
  "ease-out": [0, 0, 0.58, 1], "ease-in-out": [0.42, 0, 0.58, 1],
};

/** Verdadeiro se o sistema pede menos movimento (prefers-reduced-motion). */
function reduzirMovimento() {
  return window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;
}

/**
 * Espelha uma curva de aceleração no tempo: tocar a curva espelhada de trás para frente
 * reproduz exatamente o movimento original revertido (mesma cadência).
 * cubic-bezier(x1, y1, x2, y2) → cubic-bezier(1−x2, 1−y2, 1−x1, 1−y1).
 */
function espelharCurva(curva) {
  let p = CURVAS_NOMEADAS[curva.trim()];
  if (!p) {
    const m = /cubic-bezier\(([^)]+)\)/.exec(curva);
    if (!m) return curva;
    p = m[1].split(",").map(Number);
  }
  const [x1, y1, x2, y2] = p;
  const r = (n) => +n.toFixed(4);
  return `cubic-bezier(${r(1 - x2)}, ${r(1 - y2)}, ${r(1 - x1)}, ${r(1 - y1)})`;
}

/** Toca uma animação (Web Animations API) e resolve quando termina. */
function animarElemento(el, quadros, duracao, curva) {
  if (!el.animate || duracao <= 0 || reduzirMovimento()) return Promise.resolve();
  const anim = el.animate(quadros, { duration: duracao, easing: curva, fill: "both" });
  // Garantia: se o navegador pausar as animações (aba em segundo plano), a ação não trava.
  const limite = new Promise((resolve) => setTimeout(resolve, duracao + 150));
  return Promise.race([anim.finished.catch(() => {}), limite]).then(() => anim);
}

/** Uma miniaba: instância independente, com DOM e conteúdo próprios (nada é compartilhado). */
class Miniaba {
  constructor(gerente, { titulo, renderizar, chave = null }) {
    Miniaba.contador = (Miniaba.contador || 0) + 1;
    this.id = `miniaba-${Miniaba.contador}`;
    this.gerente = gerente;
    this.titulo = titulo || "Miniaba";
    this.chave = chave;
    this.estado = 1;
    this.forma = "normal"; // "normal" | "lombada" (Estado 2 por navegação)
    this.anterior = null; // miniaba coberta por esta (vira lombada)
    this.proxima = null; // miniaba que cobriu esta
    this.criarElementos();
    if (renderizar) renderizar(this.conteudo, this);
  }

  /** Cria a seção da miniaba, a barra superior (arrasto + 3 botões) e a abinha. */
  criarElementos() {
    const el = document.createElement("section");
    el.className = "miniaba";
    el.id = this.id;
    el.setAttribute("role", "dialog");
    el.innerHTML = `
      <header class="miniaba-barra">
        <div class="miniaba-arrasto"><span class="miniaba-titulo"></span></div>
        <div class="miniaba-botoes">
          <button type="button" class="mb-btn mb-amarelo" data-acao="minimizar" data-icone="–" aria-label="Minimizar" title="Minimizar"></button>
          <button type="button" class="mb-btn mb-verde" data-acao="maximizar" data-icone="□" aria-label="Maximizar" title="Maximizar"></button>
          <button type="button" class="mb-btn mb-vermelho" data-acao="fechar" data-icone="×" aria-label="Fechar" title="Fechar"></button>
        </div>
      </header>
      <button type="button" class="miniaba-lombada-rotulo" title="Voltar para esta página">
        <span class="lombada-seta">↩</span><span class="lombada-texto"></span>
      </button>
      <div class="miniaba-conteudo"></div>`;
    this.el = el;
    this.conteudo = el.querySelector(".miniaba-conteudo");
    el.querySelector(".miniaba-botoes").addEventListener("pointerdown", (e) => e.stopPropagation());
    el.querySelector(".miniaba-botoes").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-acao]");
      if (btn) this.gerente[btn.dataset.acao](this);
    });
    el.querySelector(".miniaba-arrasto").addEventListener("pointerdown", (e) => this.gerente.iniciarArrasto(this, e));
    el.querySelector(".miniaba-lombada-rotulo").addEventListener("click", () => this.gerente.voltarParaLombada(this));

    const abinha = document.createElement("button");
    abinha.type = "button";
    abinha.className = "abinha";
    abinha.addEventListener("click", () => this.gerente.restaurar(this));
    this.abinhaEl = abinha;
    this.definirTitulo(this.titulo);
  }

  /** Atualiza o título na barra, na lombada, na abinha e nos rótulos de acessibilidade. */
  definirTitulo(titulo) {
    this.titulo = titulo;
    this.el.querySelector(".miniaba-titulo").textContent = titulo;
    this.el.querySelector(".lombada-texto").textContent = titulo;
    this.el.setAttribute("aria-label", titulo);
    this.abinhaEl.title = titulo;
    this.abinhaEl.setAttribute("aria-label", `Restaurar miniaba: ${titulo}`);
    this.abinhaEl.innerHTML = `<span>${titulo.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`)}</span>`;
  }
}

/** Gerenciador central: guarda as miniabas, seus estados e ordem, e calcula o Tipo atual. */
class MiniabaManager {
  constructor(raiz) {
    this.raiz = raiz;
    this.camada = raiz.querySelector(".miniabas-camada");
    this.pilhaEl = raiz.querySelector(".abinhas");
    this.indicador = document.createElement("div");
    this.indicador.className = "miniaba-indicador";
    this.indicador.hidden = true;
    this.camada.append(this.indicador);
    this.miniabas = new Map(); // id → Miniaba (todas que existem: Estados 1, 2 e 3)
    this.ordem = []; // cabeças abertas (Estado 1), da DIREITA para a ESQUERDA
    this.pilha = []; // cabeças minimizadas, da BASE (mais antiga) para o TOPO
    this.maximizada = null;
    this.config = this.carregarConfig();
    this.tipo = { primario: "0", todos: ["0"] };
    window.addEventListener("resize", () => this.aplicarLayout());
    this.aplicarLayout();
  }

  // ------------------------------------------------------------ configuração

  /** Lê as preferências do localStorage (com valores padrão para o que faltar). */
  carregarConfig() {
    try {
      const salvo = JSON.parse(localStorage.getItem(MINIABA_CONFIG_CHAVE) || "{}");
      return { ...MINIABA_CONFIG_PADRAO, ...salvo };
    } catch {
      return { ...MINIABA_CONFIG_PADRAO };
    }
  }

  /** Altera uma preferência, salva e reaplica o layout. */
  definirConfig(chave, valor) {
    if (!(chave in MINIABA_CONFIG_PADRAO)) return;
    this.config[chave] = typeof MINIABA_CONFIG_PADRAO[chave] === "number" ? Number(valor) || 0 : valor;
    try { localStorage.setItem(MINIABA_CONFIG_CHAVE, JSON.stringify(this.config)); } catch { /* sem armazenamento */ }
    this.aplicarLayout();
  }

  // ------------------------------------------------------------ medidas

  /** Largura de uma miniaba: 90% da margem vazia à direita do conteúdo, ou ~30% da janela. */
  larguraMiniaba() {
    const vw = window.innerWidth;
    if (vw < MINIABA_LARGURA_CELULAR) return vw;
    const margem = (vw - Math.min(vw, MINIABA_APP_LARGURA)) / 2;
    if (margem * 0.9 >= MINIABA_LARGURA_MIN) return Math.floor(margem * 0.9);
    return Math.floor(Math.min(vw, Math.max(MINIABA_LARGURA_MIN, vw * 0.3)));
  }

  /** Largura da lombada: 1/3 da miniaba. */
  larguraLombada() {
    return Math.floor(this.larguraMiniaba() / 3);
  }

  /** Quantas miniabas cabem abertas lado a lado (ou o limite manual, se configurado). */
  limiteAbertas() {
    if (this.config.limiteManual > 0) return this.config.limiteManual;
    return Math.max(1, Math.floor(window.innerWidth / this.larguraMiniaba()));
  }

  // ------------------------------------------------------------ cadeias de navegação

  /** Lombadas atrás de uma cabeça, da mais recente para a mais antiga. */
  lombadasDe(cabeca) {
    const lista = [];
    for (let m = cabeca.anterior; m; m = m.anterior) lista.push(m);
    return lista;
  }

  /** Miniaba do topo da cadeia (a visível) que contém `m`. */
  cabecaDe(m) {
    let atual = m;
    while (atual.proxima) atual = atual.proxima;
    return atual;
  }

  // ------------------------------------------------------------ ações

  /**
   * Abre uma nova miniaba (Estado 1). Ao atingir o limite, a mais à esquerda é minimizada e a
   * nova abre colada à direita de quem pediu (`solicitante`).
   */
  abrir({ titulo, renderizar, chave = null, solicitante = null }) {
    if (chave) {
      const existente = [...this.miniabas.values()].find((m) => m.chave === chave && !m.proxima);
      if (existente) { this.trazerParaFrente(existente); return existente; }
    }
    const m = new Miniaba(this, { titulo, renderizar, chave });
    this.miniabas.set(m.id, m);
    this.camada.append(m.el);
    const cabecaSolicitante = solicitante ? this.cabecaDe(solicitante) : null;
    this.liberarEspaco(cabecaSolicitante);
    const idx = cabecaSolicitante ? this.ordem.indexOf(cabecaSolicitante) : -1;
    if (idx >= 0) this.ordem.splice(idx, 0, m); else this.ordem.push(m);
    this.aplicarLayout();
    this.animarAbertura(m);
    return m;
  }

  /** Se o limite de abertas foi atingido, minimiza a mais à esquerda (exceto `preservar`). */
  liberarEspaco(preservar = null) {
    while (this.ordem.length >= this.limiteAbertas()) {
      const candidatas = this.ordem.filter((m) => m !== preservar);
      if (!candidatas.length) break;
      this.minimizar(candidatas[candidatas.length - 1], { automatico: true });
    }
  }

  /** Abertura por navegação (C.6): a nova cobre `origem`, que vira lombada à esquerda. */
  navegar(origem, { titulo, renderizar }) {
    const cabeca = this.cabecaDe(origem);
    if (this.maximizada === cabeca || cabeca.estado !== 1) return this.abrir({ titulo, renderizar, solicitante: null });
    const nova = new Miniaba(this, { titulo, renderizar });
    this.miniabas.set(nova.id, nova);
    this.camada.append(nova.el);
    nova.anterior = cabeca;
    cabeca.proxima = nova;
    cabeca.estado = 2;
    cabeca.forma = "lombada";
    this.ordem[this.ordem.indexOf(cabeca)] = nova;
    this.aplicarLayout();
    this.animarAbertura(nova);
    animarElemento(cabeca.el, [{ opacity: 0.2, transform: "translateX(40px)" }, { opacity: 1, transform: "none" }],
      260, "cubic-bezier(0.2, 0.8, 0.2, 1)").then((a) => a?.cancel?.());
    return nova;
  }

  /** Clique numa lombada: ela volta a ser a página visível; as páginas à frente são fechadas. */
  voltarParaLombada(lombada) {
    const cabeca = this.cabecaDe(lombada);
    if (cabeca === lombada) return;
    const descartar = [];
    for (let m = lombada.proxima; m; m = m.proxima) descartar.push(m);
    const pos = this.ordem.indexOf(cabeca);
    lombada.proxima = null;
    lombada.estado = 1;
    lombada.forma = "normal";
    if (pos >= 0) this.ordem[pos] = lombada;
    for (const m of descartar) this.descartar(m);
    this.aplicarLayout();
    this.animarAbertura(lombada);
  }

  /** Remove uma miniaba do DOM e do registro, sem animação. */
  descartar(m) {
    m.estado = 0;
    m.el.remove();
    m.abinhaEl.remove();
    this.miniabas.delete(m.id);
  }

  /** Minimiza (Estado 2): a cadeia vira uma abinha; animação = reverso da abertura (padrão). */
  async minimizar(m, { automatico = false } = {}) {
    const cabeca = this.cabecaDe(m);
    if (cabeca.estado === 2 && cabeca.forma === "normal") return;
    const eraMax = this.maximizada === cabeca;
    this.ordem = this.ordem.filter((x) => x !== cabeca);
    if (eraMax) this.maximizada = null;
    cabeca.estado = 2;
    cabeca.forma = "normal";
    if (this.config.posicaoNovaAbinha === "base") this.pilha.unshift(cabeca); else this.pilha.push(cabeca);
    cabeca.el.classList.add("saindo");
    const lombadas = this.lombadasDe(cabeca);
    lombadas.forEach((l) => l.el.classList.add("oculta"));
    this.aplicarLayout();
    const anim = this.animacaoMinimizar();
    await animarElemento(cabeca.el, anim.quadros, automatico ? Math.min(anim.duracao, 220) : anim.duracao, anim.curva)
      .then((a) => { cabeca.el.classList.remove("saindo"); this.aplicarLayout(); a?.cancel?.(); });
  }

  /** Clique na abinha: a miniaba volta a abrir (animação de abertura) na posição mais à esquerda. */
  restaurar(m) {
    const cabeca = this.cabecaDe(m);
    if (!this.pilha.includes(cabeca)) return;
    this.pilha = this.pilha.filter((x) => x !== cabeca);
    this.liberarEspaco();
    cabeca.estado = 1;
    this.ordem.push(cabeca);
    this.lombadasDe(cabeca).forEach((l) => l.el.classList.remove("oculta"));
    this.aplicarLayout();
    this.animarAbertura(cabeca);
  }

  /** Traz para a frente uma miniaba já existente (restaura se minimizada). */
  trazerParaFrente(m) {
    const cabeca = this.cabecaDe(m);
    if (this.pilha.includes(cabeca)) this.restaurar(cabeca);
    else cabeca.el.animate?.([{ filter: "brightness(1.35)" }, { filter: "none" }], 450);
  }

  /** Botão verde: maximiza (Estado 3) ou, se já maximizada, volta ao tamanho normal. */
  async maximizar(m) {
    const cabeca = this.cabecaDe(m);
    const antes = cabeca.el.getBoundingClientRect();
    const vw = window.innerWidth;
    const anim = ANIMACOES_MAXIMIZAR[this.config.animMaximizar] || ANIMACOES_MAXIMIZAR.persiana;
    const r = { esquerda: Math.max(0, antes.left), direita: Math.max(0, vw - antes.right),
      fracao: Math.max(0.05, antes.width / vw) };
    if (this.maximizada === cabeca) {
      this.maximizada = null;
      cabeca.estado = 1;
      if (!this.ordem.includes(cabeca)) this.ordem.push(cabeca);
      this.atualizarTipo();
      // reverso da maximização, mesma cadência
      const quadros = anim.quadros(this.retanguloDestino(cabeca));
      await animarElemento(cabeca.el, [...quadros].reverse(), anim.duracao, espelharCurva(anim.curva))
        .then((a) => { this.aplicarLayout(); a?.cancel?.(); });
      return;
    }
    if (this.maximizada) await this.maximizar(this.maximizada);
    if (this.config.outrasAoMaximizar === "minimizar") {
      for (const outra of [...this.ordem]) if (outra !== cabeca) this.minimizar(outra, { automatico: true });
    }
    this.maximizada = cabeca;
    cabeca.estado = 3;
    this.aplicarLayout();
    animarElemento(cabeca.el, anim.quadros(r), anim.duracao, anim.curva).then((a) => a?.cancel?.());
  }

  /** Posição que a miniaba ocupará ao sair da maximização (para animar o reverso). */
  retanguloDestino(cabeca) {
    const vw = window.innerWidth;
    const salva = this.maximizada;
    this.maximizada = null;
    const geo = this.calcularGeometria().get(cabeca);
    this.maximizada = salva;
    if (!geo) return { esquerda: 0, direita: 0, fracao: 1 };
    return { esquerda: geo.left, direita: Math.max(0, vw - geo.left - geo.width), fracao: geo.width / vw };
  }

  /** Botão vermelho: fecha (Estado 0) subindo; se havia lombada atrás, ela volta a ser a página. */
  async fechar(m) {
    const cabeca = this.cabecaDe(m);
    const anterior = cabeca.anterior;
    const pos = this.ordem.indexOf(cabeca);
    if (this.maximizada === cabeca) this.maximizada = null;
    this.pilha = this.pilha.filter((x) => x !== cabeca);
    if (anterior) {
      anterior.proxima = null;
      anterior.estado = 1;
      anterior.forma = "normal";
      if (pos >= 0) this.ordem[pos] = anterior; else this.ordem.push(anterior);
    } else {
      this.ordem = this.ordem.filter((x) => x !== cabeca);
    }
    cabeca.estado = 0;
    this.miniabas.delete(cabeca.id);
    cabeca.abinhaEl.remove();
    cabeca.el.classList.add("saindo");
    this.aplicarLayout();
    const anim = this.animacaoFechar();
    if (anim.classe) cabeca.el.classList.add(anim.classe);
    await animarElemento(cabeca.el, anim.quadros, anim.duracao, anim.curva);
    cabeca.el.remove();
    this.aplicarLayout();
  }

  // ------------------------------------------------------------ animações

  /** Toca a animação de abertura configurada. */
  animarAbertura(m) {
    const a = ANIMACOES_ABRIR[this.config.animAbrir] || ANIMACOES_ABRIR.persiana;
    m.el.classList.add("entrando");
    return animarElemento(m.el, a.quadros, a.duracao, a.curva).then((anim) => {
      m.el.classList.remove("entrando");
      anim?.cancel?.();
    });
  }

  /** Quadros/duração/curva do minimizar; `reverso` espelha a abertura no tempo. */
  animacaoMinimizar() {
    const escolhida = ANIMACOES_MINIMIZAR[this.config.animMinimizar] || ANIMACOES_MINIMIZAR.reverso;
    if (escolhida.quadros) return escolhida;
    const abrir = ANIMACOES_ABRIR[this.config.animAbrir] || ANIMACOES_ABRIR.persiana;
    return { quadros: [...abrir.quadros].reverse(), duracao: abrir.duracao, curva: espelharCurva(abrir.curva) };
  }

  /** Quadros/duração/curva do fechar configurado. */
  animacaoFechar() {
    const escolhida = ANIMACOES_FECHAR[this.config.animFechar] || ANIMACOES_FECHAR.subir;
    return escolhida.quadros ? escolhida : this.animacaoMinimizar();
  }

  // ------------------------------------------------------------ layout e Tipo

  /** Calcula left/width de cada miniaba visível (cabeças e lombadas). */
  calcularGeometria() {
    const vw = window.innerWidth;
    const W = this.larguraMiniaba();
    const LW = this.larguraLombada();
    const geo = new Map();
    let direita = vw;
    for (const cabeca of this.ordem) {
      if (cabeca === this.maximizada) continue; // fora da fileira enquanto maximizada
      const lombadas = this.lombadasDe(cabeca);
      const extra = lombadas.length ? LW + (lombadas.length - 1) * LOMBADA_DESLOCAMENTO : 0;
      const largura = Math.max(200, Math.min(W, vw - extra));
      const left = direita - largura;
      geo.set(cabeca, { left, width: largura, z: 3 });
      lombadas.forEach((l, i) => geo.set(l, { left: left - LW - i * LOMBADA_DESLOCAMENTO, width: LW, z: 2 - i * 0.01 }));
      direita = left - extra;
    }
    // a maximizada fica no fundo: as outras abertas aparecem por cima dela, com o conteúdo visível
    if (this.maximizada) geo.set(this.maximizada, { left: 0, width: vw, z: 1 });
    return geo;
  }

  /** Aplica posições/estados no DOM, renderiza a pilha e expõe o Tipo atual. */
  aplicarLayout() {
    const geo = this.calcularGeometria();
    for (const m of this.miniabas.values()) {
      const g = geo.get(m);
      const lomb = m.forma === "lombada";
      m.el.classList.toggle("is-lombada", lomb);
      m.el.classList.toggle("is-max", this.maximizada === m);
      m.el.dataset.estado = String(m.estado);
      const lombadaDaMax = this.maximizada && this.cabecaDe(m) === this.maximizada && lomb;
      if (!g || lombadaDaMax || (m.estado === 2 && !lomb)) {
        if (!m.el.classList.contains("saindo")) m.el.classList.add("oculta");
        continue;
      }
      m.el.classList.remove("oculta");
      m.el.style.left = `${Math.round(g.left)}px`;
      m.el.style.width = `${Math.round(g.width)}px`;
      m.el.style.zIndex = String(Math.round(g.z * 100));
    }
    this.renderizarAbinhas();
    this.atualizarTipo();
  }

  /** Desenha a pilha de abinhas (a primeira da lista fica embaixo). */
  renderizarAbinhas() {
    this.pilhaEl.replaceChildren(...this.pilha.map((m) => m.abinhaEl));
    const esquerda = !!this.maximizada && this.config.ladoAbinhasMax === "esquerda";
    this.pilhaEl.classList.toggle("lado-esquerdo", esquerda);
  }

  /** Calcula o Tipo (0–7.2) do conjunto, por prioridade: 6 → 7.x → 4 → 3 → 1 → 5/2.x → 0. */
  calcularTipo() {
    const abertas = this.ordem.filter((m) => m !== this.maximizada).length;
    const minimizadas = this.pilha.length;
    const max = !!this.maximizada;
    const todos = [];
    if (max) todos.push("6");
    if (abertas >= 2 && abertas >= this.limiteAbertas()) todos.push(minimizadas ? "7.2" : "7.1");
    if (abertas >= 1 && minimizadas >= 1) todos.push("4");
    if (abertas >= 2) todos.push("3");
    if (abertas === 1) todos.push("1");
    if (abertas === 0 && minimizadas >= 2) todos.push("5");
    if (abertas === 0 && minimizadas >= 1) todos.push(max && this.config.ladoAbinhasMax === "esquerda" ? "2.2" : "2.1");
    if (!todos.length) todos.push("0");
    return { primario: todos[0], todos };
  }

  /** Atualiza `data-miniaba-tipo` (primário) e `data-miniaba-tipos` (todos) na raiz. */
  atualizarTipo() {
    this.tipo = this.calcularTipo();
    this.raiz.dataset.miniabaTipo = this.tipo.primario;
    this.raiz.dataset.miniabaTipos = this.tipo.todos.join(" ");
  }

  // ------------------------------------------------------------ reordenação por arrasto

  /** Início do arrasto pela barra superior (reordenar; preparado para "empurrar para fechar"). */
  iniciarArrasto(m, ev) {
    if (ev.button !== 0 || m.estado !== 1 || m.forma !== "normal" || this.maximizada === m) return;
    ev.preventDefault();
    const barra = ev.currentTarget;
    barra.setPointerCapture(ev.pointerId);
    const inicioX = ev.clientX;
    const inicioY = ev.clientY;
    let destino = this.ordem.indexOf(m);
    this.raiz.classList.add("arrastando");
    m.el.classList.add("sendo-arrastada");

    const mover = (e) => {
      const dx = e.clientX - inicioX;
      const dy = Math.min(0, e.clientY - inicioY);
      m.el.style.transform = `translate(${dx}px, ${MINIABA_FECHAR_EMPURRANDO ? dy : 0}px)`;
      destino = this.indiceDeSoltura(m, e.clientX);
      this.mostrarIndicador(m, destino);
    };
    const soltar = (e) => {
      barra.removeEventListener("pointermove", mover);
      barra.removeEventListener("pointerup", soltar);
      barra.removeEventListener("pointercancel", soltar);
      this.raiz.classList.remove("arrastando");
      m.el.classList.remove("sendo-arrastada");
      m.el.style.transform = "";
      this.indicador.hidden = true;
      if (MINIABA_FECHAR_EMPURRANDO && inicioY - e.clientY > MINIABA_DISTANCIA_EMPURRAR) { this.fechar(m); return; }
      const atual = this.ordem.indexOf(m);
      if (destino !== atual) {
        this.ordem.splice(atual, 1);
        this.ordem.splice(destino, 0, m);
      }
      this.aplicarLayout();
    };
    barra.addEventListener("pointermove", mover);
    barra.addEventListener("pointerup", soltar);
    barra.addEventListener("pointercancel", soltar);
  }

  /** Posição na `ordem` (direita→esquerda) onde a miniaba arrastada cairia. */
  indiceDeSoltura(m, x) {
    const geo = this.calcularGeometria();
    const outras = this.ordem.filter((o) => o !== m);
    let idx = 0;
    for (const o of outras) {
      const g = geo.get(o);
      if (g && x < g.left + g.width / 2) idx += 1;
    }
    return idx;
  }

  /** Desenha a linha que indica onde a miniaba será solta. */
  mostrarIndicador(m, destino) {
    const geo = this.calcularGeometria();
    const outras = this.ordem.filter((o) => o !== m);
    let x = window.innerWidth - 4;
    if (destino > 0 && outras[destino - 1]) x = geo.get(outras[destino - 1]).left - 2;
    this.indicador.style.left = `${Math.max(0, x)}px`;
    this.indicador.hidden = false;
  }
}
