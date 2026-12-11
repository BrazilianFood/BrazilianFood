// Cenas tipográficas: frase de impacto, ano, pessoa, título, capítulo, mosaico de nomes, créditos.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, staticFile, Img, spring, useVideoConfig} from 'remotion';
import {Fundo, Cinetico, useMola, FONTE, DISPLAY, cor, Bandeira, useTremor, Rotulo, W, H} from '../tema';

const FotoFundo: React.FC<{chave?: string; escuro?: number}> = ({chave, escuro = 0.62}) => {
  const f = useCurrentFrame();
  if (!chave) return null;
  return <AbsoluteFill style={{zIndex: -1}}>
    <Img src={staticFile(`img/${chave}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.08 + f * 0.0009}) translateX(${-f * 0.15}px)`, filter: 'saturate(0.85)'}} />
    <AbsoluteFill style={{background: `linear-gradient(90deg, rgba(7,11,20,${escuro + 0.25}) 0%, rgba(7,11,20,${escuro}) 55%, rgba(7,11,20,${escuro - 0.2}) 100%)`}} />
  </AbsoluteFill>;
};

export const Frase: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const gigante = v.estilo === 'gigante';
  const tam = gigante ? 380 : v.texto.length > 40 ? 96 : v.texto.length > 22 ? 124 : 160;
  const tremor = useTremor(gigante ? 6 : 999, 26, 12);
  if (v.estilo === 'dicionario') {
    const s = useMola(4);
    return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <Fundo tom={tom} />
      <div style={{fontFamily: '"Noto Serif", serif', fontSize: 210, color: 'white', fontStyle: 'italic', opacity: s, transform: `scale(${0.8 + 0.2 * s})`}}>{v.texto}</div>
      <div style={{fontFamily: FONTE, fontSize: 40, color: cor(tom), marginTop: 20, opacity: useMola(14)}}>{v.sub}</div>
      <div style={{width: 700 * useMola(10), height: 4, background: cor(tom), marginTop: 30}} />
    </AbsoluteFill>;
  }
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: tremor}}>
    <Fundo tom={tom} intensidade={1.3} />
    <FotoFundo chave={v.foto} escuro={0.72} />
    <div style={{transform: `scale(${1 + f * 0.0008})`}}>
      <Cinetico texto={v.texto} tam={tam} destaque={v.destaque} c={cor(tom)} passo={gigante ? 6 : 3} />
    </div>
  </AbsoluteFill>;
};

export const Ano: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 9, mass: 0.9, stiffness: 120}});
  const tremor = useTremor(5, 30, 12);
  const digitos = String(v.ano).split('');
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: tremor}}>
    <Fundo tom={tom} intensidade={1.4} />
    <FotoFundo chave={v.foto} escuro={0.7} />
    <div style={{display: 'flex', gap: 10}}>
      {digitos.map((d, i) => {
        const si = spring({frame: f - i * 3, fps, config: {damping: 10, stiffness: 150}});
        return <span key={i} style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 330, color: 'white', lineHeight: 1, transform: `translateY(${(1 - si) * -260}px)`, opacity: si,
          textShadow: `0 0 60px ${cor(tom)}aa`}}>{d}</span>;
      })}
    </div>
    <div style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 10, opacity: useMola(14), transform: `translateY(${(1 - useMola(14)) * 30}px)`}}>
      <Bandeira a2={v.a2} h={44} />
      <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 50, color: cor(tom)}}>{v.local}</span>
    </div>
    {v.data ? <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 40, color: '#cbd5e1', marginTop: 12, opacity: useMola(22)}}>{v.data}</div> : null}
    <div style={{position: 'absolute', left: 0, right: 0, top: H / 2 - 4, height: 8, background: cor(tom), transform: `scaleX(${interpolate(f, [0, 12], [0, 1.2], {extrapolateRight: 'clamp'})})`, opacity: interpolate(f, [0, 14, 22], [0.8, 0.5, 0], {extrapolateRight: 'clamp'}), mixBlendMode: 'screen'}} />
  </AbsoluteFill>;
};

