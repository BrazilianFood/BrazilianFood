// Globo 3D (projeção ortográfica) desenhado em canvas: voo de câmera, países em destaque,
// pinos com rótulo, arcos animados e "luzes" de cidades. Canvas é ~3x mais rápido que SVG aqui.
import React, {useLayoutEffect, useRef} from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing, staticFile, Img} from 'remotion';
import {geoOrthographic, geoPath, geoGraticule10, geoDistance, geoInterpolate, geoCentroid} from 'd3-geo';
import {feature} from 'topojson-client';
import m110 from 'world-atlas/countries-110m.json';
import m50 from 'world-atlas/countries-50m.json';
import {W, H, FONTE, cor, Fonte, useMola} from '../tema';
import {ISO} from '../iso';

const F110: any[] = (feature as any)(m110, (m110 as any).objects.countries).features;
const F50: any[] = (feature as any)(m50, (m50 as any).objects.countries).features;
const CENTROS50 = F50.map((f) => geoCentroid(f));
const CENTROS110 = F110.map((f) => geoCentroid(f));
const porA2 = (a2: string) => ISO[a2.toLowerCase()];

export type Cam = [number, number, number]; // lon, lat, zoom
export const camAlvo = (v: any): Cam => [v.foco?.[0] ?? 0, v.foco?.[1] ?? 20, v.zoom ?? 1];

