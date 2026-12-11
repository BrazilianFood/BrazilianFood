// Reconstituições animadas: terminal, navegador antigo, documento, conversa com IA, trio de conceitos,
// CPU x GPU, feed que aprende, links (PageRank), pacotes e tipos de rede (Baran).
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, random} from 'remotion';
import {Fundo, useMola, FONTE, DISPLAY, MONO, SERIFA, cor, Rotulo, W, H} from '../tema';

export const Terminal: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const linhas: string[] = v.linhas;
  const porLinha = Math.max(14, Math.min(40, (dur * 0.75) / linhas.length));
  const s = useMola(0);
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
    <Fundo tom={tom} />
    <div style={{width: 1300, height: 680, background: '#050805', borderRadius: 26, border: '14px solid #2b2f36', boxShadow: `0 0 120px ${cor(tom)}33, inset 0 0 120px rgba(51,255,102,0.08)`,
      transform: `perspective(1400px) rotateX(${(1 - s) * 18}deg) scale(${0.85 + 0.15 * s})`, padding: 50, overflow: 'hidden', position: 'relative'}}>
      {linhas.map((l, i) => {
        const ini = i * porLinha;
        const n = Math.floor(interpolate(f, [ini, ini + porLinha * 0.6], [0, l.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
        if (f < ini) return null;
        const alerta = l.startsWith('***');
        return <div key={i} style={{fontFamily: MONO, fontSize: 52, color: alerta ? '#ff5555' : '#33ff66', textShadow: `0 0 12px ${alerta ? '#ff5555' : '#33ff66'}`, marginBottom: 18,
          opacity: alerta && f % 16 < 8 ? 0.4 : 1}}>{l.slice(0, n)}{n < l.length || (i === linhas.length - 1 && f % 30 < 15) ? '█' : ''}</div>;
      })}
      <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0 2px, transparent 2px 5px)'}} />
    </div>
    {v.local ? <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 34, color: '#94a3b8', marginTop: 28}}>{v.local}</div> : null}
  </AbsoluteFill>;
};

