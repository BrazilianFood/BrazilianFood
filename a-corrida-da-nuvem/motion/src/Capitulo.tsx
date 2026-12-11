// Composição de um capítulo: encadeia os trechos (beats) com transições, aplica a moldura
// (selo do capítulo, legenda palavra a palavra, barra de progresso, vinheta e grão).
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, interpolate, Easing} from 'remotion';
import {FONTE, DISPLAY, cor, Vinheta, W, H} from './tema';
import {Globo, Cam} from './cenas/Globo';
import {Frase, Ano, Pessoa, Titulo, CapituloCard, Mosaico, Creditos} from './cenas/Texto';
import {Terminal, Navegador, Documento, Chat, Trio, Chip, Feed, Links, Pacotes, RedeTipos} from './cenas/Objetos';
import {Numero, Comparar, Barras, Curva, Pictograma, MapaRegioes, Treemap, Lista, Cartoes, Camadas, LinhaTempo, Foto} from './cenas/Dados';

export type Beat = {tipo: string; v: any; ini: number; dur: number; trans: string; camIni?: Cam; temImagem?: boolean};
export type Palavra = {i: number; f: number; w: string; g: number}; // frame, palavra, grupo de legenda
export type PropsCap = {beats: Beat[]; palavras: Palavra[]; cap: {num: string; titulo: string; cor: string}; prog0: number; prog1: number; marcos: number[]; total: number};

const T = 12; // frames de transição

const Cena: React.FC<{b: Beat; tom: string}> = ({b, tom}) => {
  const p = {v: b.v, tom, dur: b.dur};
  switch (b.tipo) {
    case 'globo': case 'satelite': return <Globo v={b.tipo === 'satelite' ? {foco: [b.v.lon, b.v.lat], zoom: 9, pinos: [[b.v.nome, b.v.lon, b.v.lat]], foto: b.v.foto} : b.v} dur={b.dur} camIni={b.camIni} tom={tom} />;
    case 'frase': return <Frase {...p} />;
    case 'ano': return <Ano {...p} />;
    case 'pessoa': return <Pessoa {...p} />;
    case 'titulo': return <Titulo {...p} />;
    case 'capitulo': return <CapituloCard {...p} />;
    case 'mosaico': return <Mosaico {...p} />;
    case 'creditos': return <Creditos {...p} />;
    case 'terminal': return <Terminal {...p} />;
    case 'navegador': return <Navegador {...p} />;
    case 'documento': return <Documento {...p} />;
    case 'chat': return <Chat {...p} />;
    case 'trio': return <Trio {...p} />;
    case 'chip': return <Chip {...p} />;
    case 'feed': return <Feed {...p} />;
    case 'links': return <Links {...p} />;
    case 'pacotes': return <Pacotes {...p} />;
    case 'rede_tipos': return <RedeTipos {...p} />;
    case 'numero': return <Numero {...p} />;
    case 'comparar': return <Comparar {...p} />;
    case 'barras': return <Barras {...p} />;
    case 'curva': return <Curva {...p} />;
    case 'pictograma': return <Pictograma {...p} />;
    case 'mapa_regioes': return <MapaRegioes {...p} />;
    case 'treemap': return <Treemap {...p} />;
    case 'lista': return <Lista {...p} />;
    case 'cartoes': return <Cartoes {...p} />;
    case 'camadas': return <Camadas {...p} />;
    case 'linha_tempo': return <LinhaTempo {...p} />;
    case 'foto': return <Foto {...p} temImagem={!!b.temImagem} />;
    default: return <AbsoluteFill style={{background: '#300', color: 'white', fontSize: 60}}>tipo desconhecido: {b.tipo}</AbsoluteFill>;
  }
};