export const Globo: React.FC<{v: any; dur: number; camIni?: Cam; tom: string}> = ({v, dur, camIni, tom}) => {
  const f = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const alvo = camAlvo(v);
  const ini = camIni || [alvo[0] - 25, alvo[1] - 8, Math.max(0.8, alvo[2] * 0.45)];
  const voo = v.voo ?? 48;
  const t = interpolate(f, [0, voo], [0, 1], {extrapolateRight: 'clamp', easing: Easing.bezier(0.65, 0, 0.35, 1)});
  const dist = geoDistance([ini[0], ini[1]], [alvo[0], alvo[1]]);
  let dLon = alvo[0] - ini[0]; if (dLon > 180) dLon -= 360; if (dLon < -180) dLon += 360;
  const lon = ini[0] + dLon * t, lat = ini[1] + (alvo[1] - ini[1]) * t;
  const subida = Math.sin(Math.PI * t) * Math.min(1, dist / 1.2) * 0.55; // afasta no meio do voo
  let zoom = Math.exp(Math.log(ini[2]) + (Math.log(alvo[2]) - Math.log(ini[2])) * t - subida);
  const resto = Math.max(0, f - voo) / Math.max(1, dur - voo);
  zoom *= 1 + 0.06 * resto; // aproximação lenta depois de chegar
  const girar = v.girar ? f * 0.12 : 0;
  const raio = 420 * zoom;
  const proj = geoOrthographic().translate([W / 2, H / 2 + (zoom < 1.3 ? 30 : 0)]).scale(raio).rotate([-(lon + girar), -lat]).clipAngle(90);
  const centro: [number, number] = [lon + girar, lat];
  const alfaDest = interpolate(f, [voo * 0.6, voo * 0.6 + 14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const destaque: Record<string, string> = {};
  (v.destaque || []).forEach((d: any) => { const [a2, c] = typeof d === 'string' ? [d, v.cor || tom] : d; const id = porA2(a2); if (id) destaque[id] = cor(c, tom); });

  useLayoutEffect(() => {
    const ctx = ref.current!.getContext('2d')!;
    ctx.clearRect(0, 0, W, H);
    const path = geoPath(proj, ctx);
    // atmosfera
    const g = ctx.createRadialGradient(W / 2, H / 2, raio * 0.9, W / 2, H / 2, raio * 1.25);
    g.addColorStop(0, tom + '55'); g.addColorStop(1, 'transparent');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(proj.translate()[0], proj.translate()[1], raio * 1.25, 0, Math.PI * 2); ctx.fill();
    // oceano
    const o = ctx.createRadialGradient(W / 2 - raio * 0.3, H / 2 - raio * 0.3, raio * 0.1, W / 2, H / 2, raio);
    o.addColorStop(0, '#13284d'); o.addColorStop(1, '#060d1c');
    ctx.beginPath(); path({type: 'Sphere'} as any); ctx.fillStyle = o; ctx.fill();
    ctx.beginPath(); path(geoGraticule10()); ctx.strokeStyle = 'rgba(80,120,190,0.18)'; ctx.lineWidth = 1; ctx.stroke();
    // terra (culling por distância angular do centro)
    const usa50 = zoom > 2.2;
    const feats = usa50 ? F50 : F110, centros = usa50 ? CENTROS50 : CENTROS110;
    for (let i = 0; i < feats.length; i++) {
      if (geoDistance(centros[i], centro) > (feats[i].id === '643' || feats[i].id === '840' || feats[i].id === '124' ? 2.6 : 1.9)) continue;
      ctx.beginPath(); path(feats[i]);
      const c = destaque[feats[i].id];
      ctx.fillStyle = c ? c : '#1e2c48'; ctx.globalAlpha = c ? 0.35 + 0.55 * alfaDest : 1; ctx.fill(); ctx.globalAlpha = 1;
      ctx.strokeStyle = c ? c : 'rgba(110,140,200,0.35)'; ctx.lineWidth = c ? 2.2 : 0.8; ctx.stroke();
    }
    // borda do planeta
    ctx.beginPath(); path({type: 'Sphere'} as any); ctx.strokeStyle = tom + '88'; ctx.lineWidth = 2; ctx.stroke();
    // arcos
    (v.arcos || []).forEach((a: number[], k: number) => {
      const ini0 = voo * 0.7 + k * 10;
      const p = interpolate(f, [ini0, ini0 + 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      if (p <= 0) return;
      const it = geoInterpolate([a[0], a[1]], [a[2], a[3]]);
      ctx.beginPath(); let primeiro = true;
      for (let s = 0; s <= 60 * p; s++) {
        const pt = it(s / 60); if (geoDistance(pt, centro) > Math.PI / 2) { primeiro = true; continue; }
        const xy = proj(pt)!; const elev = Math.sin(Math.PI * s / 60) * 0.08 * raio;
        const dx = xy[0] - W / 2, dy = xy[1] - H / 2, n = Math.hypot(dx, dy) || 1;
        const X = xy[0] + dx / n * elev, Y = xy[1] + dy / n * elev;
        if (primeiro) { ctx.moveTo(X, Y); primeiro = false; } else ctx.lineTo(X, Y);
      }
      ctx.strokeStyle = '#fde047'; ctx.lineWidth = 4; ctx.shadowColor = '#fde047'; ctx.shadowBlur = 18; ctx.stroke(); ctx.shadowBlur = 0;
    });
  });

  // pinos e rótulos em HTML (texto nítido)
  const pinos = (v.pinos || []).map((p: any, k: number) => {
    const [nome, lo, la] = p;
    if (geoDistance([lo, la], centro) > Math.PI / 2 - 0.05) return null;
    const xy = proj([lo, la]); if (!xy) return null;
    const a = interpolate(f, [voo * 0.75 + k * 5, voo * 0.75 + k * 5 + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const pulso = ((f + k * 7) % 40) / 40;
    const esquerda = xy[0] > W - 420;
    return <div key={k} style={{position: 'absolute', left: xy[0], top: xy[1], opacity: a}}>
      <div style={{position: 'absolute', left: -9, top: -9, width: 18, height: 18, borderRadius: 9, background: '#fde047', boxShadow: '0 0 18px #fde047'}} />
      <div style={{position: 'absolute', left: -9 - 26 * pulso, top: -9 - 26 * pulso, width: 18 + 52 * pulso, height: 18 + 52 * pulso, borderRadius: 99, border: '3px solid #fde047', opacity: 1 - pulso}} />
      <div style={{position: 'absolute', [esquerda ? 'right' : 'left']: 22, top: -22, whiteSpace: 'nowrap', fontFamily: FONTE, fontWeight: 800, fontSize: 30, color: 'white',
        background: 'rgba(6,10,20,0.78)', padding: '4px 14px', borderRadius: 10, border: '1px solid rgba(253,224,71,0.6)', transform: `translateY(${(1 - a) * 14}px)`}}>{nome}</div>
    </div>;
  });
  const sTit = useMola(6);
  return (
    <AbsoluteFill>
      <canvas ref={ref} width={W} height={H} style={{position: 'absolute', inset: 0}} />
      {pinos}
      {v.titulo ? <div style={{position: 'absolute', left: 90, top: 120, fontFamily: FONTE, fontWeight: 900, fontSize: 64, color: 'white', opacity: sTit, transform: `translateX(${(1 - sTit) * -50}px)`, textShadow: '0 6px 30px #000'}}>{v.titulo}</div> : null}
      {v.foto ? <FotoInset chave={v.foto} legenda={v.foto_legenda} /> : null}
      <Fonte texto={v.fonte} />
    </AbsoluteFill>
  );
};

// cartão-foto que entra no canto quando o globo chega ao lugar
export const FotoInset: React.FC<{chave: string; legenda?: string}> = ({chave, legenda}) => {
  const s = useMola(40, {damping: 14, mass: 0.8, stiffness: 120});
  const f = useCurrentFrame();
  return <div style={{position: 'absolute', right: 80, bottom: 190, width: 620, height: 400, borderRadius: 18, overflow: 'hidden', border: '4px solid white',
    boxShadow: '0 30px 80px rgba(0,0,0,0.6)', transform: `translateY(${(1 - s) * 500}px) rotate(${(1 - s) * 8 + 2}deg)`}}>
    <Img src={staticFile(`img/${chave}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.05 + f * 0.0008})`}} />
    {legenda ? <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, padding: '10px 16px', background: 'linear-gradient(transparent, rgba(0,0,0,0.8))', fontFamily: FONTE, fontWeight: 700, fontSize: 24, color: 'white'}}>{legenda}</div> : null}
  </div>;
};
