// Cenas de dados: número, comparação, barras, curva, pictograma de pessoas, regiões, treemap,
// lista, cartões, camadas da internet, linha do tempo, foto em tela cheia.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, spring, useVideoConfig, staticFile, Img} from 'remotion';
import {Fundo, useMola, FONTE, DISPLAY, cor, Rotulo, Fonte, fmtNum, Bandeira, W, H} from '../tema';

const fmt = (x: number, v: any, alvo?: number) => { const a = alvo ?? x; const casas = v.casas ?? (Number.isInteger(a) ? 0 : 1); return `${v.pre || ''}${fmtNum(casas === 0 ? Math.round(x) : x, casas)}${v.suf || ''}`; };
const Cab: React.FC<{v: any; tom: string}> = ({v, tom}) => <div style={{position: 'absolute', left: 120, top: 120, right: 120}}>
  {v.titulo ? <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 70, color: 'white', opacity: useMola(0), transform: `translateY(${(1 - useMola(0)) * 30}px)`}}>{v.titulo}</div> : null}
  {v.subtitulo ? <div style={{fontFamily: FONTE, fontSize: 34, color: '#94a3b8', marginTop: 8, opacity: useMola(6)}}>{v.subtitulo}</div> : null}
</div>;

export const Numero: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const g = spring({frame: f - 4, fps, config: {damping: 30, stiffness: 40}});
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
    <Fundo tom={tom} intensidade={1.3} />
    <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 250, color: 'white', textShadow: `0 0 80px ${cor(tom)}99`, transform: `scale(${0.85 + 0.15 * g})`}}>{fmt(v.valor * Math.min(1, g * 1.02), v, v.valor)}</div>
    <div style={{width: 900 * g, height: 8, background: cor(tom), borderRadius: 4, margin: '10px 0 30px'}} />
    <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 48, color: '#e2e8f0', maxWidth: 1400, textAlign: 'center', opacity: useMola(12)}}>{v.legenda}</div>
    <Fonte texto={v.fonte} />
  </AbsoluteFill>;
};

