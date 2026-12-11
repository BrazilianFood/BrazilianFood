// Tema visual e primitivas de animação compartilhadas por todas as cenas.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing, random, staticFile} from 'remotion';

export const W = 1920, H = 1080;
export const CORES: Record<string, string> = {
  ciano: '#38bdf8', ambar: '#f59e0b', rosa: '#fb7185', verde: '#34d399', violeta: '#a78bfa', vermelho: '#ef4444',
  amarelo: '#fde047', branco: '#f1f5f9', cinza: '#64748b',
};
export const cor = (c?: string, padrao = '#38bdf8') => (!c ? padrao : c.startsWith('#') ? c : CORES[c] || padrao);
export const FONTE = 'Inter, "Inter Display", sans-serif';
export const DISPLAY = '"Inter Display", Inter, sans-serif';
export const MONO = '"DejaVu Sans Mono", "Liberation Mono", monospace';
export const SERIFA = '"Noto Serif", "DejaVu Serif", serif';
export const FUNDO = '#070b14';

// mola padrão "viral": entra rápido e assenta com um pequeno quique
export const useMola = (atraso = 0, cfg: any = {damping: 13, mass: 0.7, stiffness: 140}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  return spring({frame: f - atraso, fps, config: cfg});
};
export const suave = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.22, 1, 0.36, 1)});

// fundo vivo: gradiente que respira + brilho colorido + grade de pontos + vinheta + grão
export const Fundo: React.FC<{tom?: string; intensidade?: number}> = ({tom = '#38bdf8', intensidade = 1}) => {
  const f = useCurrentFrame();
  const a = Math.sin(f / 70) * 8, b = Math.cos(f / 90) * 6;
  return (
    <AbsoluteFill style={{background: FUNDO, overflow: 'hidden', zIndex: -1}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at ${30 + a}% ${25 + b}%, ${tom}38, transparent 55%), radial-gradient(circle at ${78 - a}% ${80 - b}%, #7c3aed30, transparent 50%)`, opacity: intensidade}} />
      <AbsoluteFill style={{backgroundImage: 'radial-gradient(rgba(255,255,255,0.07) 1.2px, transparent 1.3px)', backgroundSize: '44px 44px', transform: `translateY(${(f * 0.3) % 44}px)`}} />
    </AbsoluteFill>
  );
};

export const Vinheta: React.FC = () => {
  const f = useCurrentFrame();
  const sx = Math.floor(random(`g${f}`) * 200), sy = Math.floor(random(`h${f}`) * 200);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)'}} />
      <AbsoluteFill style={{opacity: 0.06, backgroundImage: "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/></filter><rect width='200' height='200' filter='url(%23n)'/></svg>\")", backgroundPosition: `${sx}px ${sy}px`}} />
    </AbsoluteFill>
  );
};

// Título de seção pequeno (rótulo em caixa alta)
export const Rotulo: React.FC<{texto: string; c?: string; atraso?: number; style?: React.CSSProperties}> = ({texto, c = '#38bdf8', atraso = 0, style}) => {
  const s = useMola(atraso);
  return <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 28, letterSpacing: 6, color: c, textTransform: 'uppercase', opacity: s, transform: `translateX(${(1 - s) * -40}px)`, ...style}}>{texto}</div>;
};

// Texto que entra palavra por palavra (tipografia cinética)
export const Cinetico: React.FC<{texto: string; tam?: number; destaque?: string[]; c?: string; atraso?: number; passo?: number; peso?: number; centro?: boolean; largura?: number}> =
  ({texto, tam = 110, destaque = [], c = '#38bdf8', atraso = 0, passo = 3, peso = 900, centro = true, largura = 1600}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const palavras = texto.split(' ');
  const limpa = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}%]/gu, '');
  const dest = destaque.map(limpa);
  return (
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: centro ? 'center' : 'flex-start', gap: `${tam * 0.12}px ${tam * 0.26}px`, maxWidth: largura}}>
      {palavras.map((w, i) => {
        const s = spring({frame: f - atraso - i * passo, fps, config: {damping: 12, mass: 0.6, stiffness: 160}});
        const d = dest.includes(limpa(w));
        return <span key={i} style={{fontFamily: DISPLAY, fontWeight: peso, fontSize: tam, lineHeight: 1.02, color: d ? c : '#f8fafc', opacity: Math.min(1, s * 1.4),
          transform: `translateY(${(1 - s) * tam * 0.55}px) rotate(${(1 - s) * (i % 2 ? 4 : -4)}deg) scale(${0.7 + 0.3 * s})`, display: 'inline-block',
          textShadow: d ? `0 0 40px ${c}88` : '0 6px 30px rgba(0,0,0,0.5)'}}>{w}</span>;
      })}
    </div>
  );
};

// número que conta
export const fmtNum = (v: number, casas = 0) => v.toLocaleString('pt-BR', {minimumFractionDigits: casas, maximumFractionDigits: casas});

// tremida de câmera em impacto (decai)
export const useTremor = (no: number, forca = 14, dur = 10) => {
  const f = useCurrentFrame();
  const k = f - no;
  if (k < 0 || k > dur) return 'translate(0,0)';
  const d = 1 - k / dur;
  return `translate(${(random(`x${k}`) - 0.5) * forca * d}px, ${(random(`y${k}`) - 0.5) * forca * d}px)`;
};

export const Bandeira: React.FC<{a2?: string; h?: number; style?: React.CSSProperties}> = ({a2, h = 40, style}) => {
  if (!a2) return null;
  return <img src={staticFile(`bandeiras/${a2}.png`)} style={{height: h, width: h * 4 / 3, borderRadius: 4, boxShadow: '0 4px 14px rgba(0,0,0,0.4)', objectFit: 'cover', ...style}} />;
};

export const Fonte: React.FC<{texto?: string}> = ({texto}) => {
  const s = useMola(20);
  if (!texto) return null;
  return <div style={{position: 'absolute', right: 56, top: 112, fontFamily: FONTE, fontSize: 22, color: '#94a3b8', opacity: s * 0.9, textAlign: 'right'}}>Fonte: {texto}</div>;
};