export const Navegador: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const s = useMola(0);
  const url = v.url as string;
  const n = Math.floor(interpolate(f, [8, 8 + url.length * 2], [0, url.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const carregado = f > 12 + url.length * 2;
  const sTexto = useMola(14 + url.length * 2);
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
    <Fundo tom={tom} />
    <div style={{width: 1400, height: 760, background: '#c9c9c9', borderRadius: 6, border: '3px solid #777', boxShadow: '0 40px 100px rgba(0,0,0,.6)', transform: `scale(${0.8 + 0.2 * s}) rotate(${(1 - s) * -3}deg)`, overflow: 'hidden'}}>
      <div style={{height: 54, background: 'linear-gradient(#2c4fa8,#1a3378)', color: 'white', fontFamily: FONTE, fontWeight: 700, fontSize: 26, display: 'flex', alignItems: 'center', paddingLeft: 20}}>{v.titulo}</div>
      <div style={{height: 64, display: 'flex', alignItems: 'center', gap: 14, padding: '0 18px', borderBottom: '2px solid #888'}}>
        <span style={{fontFamily: FONTE, fontSize: 24, color: '#333'}}>Endereço:</span>
        <div style={{flex: 1, background: 'white', border: '2px inset #999', fontFamily: MONO, fontSize: 28, padding: '6px 10px'}}>http://{url.slice(0, n)}{n < url.length ? '|' : ''}</div>
      </div>
      <div style={{padding: 50, background: carregado ? '#fff' : '#ddd', height: '100%'}}>
        {carregado ? <>
          <div style={{fontFamily: '"Times New Roman", serif', fontSize: 64, fontWeight: 700, color: '#000', marginBottom: 26, opacity: sTexto}}>{v.titulo}</div>
          <div style={{fontFamily: '"Times New Roman", serif', fontSize: 40, color: '#111', lineHeight: 1.4}}>{v.texto}</div>
          <div style={{fontFamily: '"Times New Roman", serif', fontSize: 36, color: '#0000ee', textDecoration: 'underline', marginTop: 30}}>Saiba mais</div>
        </> : <div style={{fontFamily: FONTE, fontSize: 30, color: '#555'}}>Conectando…</div>}
      </div>
    </div>
  </AbsoluteFill>;
};

export const Documento: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const s = useMola(0, {damping: 16, stiffness: 90});
  const nota = interpolate(f, [30, 60], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
    <Fundo tom={tom} />
    <div style={{width: 1000, height: 860, background: '#f4f1e8', boxShadow: '0 40px 120px rgba(0,0,0,.7)', padding: '80px 90px', position: 'relative',
      transform: `perspective(1600px) rotateY(${(1 - s) * 40}deg) rotate(${-2 + (1 - s) * -10}deg) translateY(${(1 - s) * 200}px)`}}>
      <div style={{fontFamily: SERIFA, fontSize: 30, color: '#555'}}>{v.autor}</div>
      <div style={{fontFamily: SERIFA, fontWeight: 700, fontSize: 64, color: '#111', marginTop: 30, lineHeight: 1.1}}>{v.titulo}</div>
      {[...Array(9)].map((_, i) => <div key={i} style={{height: 16, background: '#c9c3b2', marginTop: i === 0 ? 50 : 26, width: `${70 + random('l' + i) * 28}%`, opacity: interpolate(f, [6 + i * 2, 14 + i * 2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}} />)}
      {v.nota ? <div style={{position: 'absolute', right: 40, top: 40, fontFamily: '"Comic Neue", "Segoe Print", cursive', fontSize: 52, color: '#1d4ed8', transform: `rotate(-8deg) scale(${nota})`, opacity: nota,
        border: '4px solid #1d4ed8', borderRadius: 14, padding: '6px 18px'}}>{v.nota}</div> : null}
    </div>
  </AbsoluteFill>;
};

export const Chat: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const p = v.pergunta as string, r = v.resposta as string;
  const np = Math.floor(interpolate(f, [6, 6 + p.length * 1.2], [0, p.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const t0 = 20 + p.length * 1.2;
  const nr = Math.floor(interpolate(f, [t0, t0 + r.length * 0.8], [0, r.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
    <Fundo tom={tom} />
    <div style={{width: 1300, display: 'flex', flexDirection: 'column', gap: 30}}>
      <div style={{alignSelf: 'flex-end', maxWidth: 900, background: cor(tom), color: '#0b1020', fontFamily: FONTE, fontWeight: 700, fontSize: 46, padding: '22px 30px', borderRadius: '28px 28px 6px 28px'}}>{p.slice(0, np)}</div>
      {f > t0 ? <div style={{alignSelf: 'flex-start', maxWidth: 1100, background: '#1e293b', color: 'white', fontFamily: FONTE, fontSize: 42, lineHeight: 1.4, padding: '22px 30px', borderRadius: '28px 28px 28px 6px', border: '1px solid #334155'}}>
        {r.slice(0, nr)}{nr < r.length ? '▍' : ''}</div> : null}
    </div>
    <div style={{position: 'absolute', bottom: 210, fontFamily: FONTE, fontSize: 28, color: '#94a3b8'}}>{v.data} · reconstituição ilustrativa</div>
  </AbsoluteFill>;
};

export const Trio: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  return <AbsoluteFill style={{flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 60}}>
    <Fundo tom={tom} />
    {v.itens.map(([t, d]: string[], i: number) => {
      const s = useMola(i * 10);
      return <div key={i} style={{width: 460, height: 460, borderRadius: 40, background: 'rgba(15,23,42,0.9)', border: `3px solid ${cor(tom)}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
        transform: `translateY(${(1 - s) * 300}px) rotate(${(1 - s) * (i - 1) * 10}deg)`, opacity: s, boxShadow: `0 0 60px ${cor(tom)}33`}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 130, color: cor(tom)}}>{t}</div>
        <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 38, color: 'white', textAlign: 'center', padding: '0 30px'}}>{d}</div>
      </div>;
    })}
  </AbsoluteFill>;
};

export const Chip: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const grade = (n: number, lado: number, c: string, rapido: boolean) => {
    const k = Math.ceil(Math.sqrt(n));
    return <div style={{display: 'grid', gridTemplateColumns: `repeat(${k}, 1fr)`, gap: lado > 60 ? 14 : 3, width: 560, height: 560}}>
      {[...Array(n)].map((_, i) => {
        const on = rapido ? (f + i * 7) % 20 < 10 : Math.floor(f / 6) % n === i;
        return <div key={i} style={{background: on ? c : '#1e293b', borderRadius: lado > 60 ? 12 : 2, boxShadow: on ? `0 0 ${lado > 60 ? 30 : 6}px ${c}` : 'none'}} />;
      })}
    </div>;
  };
  return <AbsoluteFill style={{flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 160}}>
    <Fundo tom={tom} />
    {[['CPU', v.cpu, '#38bdf8', false, 'poucos núcleos, muito rápidos'], ['GPU', v.gpu, cor(tom), true, 'milhares de núcleos simples']].map(([n, q, c, r, d]: any, i) => {
      const s = useMola(i * 12);
      return <div key={i} style={{textAlign: 'center', opacity: s, transform: `scale(${0.7 + 0.3 * s})`}}>
        <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 90, color: c, marginBottom: 20}}>{n}</div>
        {grade(q, i === 0 ? 120 : 20, c, r)}
        <div style={{fontFamily: FONTE, fontSize: 36, color: 'white', marginTop: 20}}>{d}</div>
      </div>;
    })}
  </AbsoluteFill>;
};

export const Feed: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const itens: string[] = v.itens;
  const passo = Math.max(18, (dur - 20) / itens.length);
  const idx = Math.min(itens.length - 1, Math.floor(f / passo));
  const desl = interpolate(f % passo, [passo - 8, passo], [0, 1], {extrapolateLeft: 'clamp'});
  const contagem: Record<string, number> = {};
  itens.slice(0, idx + 1).forEach((x) => (contagem[x] = (contagem[x] || 0) + 1));
  return <AbsoluteFill style={{flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 120}}>
    <Fundo tom={tom} />
    <div style={{width: 440, height: 800, borderRadius: 60, border: '12px solid #111827', background: '#000', overflow: 'hidden', position: 'relative', boxShadow: '0 40px 120px rgba(0,0,0,.6)'}}>
      {[idx, idx + 1].map((k, j) => k < itens.length ? <div key={k} style={{position: 'absolute', inset: 0, transform: `translateY(${(j - desl) * 100}%)`,
        background: `linear-gradient(160deg, ${['#7c3aed', '#0ea5e9', '#f97316', '#10b981'][itens[k].length % 4]}, #111)`, display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontFamily: FONTE, fontWeight: 800, fontSize: 40, color: 'white', textAlign: 'center', padding: 30}}>{itens[k]}</div> : null)}
    </div>
    <div style={{width: 620}}>
      <Rotulo texto={v.titulo} c={cor(tom)} />
      {Object.entries(contagem).sort((a, b) => b[1] - a[1]).map(([k, n]) => <div key={k} style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 26}}>
        <div style={{width: n * 120, height: 40, background: cor(tom), borderRadius: 8, transition: 'none'}} />
        <span style={{fontFamily: FONTE, fontWeight: 700, fontSize: 34, color: 'white'}}>{k}</span></div>)}
    </div>
  </AbsoluteFill>;
};

export const Links: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const nos = [[960, 520, 70], [520, 300, 30], [1400, 300, 34], [480, 760, 26], [1430, 780, 30], [760, 200, 22], [1180, 860, 22], [300, 520, 18], [1640, 540, 20]];
  const arestas = [[1, 0], [2, 0], [3, 0], [4, 0], [5, 1], [6, 4], [7, 3], [8, 2], [5, 0], [6, 0]];
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <svg width={W} height={H} style={{position: 'absolute'}}>
      {arestas.map(([a, b], i) => {
        const p = interpolate(f, [i * 4, i * 4 + 14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        const [x1, y1] = nos[a], [x2, y2] = nos[b];
        return <line key={i} x1={x1} y1={y1} x2={x1 + (x2 - x1) * p} y2={y1 + (y2 - y1) * p} stroke={cor(tom)} strokeWidth={4} opacity={0.7} />;
      })}
      {nos.map(([x, y, r], i) => {
        const cresce = i === 0 ? interpolate(f, [30, 70], [0.4, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
        return <circle key={i} cx={x} cy={y} r={r * cresce} fill={i === 0 ? cor(tom) : '#1e293b'} stroke="white" strokeWidth={3} />;
      })}
    </svg>
    <div style={{position: 'absolute', left: 0, right: 0, top: 120, textAlign: 'center', fontFamily: DISPLAY, fontWeight: 900, fontSize: 80, color: 'white'}}>{v.titulo}</div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 220, textAlign: 'center', fontFamily: FONTE, fontSize: 36, color: '#cbd5e1'}}>quanto mais páginas importantes apontam para você, mais importante você é</div>
  </AbsoluteFill>;
};

// Pacotes: uma mensagem picada em blocos que viajam por caminhos diferentes
export const Pacotes: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const msg = v.modo === 'protocolo' ? ['TCP', 'IP', 'TCP', 'IP', 'TCP', 'IP'] : ['O', 'L', 'Á', ' ', 'M', 'U', 'N', 'D', 'O'];
  const caminhos = [[[200, 540], [600, 300], [1000, 260], [1400, 400], [1720, 540]], [[200, 540], [620, 540], [1000, 600], [1380, 520], [1720, 540]], [[200, 540], [560, 780], [1000, 820], [1420, 700], [1720, 540]]];
  const pos = (cam: number[][], t: number) => {
    const seg = Math.min(cam.length - 2, Math.floor(t * (cam.length - 1)));
    const u = t * (cam.length - 1) - seg;
    return [cam[seg][0] + (cam[seg + 1][0] - cam[seg][0]) * u, cam[seg][1] + (cam[seg + 1][1] - cam[seg][1]) * u];
  };
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <svg width={W} height={H} style={{position: 'absolute'}}>
      {caminhos.map((c, i) => <polyline key={i} points={c.map((p) => p.join(',')).join(' ')} fill="none" stroke="#334155" strokeWidth={6} strokeDasharray="14 12" />)}
      {caminhos.flat().map(([x, y], i) => <circle key={i} cx={x} cy={y} r={18} fill="#0f172a" stroke={cor(tom)} strokeWidth={4} />)}
    </svg>
    {msg.map((l, i) => {
      const ini = 10 + i * 6;
      const t = interpolate(f, [ini, ini + Math.min(70, dur * 0.5)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      const [x, y] = pos(caminhos[i % 3], t);
      const chegou = t >= 1;
      return <div key={i} style={{position: 'absolute', left: chegou ? 1560 + i * 34 - msg.length * 17 : x - 28, top: chegou ? 140 : y - 28, width: 56, height: 56, borderRadius: 10,
        background: chegou ? cor(tom) : '#fde047', color: '#0b1020', fontFamily: MONO, fontWeight: 900, fontSize: l.length > 1 ? 20 : 34, display: 'flex', alignItems: 'center', justifyContent: 'center',
        boxShadow: '0 0 20px rgba(253,224,71,.6)'}}>{l}</div>;
    })}
    <div style={{position: 'absolute', left: 120, top: 130, fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, color: 'white'}}>{v.modo === 'protocolo' ? 'TCP confere · IP endereça' : 'Comutação de pacotes'}</div>
  </AbsoluteFill>;
};

export const RedeTipos: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const dist = v.etapa === 'distribuida';
  const pts: number[][] = [];
  for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) pts.push([560 + i * 160 + (j % 2) * 40, 300 + j * 150]);
  const centro = [960, 525];
  const destruido = interpolate(f, [50, 60], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const vizinhos: number[][] = [];
  pts.forEach((p, i) => pts.forEach((q, j) => { if (j > i && Math.hypot(p[0] - q[0], p[1] - q[1]) < 200) vizinhos.push([i, j]); }));
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <svg width={W} height={H} style={{position: 'absolute'}}>
      {!dist && pts.map(([x, y], i) => <line key={i} x1={x} y1={y} x2={centro[0]} y2={centro[1]} stroke={destruido > 0.5 ? '#334155' : cor(tom)} strokeWidth={3} opacity={1 - destruido * 0.6} />)}
      {dist && vizinhos.map(([a, b], i) => {
        const morto = (a === 9 || b === 9) && destruido > 0.5;
        return <line key={i} x1={pts[a][0]} y1={pts[a][1]} x2={pts[b][0]} y2={pts[b][1]} stroke={morto ? '#334155' : cor(tom)} strokeWidth={3} opacity={interpolate(f, [i, i + 8], [0, 1], {extrapolateRight: 'clamp'})} />;
      })}
      {pts.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={14} fill={dist && i === 9 && destruido > 0.5 ? '#ef4444' : '#e2e8f0'} />)}
      {!dist && <circle cx={centro[0]} cy={centro[1]} r={40 + destruido * 80} fill={destruido > 0.3 ? '#ef4444' : cor(tom)} opacity={1 - destruido * 0.5} />}
    </svg>
    <div style={{position: 'absolute', left: 120, top: 130, fontFamily: DISPLAY, fontWeight: 900, fontSize: 70, color: 'white'}}>{dist ? 'Rede distribuída' : 'Rede centralizada'}</div>
    <div style={{position: 'absolute', left: 120, top: 220, fontFamily: FONTE, fontSize: 38, color: '#cbd5e1'}}>{dist ? 'um ponto cai, a mensagem dá a volta' : 'um ponto cai, tudo para'}</div>
  </AbsoluteFill>;
};