export const Comparar: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const itens = v.itens as any[];
  const max = Math.max(...itens.map((i) => i[1]), 1);
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <Cab v={v} tom={tom} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 300, bottom: 200, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 120}}>
      {itens.map((it, i) => {
        const s = useMola(8 + i * 10);
        const c = cor(it[3] || (i ? tom : '#64748b'));
        const r = v.modo === 'texto' ? 200 : 70 + 190 * Math.sqrt(it[1] / max) * s;
        return <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 24, opacity: s}}>
          <div style={{width: r * 2, height: r * 2, borderRadius: 999, background: `${c}33`, border: `6px solid ${c}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontFamily: DISPLAY, fontWeight: 900, fontSize: v.modo === 'texto' ? 40 : Math.max(44, Math.min(110, r * 0.5)), color: 'white', textAlign: 'center', padding: 20}}>
            {v.modo === 'texto' ? v.rotulos?.[i] : fmt(it[1] * Math.min(1, s), v, it[1])}</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 14}}><Bandeira a2={it[2]} h={36} /><span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 42, color: 'white'}}>{it[0]}</span></div>
        </div>;
      })}
    </div>
    <Fonte texto={v.fonte} />
  </AbsoluteFill>;
};

export const Barras: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const itens = v.itens as any[];
  const max = v.max || Math.max(...itens.map((i) => i[1]));
  const alt = Math.min(96, 620 / itens.length);
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <Cab v={v} tom={tom} />
    <div style={{position: 'absolute', left: 120, right: 160, top: 300}}>
      {itens.map((it, i) => {
        const s = useMola(6 + i * 5, {damping: 20, stiffness: 90});
        return <div key={i} style={{display: 'flex', alignItems: 'center', height: alt, gap: 24}}>
          <div style={{width: 520, display: 'flex', alignItems: 'center', gap: 14, justifyContent: 'flex-end', fontFamily: FONTE, fontWeight: 700, fontSize: Math.min(40, alt * 0.45), color: 'white'}}>
            <Bandeira a2={it[2]} h={30} />{it[0]}</div>
          <div style={{height: alt * 0.66, width: `${(it[1] / max) * 62 * s}%`, background: `linear-gradient(90deg, ${cor(it[3] || tom)}, ${cor(it[3] || tom)}cc)`, borderRadius: 10, boxShadow: `0 0 30px ${cor(it[3] || tom)}55`}} />
          <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: Math.min(46, alt * 0.5), color: 'white', opacity: s, whiteSpace: 'nowrap'}}>{fmt(it[1] * Math.min(1, s), v, it[1])}</div>
        </div>;
      })}
    </div>
    <Fonte texto={v.fonte} />
  </AbsoluteFill>;
};

export const Curva: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const ys: number[] = v.y, xs: string[] = v.x;
  const max = Math.max(...ys) * 1.1;
  const x0 = 200, x1 = 1640, y0 = 820, y1 = 330;
  const pts = ys.map((y, i) => [x0 + (x1 - x0) * i / (ys.length - 1), y0 - (y0 - y1) * y / max]);
  const p = interpolate(f, [8, Math.min(dur * 0.65, 110)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const n = p * (pts.length - 1); const k = Math.floor(n);
  const vis = pts.slice(0, k + 1);
  if (k < pts.length - 1) { const u = n - k; vis.push([pts[k][0] + (pts[k + 1][0] - pts[k][0]) * u, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * u]); }
  const ult = vis[vis.length - 1];
  const val = k < ys.length - 1 ? ys[k] + (ys[k + 1] - ys[k]) * (n - k) : ys[ys.length - 1];
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <Cab v={v} tom={tom} />
    <svg width={W} height={H} style={{position: 'absolute'}}>
      <defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={cor(tom)} stopOpacity={0.45} /><stop offset="1" stopColor={cor(tom)} stopOpacity={0} /></linearGradient></defs>
      <polygon points={[...vis, [ult[0], y0], [x0, y0]].map((q) => q.join(',')).join(' ')} fill="url(#ar)" />
      <polyline points={vis.map((q) => q.join(',')).join(' ')} fill="none" stroke={cor(tom)} strokeWidth={9} strokeLinejoin="round" style={{filter: `drop-shadow(0 0 12px ${cor(tom)})`}} />
      {xs.map((x, i) => <text key={i} x={pts[i][0]} y={y0 + 50} fill="#94a3b8" fontFamily="Inter" fontSize={30} textAnchor="middle">{x}</text>)}
      <circle cx={ult[0]} cy={ult[1]} r={16} fill="white" stroke={cor(tom)} strokeWidth={6} />
    </svg>
    <div style={{position: 'absolute', left: Math.min(ult[0] + 28, W - 420), top: ult[1] - 80, fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, color: 'white'}}>{fmt(val, v, ys[ys.length - 1])}</div>
    <Fonte texto={v.fonte} />
  </AbsoluteFill>;
};

// pictograma: 100 bonecos; os "ativos" acendem um a um
const Boneco: React.FC<{c: string; on: boolean; s: number}> = ({c, on, s}) => <svg width={44} height={60} viewBox="0 0 64 88" style={{transform: `scale(${0.6 + 0.4 * s})`, opacity: 0.3 + 0.7 * s}}>
  <circle cx={32} cy={16} r={13} fill={on ? c : '#334155'} />
  <path d="M10 86 L10 46 Q10 32 24 32 L40 32 Q54 32 54 46 L54 86 Z" fill={on ? c : '#334155'} />
</svg>;
export const Pictograma: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  if (v.itens) { // modo comparação de quantidades (ex.: aberturas de app)
    const max = Math.max(...v.itens.map((i: any) => i[1]));
    return <AbsoluteFill><Fundo tom={tom} /><Cab v={v} tom={tom} />
      <div style={{position: 'absolute', left: 140, right: 140, top: 320, display: 'flex', flexDirection: 'column', gap: 50}}>
        {v.itens.map(([n, q]: any, i: number) => { const s = useMola(8 + i * 8, {damping: 20, stiffness: 70}); const pontos = Math.round(q / max * 60 * s);
          return <div key={i} style={{display: 'flex', alignItems: 'center', gap: 30}}>
            <div style={{width: 260, fontFamily: FONTE, fontWeight: 800, fontSize: 42, color: 'white'}}>{n}</div>
            <div style={{display: 'flex', gap: 6, flexWrap: 'nowrap'}}>{[...Array(pontos)].map((_, k) => <div key={k} style={{width: 14, height: 44, borderRadius: 4, background: cor(tom)}} />)}</div>
            <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 50, color: 'white'}}>{fmtNum(Math.round(q * s))}</div></div>; })}
      </div>
      <div style={{position: 'absolute', left: 140, bottom: 200, fontFamily: FONTE, fontSize: 32, color: '#94a3b8'}}>{v.legenda}</div>
    </AbsoluteFill>;
  }
  const total = v.total || 100, ativos = v.ativos;
  const passo = Math.min(1.2, (dur * 0.5) / total);
  const acesos = Math.floor((interpolate as any)(f, [10, 10 + total * passo], [0, ativos], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <Cab v={v} tom={tom} />
    <div style={{position: 'absolute', left: 120, top: 290, width: 1000, display: 'grid', gridTemplateColumns: 'repeat(20, 50px)', rowGap: 4}}>
      {[...Array(total)].map((_, i) => <Boneco key={i} c={cor(tom)} on={i < acesos} s={interpolate(f, [i * 0.25, i * 0.25 + 6], [0, 1], {extrapolateRight: 'clamp'})} />)}
    </div>
    <div style={{position: 'absolute', left: 1260, top: 300, right: 100}}>
      <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 180, color: cor(tom), lineHeight: 1}}>{acesos}</div>
      <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 42, color: 'white'}}>{v.rotulo_ativos}</div>
      <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 90, color: '#64748b', marginTop: 30}}>{total - ativos}</div>
      <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 36, color: '#94a3b8'}}>{v.rotulo_inativos}</div>
      {(v.destaque || []).map(([n, q]: any, i: number) => { const s = useMola(60 + i * 14); return <div key={i} style={{marginTop: 22, opacity: s, transform: `translateX(${(1 - s) * 60}px)`, display: 'flex', alignItems: 'baseline', gap: 16}}>
        <span style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 56, color: 'white'}}>{q}%</span><span style={{fontFamily: FONTE, fontSize: 32, color: '#cbd5e1'}}>{n}</span></div>; })}
    </div>
    <Fonte texto={v.fonte} />
  </AbsoluteFill>;
};

export const MapaRegioes: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const regs = v.regioes as any[];
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <Cab v={v} tom={tom} />
    <div style={{position: 'absolute', left: 140, right: 140, top: 300, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-around', height: 560}}>
      {regs.map(([n, p, txt]: any, i: number) => { const s = useMola(8 + i * 7, {damping: 18, stiffness: 80});
        const c = p >= 85 ? '#34d399' : p >= 70 ? '#38bdf8' : p >= 50 ? '#f59e0b' : '#ef4444';
        return <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', width: 300}}>
          <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, color: 'white', opacity: s}}>{txt || `${p}%`}</div>
          <div style={{width: 160, height: 440 * p / 100 * s, background: `linear-gradient(${c}, ${c}66)`, borderRadius: '16px 16px 0 0', boxShadow: `0 0 40px ${c}55`}} />
          <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 30, color: 'white', textAlign: 'center', marginTop: 16, height: 80}}>{n}</div>
        </div>; })}
    </div>
    <Fonte texto={v.fonte} />
  </AbsoluteFill>;
};

export const Treemap: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const itens = [...v.itens].sort((a: any, b: any) => b[1] - a[1]);
  const total = itens.reduce((a: number, b: any) => a + b[1], 0);
  // fatias alternadas (slice-and-dice simples)
  const rects: any[] = []; let x = 120, y = 290, w = W - 240, h = 640; let resto = total;
  itens.forEach((it: any, i: number) => {
    const frac = it[1] / resto;
    if (i === itens.length - 1) { rects.push([x, y, w, h, it]); return; }
    if (w >= h) { const ww = w * frac; rects.push([x, y, ww, h, it]); x += ww; w -= ww; } else { const hh = h * frac; rects.push([x, y, w, hh, it]); y += hh; h -= hh; }
    resto -= it[1];
  });
  const paleta = ['#38bdf8', '#fb7185', '#475569', '#a78bfa', '#34d399', '#f59e0b'];
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <Cab v={v} tom={tom} />
    {rects.map(([rx, ry, rw, rh, it], i) => { const s = useMola(6 + i * 6);
      return <div key={i} style={{position: 'absolute', left: rx + 4, top: ry + 4, width: rw - 8, height: rh - 8, background: paleta[i % paleta.length], borderRadius: 14, opacity: s,
        transform: `scale(${0.8 + 0.2 * s})`, padding: 20, overflow: 'hidden'}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: Math.min(64, Math.max(22, rw / 9)), color: '#0b1020'}}>{it[0]}</div>
        <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: Math.min(44, Math.max(20, rw / 12)), color: '#0b1020'}}>{fmtNum(it[1], 1)} bi</div>
      </div>; })}
    <div style={{position: 'absolute', left: 120, bottom: 120, fontFamily: FONTE, fontSize: 28, color: '#94a3b8'}}>{v.unid}</div>
    <Fonte texto={v.fonte} />
  </AbsoluteFill>;
};

export const Lista: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const itens = v.itens as string[];
  const passo = Math.min(24, (dur * 0.6) / itens.length);
  return <AbsoluteFill><Fundo tom={tom} /><Cab v={v} tom={tom} />
    <div style={{position: 'absolute', left: 160, top: 300, right: 160}}>
      {itens.map((t, i) => { const s = useMola(8 + i * passo);
        return <div key={i} style={{display: 'flex', alignItems: 'center', gap: 34, marginBottom: 30, opacity: s, transform: `translateX(${(1 - s) * 200}px)`}}>
          <div style={{width: 84, height: 84, borderRadius: 20, background: cor(tom), color: '#0b1020', fontFamily: DISPLAY, fontWeight: 900, fontSize: 52, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{i + 1}</div>
          <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 52, color: 'white'}}>{t}</div></div>; })}
    </div><Fonte texto={v.fonte} /></AbsoluteFill>;
};

export const Cartoes: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const itens = v.itens as string[][];
  const passo = (dur - 20) / itens.length;
  const atual = Math.min(itens.length - 1, Math.floor(Math.max(0, f - 6) / passo));
  const paleta = ['#38bdf8', '#f59e0b', '#34d399', '#a78bfa', '#fb7185'];
  return <AbsoluteFill><Fundo tom={tom} />
    {itens.map(([n, d, q], i) => {
      const rel = i - atual;
      const s = interpolate(f, [6 + i * passo, 16 + i * passo], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      if (s <= 0) return null;
      return <div key={i} style={{position: 'absolute', left: W / 2 - 520 + rel * 70, top: 230 + rel * 26, width: 1040, height: 560, borderRadius: 34, background: '#0f172a', border: `4px solid ${paleta[i % 5]}`,
        boxShadow: '0 40px 100px rgba(0,0,0,.6)', opacity: rel < 0 ? 0.25 : 1, transform: `scale(${(rel < 0 ? 0.9 : 1) * (0.7 + 0.3 * s)}) rotate(${rel < 0 ? -4 : 0}deg)`, padding: 60, zIndex: 10 + i}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 96, color: paleta[i % 5]}}>{n}</div>
        <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 60, color: 'white', marginTop: 30, lineHeight: 1.15}}>{d}</div>
        <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 38, color: '#94a3b8', position: 'absolute', bottom: 50}}>{q}</div>
      </div>;
    })}
  </AbsoluteFill>;
};

export const Camadas: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const itens = [...v.itens].reverse() as string[][]; // de baixo para cima
  const paleta = ['#a78bfa', '#38bdf8', '#34d399', '#f59e0b', '#fb7185', '#fde047'];
  const passo = Math.min(22, (dur * 0.6) / itens.length);
  return <AbsoluteFill><Fundo tom={tom} /><Cab v={v} tom={tom} />
    {itens.map(([n, d], i) => { const s = useMola(6 + i * passo, {damping: 14, stiffness: 120});
      const y = 960 - i * 118;
      return <div key={i} style={{position: 'absolute', left: 200 + i * 40, right: 200 + i * 40, top: y - 100, height: 100, borderRadius: 18, background: `${paleta[i]}22`, border: `3px solid ${paleta[i]}`,
        transform: `perspective(1400px) rotateX(18deg) translateY(${(1 - s) * -400}px)`, opacity: s, display: 'flex', alignItems: 'center', gap: 30, padding: '0 34px'}}>
        <span style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 38, color: paleta[i], width: 400, whiteSpace: 'nowrap'}}>{n}</span>
        <span style={{fontFamily: FONTE, fontWeight: 600, fontSize: 28, color: 'white', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{d}</span></div>; })}
  </AbsoluteFill>;
};

export const LinhaTempo: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const ev = v.eventos as string[][];
  const p = interpolate(f, [4, Math.min(dur * 0.8, 40 + ev.length * 30)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const x0 = 160, x1 = W - 160;
  return <AbsoluteFill><Fundo tom={tom} /><Cab v={v} tom={tom} />
    <div style={{position: 'absolute', left: x0, top: 590, width: (x1 - x0) * p, height: 6, background: cor(tom), boxShadow: `0 0 20px ${cor(tom)}`}} />
    {ev.map(([a, t], i) => { const pos = (i + 0.5) / ev.length; const on = p >= pos - 0.02; const s = interpolate(p, [pos - 0.02, pos + 0.08], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      const x = x0 + (x1 - x0) * pos; const cima = i % 2 === 0;
      return <div key={i} style={{position: 'absolute', left: x - 180, width: 360, top: cima ? 300 : 630, textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * (cima ? -40 : 40)}px)`}}>
        {cima ? null : <div style={{height: 0}} />}
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, color: cor(tom), order: cima ? 0 : 1}}>{a}</div>
        <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 30, color: 'white', lineHeight: 1.25}}>{t}</div>
        <div style={{position: 'absolute', left: 168, top: cima ? 278 : -52, width: 24, height: 24, borderRadius: 99, background: on ? 'white' : '#334155', border: `5px solid ${cor(tom)}`}} />
      </div>; })}
  </AbsoluteFill>;
};

export const Foto: React.FC<{v: any; tom: string; temImagem: boolean}> = ({v, tom, temImagem}) => {
  const f = useCurrentFrame();
  const s = useMola(10);
  if (!temImagem) return null;
  return <AbsoluteFill>
    <Img src={staticFile(`img/${v.chave}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.12 - f * 0.0007}) translate(${f * 0.2 - 20}px, ${-f * 0.08}px)`}} />
    <AbsoluteFill style={{background: 'linear-gradient(transparent 55%, rgba(0,0,0,0.75))'}} />
    {v.legenda ? <div style={{position: 'absolute', left: 90, bottom: 240, fontFamily: DISPLAY, fontWeight: 900, fontSize: 70, color: 'white', opacity: s, transform: `translateY(${(1 - s) * 30}px)`, textShadow: '0 6px 30px #000'}}>{v.legenda}</div> : null}
  </AbsoluteFill>;
};
