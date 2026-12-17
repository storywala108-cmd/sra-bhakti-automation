// Standalone reel (owner OK 2026-12-17): NOT a cut of the long video but the same katha told complete in ~75 s, in the
// owner's 6-part story style, 9-11 vertical cartoon pictures. Goes out as YouTube Short + FB Reel + IG Reel (+ stories).
import { aiJson, log } from './lib.js';
import { NARRATOR, STORY_STYLE, bannedHits } from './script_writer.js';
import { FX } from './long_script.js';

const words = s => String(s).trim().split(/\s+/).filter(Boolean).length;

function check(d) {
  const scenes = (d.scenes || []).map(s => ({
    text: String(s.text || '').trim(),
    prompt: String(s.prompt || '').trim(),
    fx: String(s.fx || '').split(/[,\s]+/).filter(f => FX.includes(f)).slice(0, 3).join(',') || 'dust',
    keys: (Array.isArray(s.keys) ? s.keys : []).map(String).filter(k => k && k.length < 20).slice(0, 2),
    rise: !!s.rise, darshan: !!s.darshan,
  })).filter(s => s.text && s.prompt);
  const n = words(scenes.map(s => s.text).join(' '));
  if (scenes.length < 7 || scenes.length > 13) throw new Error(`reel has ${scenes.length} scenes`);
  if (n < 140 || n > 240) throw new Error(`reel has ${n} words`);
  if (!/क्या आप जानते हैं/.test(scenes[0].text)) throw new Error('reel must open with the question');
  if (!/LIKE|लाइक/i.test(scenes.map(s => s.text).join(' '))) throw new Error('no LIKE/SUBSCRIBE line');
  if (!d.title) throw new Error('no title');
  return { title: String(d.title).slice(0, 90), scenes };
}

// script: the long video's script (topic, plan with cast/god/jaikara, chapters)
export async function writeReelScript(script) {
  const plan = script.plan || {};
  const story = script.chapters.flatMap(c => c.scenes.map(s => s.text)).join(' ').slice(0, 7000);
  const { data } = await aiJson(
    `${NARRATOR}\n\n${STORY_STYLE}\n\nWrite a vertical reel (YouTube Short / Instagram Reel) that tells THIS katha complete on its own, ` +
    `following parts 1-6 exactly, about 170-200 Hindi words in total (~75 seconds spoken), split into 9-11 scenes. ` +
    `Parts 1 and 2 are one scene each; part 5 and part 6 together are the last scene. Same facts as the long telling:\n${story}\n\n` +
    `Cast looks (paste word for word into every prompt where they appear): ${JSON.stringify(plan.cast || [])}\n` +
    `Main god: ${plan.god || ''}; jaikara: ${plan.jaikara || ''}\n` +
    `Return JSON {"title":"YouTube Shorts title, Hindi Devanagari + 1 English keyword, honest curiosity, max 70 chars",` +
    `"scenes":[{"text":"Hindi narration","prompt":"in ENGLISH: one clear vertical picture for this moment: NAME every god/character ` +
    `and paste their cast look; one big main subject in the UPPER two thirds, close or medium shot; devtas never bearded; ` +
    `no blood, no text, no faces on stars or the sun","fx":"1-3 from: ${FX.join(', ')}","keys":["1-2 Hindi words to colour gold"],` +
    `"rise":true only on the scene where the struggle peaks,"darshan":true only on the scene where the god appears or acts}]}`,
    { check, temperature: 0.7 },
  );
  // banned phrases: rewrite only the offending lines
  for (const s of data.scenes) {
    const hits = bannedHits(s.text);
    if (!hits.length) continue;
    const r = await aiJson(`Rewrite this Hindi narration line without ${hits.join(', ')}, same voice and facts: "${s.text}"\nReturn JSON {"text":"..."}`,
      { check: d => { if (!d.text) throw new Error('empty'); return d; } }).catch(() => null);
    if (r) s.text = r.data.text;
  }
  if (!data.scenes.some(s => s.rise)) data.scenes[Math.floor(data.scenes.length * 0.55)].rise = true;
  if (!data.scenes.some(s => s.darshan)) data.scenes[Math.min(data.scenes.length - 2, Math.floor(data.scenes.length * 0.7))].darshan = true;
  log(`reel script: ${data.scenes.length} scenes, ${words(data.scenes.map(s => s.text).join(' '))} words — ${data.title}`);
  return data;
}
