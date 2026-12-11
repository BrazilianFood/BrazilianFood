// Registro das composições. "Capitulo" recebe o roteiro já cronometrado (props JSON gerado pelo
// agente motion_designer) e calcula a própria duração a partir dele.
import React from 'react';
import {Composition} from 'remotion';
import {Capitulo, PropsCap} from './Capitulo';

const vazio: PropsCap = {beats: [{tipo: 'titulo', v: {titulo: 'A Corrida da Nuvem', sub: 'prévia'}, ini: 0, dur: 90, trans: 'corte'}], palavras: [], cap: {num: '00', titulo: 'Prévia', cor: 'ciano'}, prog0: 0, prog1: 1, marcos: [], total: 90};

export const Raiz: React.FC = () => <>
  <Composition id="Capitulo" component={Capitulo as any} fps={30} width={1920} height={1080} durationInFrames={90} defaultProps={vazio as any}
    calculateMetadata={async ({props}: any) => ({durationInFrames: Math.max(1, props.total)})} />
</>;