// envoltório de entrada: aplica a transição nos primeiros T frames do trecho
const Entrada: React.FC<{tipo: string; children: React.ReactNode}> = ({tipo, children}) => {
  const f = useCurrentFrame();
  if (tipo === 'corte' || f >= T) return <AbsoluteFill style={{isolation: 'isolate'}}>{children}</AbsoluteFill>;
  const k = interpolate(f, [0, T], [0, 1], {easing: Easing.bezier(0.16, 1, 0.3, 1)});
  let st: React.CSSProperties = {};
  if (tipo === 'zoom') st = {transform: `scale(${1.35 - 0.35 * k})`, filter: `blur(${(1 - k) * 18}px)`, opacity: k};
  if (tipo === 'chicote') st = {transform: `translateX(${(1 - k) * 100}%) skewX(${(1 - k) * -12}deg)`, filter: `blur(${(1 - k) * 24}px)`};
  if (tipo === 'subida') st = {transform: `translateY(${(1 - k) * 100}%)`, filter: `blur(${(1 - k) * 14}px)`};
  if (tipo === 'flash') st = {opacity: k};
  return <AbsoluteFill style={{...st, isolation: 'isolate'}}>{children}{tipo === 'flash' ? <AbsoluteFill style={{background: 'white', opacity: (1 - k) * 0.9}} /> : null}</AbsoluteFill>;
};

const Legenda: React.FC<{palavras: Palavra[]; tom: string}> = ({palavras, tom}) => {
  const f = useCurrentFrame();
  let idx = -1;
  for (let i = 0; i < palavras.length; i++) { if (palavras[i].f <= f) idx = i; else break; }
  if (idx < 0) return null;
  const atual = palavras[idx];
  if (f - atual.f > 75) return null; // silêncio longo: esconde
  const grupo = palavras.filter((p) => p.g === atual.g);
  return <div style={{position: 'absolute', left: 140, right: 140, bottom: 92, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 16px'}}>
    {grupo.map((p) => {
      const on = p.i === atual.i, dito = p.i <= atual.i;
      return <span key={p.i} style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 54, lineHeight: 1.15, color: on ? '#0b1020' : dito ? 'white' : 'rgba(255,255,255,0.55)',
        background: on ? '#fde047' : 'transparent', padding: '0 10px', borderRadius: 10, transform: on ? 'scale(1.08)' : 'none',
        WebkitTextStroke: on ? '0' : '2px rgba(0,0,0,0.7)', paintOrder: 'stroke fill', textShadow: on ? 'none' : '0 4px 14px rgba(0,0,0,0.9)'}}>{p.w}</span>;
    })}
  </div>;
};

const Selo: React.FC<{cap: PropsCap['cap']}> = ({cap}) => <div style={{position: 'absolute', left: 44, top: 38, display: 'flex', alignItems: 'center', gap: 14, background: 'rgba(6,10,20,0.66)',
  padding: '8px 22px 8px 16px', borderRadius: 99, fontFamily: FONTE, fontWeight: 800, fontSize: 22, letterSpacing: 2, color: '#e2e8f0'}}>
  <span style={{width: 14, height: 14, borderRadius: 7, background: cor(cap.cor)}} />{cap.num} · {cap.titulo.toUpperCase()}</div>;

const Progresso: React.FC<{p0: number; p1: number; total: number; marcos: number[]; c: string}> = ({p0, p1, total, marcos, c}) => {
  const f = useCurrentFrame();
  const fr = p0 + (p1 - p0) * (f / Math.max(1, total));
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 7, background: 'rgba(255,255,255,0.12)'}}>
    <div style={{width: `${fr * 100}%`, height: '100%', background: c, boxShadow: `0 0 12px ${c}`}} />
    {marcos.map((m, i) => <div key={i} style={{position: 'absolute', left: `${m * 100}%`, top: -4, width: 3, height: 11, background: 'rgba(255,255,255,0.6)'}} />)}
  </div>;
};

export const Capitulo: React.FC<PropsCap> = ({beats, palavras, cap, prog0, prog1, marcos, total}) => {
  const tom = cor(cap.cor);
  return <AbsoluteFill style={{background: '#070b14'}}>
    {beats.map((b, i) => {
      const prox = beats[i + 1];
      const extra = prox && prox.trans !== 'corte' ? T : 0;
      return <Sequence key={i} from={b.ini} durationInFrames={b.dur + extra}>
        <Entrada tipo={i === 0 ? 'corte' : b.trans}><Cena b={b} tom={tom} /></Entrada>
      </Sequence>;
    })}
    <Vinheta />
    <Selo cap={cap} />
    <Legenda palavras={palavras} tom={tom} />
    <Progresso p0={prog0} p1={prog1} total={total} marcos={marcos} c={tom} />
  </AbsoluteFill>;
};
