// Revisor visual: desenha um quadro no meio de cada trecho de um capítulo (ou quadros pedidos),
// reaproveitando um único navegador. Uso: node quadros.mjs <props.json> <pasta_saida> [escala] [frac]
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'fs';
const [props, saida, escala = '0.5', frac = '0.6'] = process.argv.slice(2);
const p = JSON.parse(fs.readFileSync(props, 'utf8'));
fs.mkdirSync(saida, {recursive: true});
const browser = await openBrowser('chrome', {browserExecutable: '/usr/bin/google-chrome'});
const comp = await selectComposition({serveUrl: '/tmp/bundle2', id: 'Capitulo', inputProps: p, puppeteerInstance: browser});
let k = 0;
for (const b of p.beats) {
  const frame = Math.min(comp.durationInFrames - 1, b.ini + Math.round(b.dur * parseFloat(frac)));
  await renderStill({composition: comp, serveUrl: '/tmp/bundle2', inputProps: p, frame, output: `${saida}/${String(k).padStart(2, '0')}_${b.tipo}.jpg`,
    imageFormat: 'jpeg', jpegQuality: 80, scale: parseFloat(escala), puppeteerInstance: browser});
  k++;
}
await browser.close({silent: true});
console.log('ok', k);