const iniciais = (n: string) => n.replace(/ e .*/, '').split(' ').filter(Boolean).map((p) => p[0]).slice(0, 2).join('').toUpperCase();

export const Pessoa: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const c = cor(tom);
  const s1 = useMola(0), s2 = useMola(6), s3 = useMola(12), s4 = useMola(18);
  const giro = f * 1.4;
  const nome = v.nome as string;
  const tam = nome.length > 30 ? 92 : nome.length > 18 ? 118 : 150;
  const rot = v.rotulo || (/\d{4}\s*[–-]\s*\d{4}/.test(String(v.ano || '')) ? 'Quem foi' : 'Personagem');
  if (v.layout === 'centro') {
    const letras = nome.split('');
    return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <Fundo tom={tom} intensidade={1.2} />
      <FotoFundo chave={v.foto} escuro={0.74} />
      <div style={{position: 'absolute', top: 150, width: 170, height: 170, borderRadius: 999, border: `4px solid ${c}`, background: `radial-gradient(circle at 35% 30%, ${c}55, #0b1326)`,
        display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, color: 'white', transform: `scale(${s1}) rotate(${(1 - s1) * -90}deg)`}}>{iniciais(nome)}</div>
      <div style={{position: 'absolute', top: 360, left: 110, right: 110, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: Math.min(170, 2600 / Math.max(8, nome.length)), color: 'white', letterSpacing: -2, textAlign: 'center', lineHeight: 1}}>
        {letras.map((l, i) => { const k = interpolate(f, [4 + i * 1.2, 12 + i * 1.2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return <span key={i} style={{display: 'inline-block', opacity: k, transform: `translateY(${(1 - k) * 60}px) scale(${0.6 + 0.4 * k})`, filter: `blur(${(1 - k) * 10}px)`, whiteSpace: 'pre'}}>{l}</span>; })}
      </div>
      <div style={{width: 600 * s3, height: 6, background: c, borderRadius: 3, margin: '30px 0'}} />
      <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 46, color: '#e2e8f0', opacity: s3, textAlign: 'center', maxWidth: 1500}}>{v.papel}</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, marginTop: 26, opacity: s4}}>
        <Bandeira a2={v.a2} h={40} /><span style={{fontFamily: FONTE, fontWeight: 700, fontSize: 36, color: c}}>{v.local}</span>
        {v.ano ? <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 36, color: '#0b1020', background: c, padding: '2px 16px', borderRadius: 10}}>{v.ano}</span> : null}
      </div>
      </div>
    </AbsoluteFill>;
  }
  if (v.layout === 'ficha') {
    return <AbsoluteFill>
      <Fundo tom={tom} />
      <FotoFundo chave={v.foto} escuro={0.6} />
      <div style={{position: 'absolute', left: 360, top: 170, width: 1200, height: 640, background: '#f1ead8', borderRadius: 10, boxShadow: '0 50px 120px rgba(0,0,0,.7)',
        transform: `perspective(1600px) rotateX(${(1 - s1) * 50}deg) rotate(${-2 + (1 - s1) * 8}deg) translateY(${(1 - s1) * 300}px)`, padding: '50px 70px', color: '#1f2937'}}>
        <div style={{position: 'absolute', top: -38, left: 60, width: 300, height: 44, background: '#e6dcc2', borderRadius: '10px 10px 0 0'}} />
        <div style={{fontFamily: 'DejaVu Sans Mono', fontSize: 26, letterSpacing: 4, color: '#6b7280'}}>FICHA · {rot.toUpperCase()}</div>
        <div style={{display: 'flex', gap: 50, marginTop: 34, alignItems: 'center'}}>
          <div style={{width: 210, height: 250, border: '3px dashed #9ca3af', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontWeight: 900, fontSize: 90, color: c, background: '#e9e1cb'}}>{iniciais(nome)}</div>
          <div style={{flex: 1}}>
            <div style={{fontFamily: 'Noto Serif', fontWeight: 700, fontSize: nome.length > 22 ? 64 : 84, lineHeight: 1.05, color: '#111827'}}>{nome.slice(0, Math.ceil(nome.length * interpolate(f, [8, 8 + nome.length * 1.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})))}</div>
            <div style={{fontFamily: 'Noto Serif', fontSize: 38, marginTop: 20, color: '#374151', opacity: s3}}>{v.papel}</div>
            <div style={{fontFamily: 'DejaVu Sans Mono', fontSize: 30, marginTop: 26, color: '#4b5563', opacity: s4, display: 'flex', alignItems: 'center', gap: 14}}><Bandeira a2={v.a2} h={32} />{v.local}</div>
          </div>
        </div>
        {v.ano ? <div style={{position: 'absolute', right: 70, bottom: 60, border: `5px solid ${c}`, color: c, fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, padding: '4px 26px', borderRadius: 12,
          transform: `rotate(-8deg) scale(${interpolate(f, [26, 32], [2.2, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})})`, opacity: interpolate(f, [26, 30], [0, 0.9], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>{v.ano}</div> : null}
      </div>
    </AbsoluteFill>;
  }
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <FotoFundo chave={v.foto} />
    {/* faixa diagonal */}
    <div style={{position: 'absolute', left: -200, top: 640, width: 2600, height: 150, background: c, opacity: 0.12, transform: `rotate(-6deg) translateX(${(1 - s1) * -600}px)`}} />
    {/* monograma (sem foto: política de imagens) */}
    <div style={{position: 'absolute', left: 140, top: 240, width: 380, height: 380, transform: `scale(${s1})`}}>
      <svg width={380} height={380} style={{position: 'absolute'}}>
        <circle cx={190} cy={190} r={176} fill="none" stroke={c} strokeWidth={6} strokeDasharray="40 18" transform={`rotate(${giro} 190 190)`} />
      </svg>
      <div style={{position: 'absolute', inset: 34, borderRadius: 999, background: `radial-gradient(circle at 35% 30%, ${c}55, #0b1326)`, border: `3px solid ${c}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontFamily: DISPLAY, fontWeight: 900, fontSize: 130, color: 'white'}}>{iniciais(nome)}</div>
    </div>
    <div style={{position: 'absolute', left: 600, top: 250, right: 100}}>
      <Rotulo texto={rot} c={c} />
      <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: tam, lineHeight: 1, color: 'white', marginTop: 16, opacity: s2, transform: `translateX(${(1 - s2) * 120}px)`, textShadow: '0 8px 40px rgba(0,0,0,.6)'}}>{nome}</div>
      <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 46, color: '#e2e8f0', marginTop: 24, opacity: s3, transform: `translateX(${(1 - s3) * 80}px)`}}>{v.papel}</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, marginTop: 28, opacity: s4}}>
        <Bandeira a2={v.a2} h={42} />
        <span style={{fontFamily: FONTE, fontWeight: 700, fontSize: 38, color: c}}>{v.local}</span>
        {v.ano ? <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 38, color: '#0b1020', background: c, padding: '2px 16px', borderRadius: 10}}>{v.ano}</span> : null}
      </div>
    </div>
  </AbsoluteFill>;
};

export const Titulo: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const s = useMola(8, {damping: 18, stiffness: 80});
  const letras = (v.titulo as string).split('');
  const {fps} = useVideoConfig();
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
    <Fundo tom={tom} intensidade={1.5} />
    <div style={{display: 'flex'}}>{letras.map((l, i) => {
      const si = spring({frame: f - 6 - i * 2, fps, config: {damping: 14, stiffness: 110}});
      return <span key={i} style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 168, color: 'white', whiteSpace: 'pre', opacity: si, transform: `translateY(${(1 - si) * 80}px)`, filter: `blur(${(1 - si) * 10}px)`}}>{l}</span>;
    })}</div>
    <div style={{width: 900 * s, height: 5, background: cor(tom), margin: '18px 0', boxShadow: `0 0 30px ${cor(tom)}`}} />
    <div style={{fontFamily: FONTE, fontWeight: 500, fontSize: 46, color: '#cbd5e1', opacity: useMola(30)}}>{v.sub}</div>
  </AbsoluteFill>;
};

export const CapituloCard: React.FC<{v: any; tom: string}> = ({v, tom}) => {
  const f = useCurrentFrame();
  const c = cor(tom);
  const s = useMola(0), s2 = useMola(8), s3 = useMola(16);
  return <AbsoluteFill style={{alignItems: 'flex-start', justifyContent: 'center', paddingLeft: 160}}>
    <Fundo tom={tom} intensidade={1.6} />
    <div style={{position: 'absolute', right: -60, top: 60, fontFamily: DISPLAY, fontWeight: 900, fontSize: 900, color: c, opacity: 0.12 * s, lineHeight: 1, transform: `translateX(${(1 - s) * 300}px)`}}>{String(v.num).padStart(2, '0')}</div>
    <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 34, letterSpacing: 10, color: c, opacity: s}}>CAPÍTULO {v.num}</div>
    <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 132, color: 'white', lineHeight: 1.02, maxWidth: 1400, opacity: s2, transform: `translateY(${(1 - s2) * 60}px)`}}>{v.titulo}</div>
    <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: 48, color: '#cbd5e1', marginTop: 24, opacity: s3}}>{v.anos}</div>
    <div style={{position: 'absolute', left: 160, bottom: 220, width: 600 * interpolate(f, [0, 30], [0, 1], {extrapolateRight: 'clamp'}), height: 6, background: c}} />
  </AbsoluteFill>;
};

export const Mosaico: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const nomes: string[] = v.nomes;
  const cols = nomes.length > 16 ? 5 : 4;
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <div style={{position: 'absolute', inset: '150px 90px 200px 90px', display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: 22}}>
      {nomes.map((n, i) => {
        const ini = (i / nomes.length) * Math.min(dur * 0.7, 150);
        const a = interpolate(f, [ini, ini + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        const ativo = f >= ini && f < ini + 26;
        return <div key={i} style={{opacity: 0.25 + 0.75 * a, transform: `scale(${0.85 + 0.15 * a + (ativo ? 0.06 : 0)})`, background: ativo ? cor(tom) : 'rgba(15,23,42,0.85)', border: `2px solid ${cor(tom)}66`,
          borderRadius: 16, display: 'flex', alignItems: 'center', gap: 16, padding: '0 20px', fontFamily: FONTE, fontWeight: 800, fontSize: nomes.length > 16 ? 30 : 36, color: ativo ? '#0b1020' : 'white'}}>
          <div style={{width: 54, height: 54, borderRadius: 99, flexShrink: 0, background: ativo ? '#0b1020' : cor(tom), color: ativo ? cor(tom) : '#0b1020', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 22, fontWeight: 900}}>{iniciais(n)}</div>
          {n}</div>;
      })}
    </div>
  </AbsoluteFill>;
};

export const Creditos: React.FC<{v: any; tom: string; dur: number}> = ({v, tom, dur}) => {
  const f = useCurrentFrame();
  const total = v.blocos.reduce((a: number, [, l]: any) => a + 90 + l.length * 54, 0);
  const y = H - (f / Math.max(1, dur)) * (total + H * 0.9);
  return <AbsoluteFill>
    <Fundo tom={tom} />
    <div style={{position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center'}}>
      {v.blocos.map(([t, l]: any, i: number) => <div key={i} style={{marginBottom: 50}}>
        <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 34, letterSpacing: 6, color: cor(tom), marginBottom: 14}}>{t.toUpperCase()}</div>
        {l.map((x: string, j: number) => <div key={j} style={{fontFamily: FONTE, fontSize: 38, color: 'white', lineHeight: 1.4}}>{x}</div>)}
      </div>)}
    </div>
  </AbsoluteFill>;
};
