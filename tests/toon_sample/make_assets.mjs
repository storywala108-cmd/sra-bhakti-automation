// Toon-style sample (owner's reference 2026-12-16): own story (Dhruv Tara), 9:16. Makes images + one voice file.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { env, httpJson, tts, log } from '../../scripts/lib.js';

const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), process.env.OUT || 'out');
fs.mkdirSync(dir, { recursive: true });
export const STYLE = '2D animated feature film still, cel-shaded cartoon, clean confident outlines, flat painterly shading, ' +
  'dramatic cinematic lighting, strong golden rim light, deep navy blue and black shadows, warm gold and crimson accents, ' +
  'ancient India, vertical composition, subject in the upper two thirds, lower third fading into dark empty shadow, ' +
  'no text, no letters, no watermark';
const { scenes } = await import(`./${process.env.STORY || 'story1'}.mjs`);

const size = process.env.SIZE || '768x1344';
const [w, h] = size.split('x');
for (const [i, s] of scenes.entries()) {
  const f = path.join(dir, `s${i}.jpg`);
  if (fs.existsSync(f)) continue;
  if (s.img) { fs.copyFileSync(path.join(dir, '..', 'out', `s${s.img.split(':')[1]}.jpg`), f); continue; }
  const fd = new FormData();
  fd.append('prompt', `${s.prompt}. ${STYLE}`); fd.append('width', w); fd.append('height', h);
  try {
    const d = await httpJson(`https://api.cloudflare.com/client/v4/accounts/${env.CF_ACCOUNT_ID}/ai/run/@cf/black-forest-labs/flux-2-klein-4b`,
      { method: 'POST', headers: { authorization: `Bearer ${env.CF_API_TOKEN}` }, body: fd }, { tries: 2, timeoutMs: 180000 });
    fs.writeFileSync(f, Buffer.from(d.result.image, 'base64')); log('image', i, 'ok');
  } catch (e) { log('image', i, 'FAILED', e.message.slice(0, 200)); }
}
fs.writeFileSync(path.join(dir, 'scenes.json'), JSON.stringify(scenes, null, 1));
const wav = path.join(dir, 'voice.wav');
if (!fs.existsSync(wav)) {
  try { const r = await tts(scenes.map(s => s.text).join('\n\n'), wav, { voice: 'Charon' }); log('voice', r.model, r.seconds.toFixed(1), 's'); }
  catch (e) { log('voice FAILED', e.message.slice(0, 200)); }
}
