// First sample (2026-12-17): Dhruv Tara, short version
const DHRUV = 'Dhruv, a small five-year-old Indian boy with big expressive eyes, light brown skin, black hair in a tiny topknot, ' +
  'plain yellow dhoti, bare chest, small wooden bead necklace';
const VISHNU = 'Lord Vishnu: blue skin, calm youthful clean-shaven face with no beard, tall golden crown, vertical tilak, four arms ' +
  'holding golden discus, white conch, golden mace and pink lotus, yellow silk dhoti, flower garland, radiant golden halo';
// fx: what the animator adds to each picture (see toon_anim.py)
export const scenes = [
  { text: 'आसमान का एक तारा... कभी अपनी जगह से नहीं हिलता। उसके पीछे, पाँच साल के एक बच्चे की कहानी है।',
    prompt: `a single huge brilliant star shining high in a deep night sky full of stars and soft nebula clouds, tiny silhouette of ${DHRUV} standing on a hill looking up at it, seen from behind`, fx: 'stars,rays', light: [0.5, 0.2] },
  { text: 'नन्हा ध्रुव, पिता की गोद में बैठने गया... तो सौतेली माँ ने उसे हटा दिया।',
    prompt: `a beautiful proud young Indian queen, a woman with long black hair, gold crown and nose ring, in a crimson and gold saree, standing and pointing sternly away with one arm; in front of her ${DHRUV} stands hurt with tears in his eyes, head lowered; empty golden throne behind them, torch-lit palace hall`, fx: 'flicker,dust' },
  { text: 'रोता हुआ ध्रुव, अकेला जंगल की ओर चल पड़ा... सीधे भगवान को ढूँढने।',
    prompt: `${DHRUV} seen from behind, walking alone on a narrow path into a huge dark misty forest of giant trees at night, moonlight beams through the branches, glowing fireflies`, fx: 'fog,embers,rays', light: [0.5, 0.1] },
  { text: 'न भूख... न डर। बस एक ही नाम, दिन-रात।',
    prompt: `close-up of ${DHRUV} sitting cross-legged in deep meditation with eyes closed and palms joined, soft golden aura around him, dark forest river bank at night`, fx: 'glow,embers', light: [0.5, 0.38] },
  { text: 'उसकी तपस्या से, तीनों लोक काँप उठे!',
    prompt: `epic wide view: ${DHRUV} tiny, eyes closed and palms joined, meditating on a high rock, a colossal pillar of golden light rising from him into a stormy sky, swirling clouds, lightning, mountains around`, fx: 'shake,rays,embers', light: [0.5, 0.45] },
  { text: 'और तब... स्वयं नारायण, उसके सामने प्रकट हो गए।',
    prompt: `wide shot: ${VISHNU}, gigantic, seen from the waist up, rising out of a burst of golden light above dark forest trees, smiling gently down; ${DHRUV} stands on a rock in the center of the picture, small, seen from behind, looking up at him with raised joined palms; wide dark empty ground below`, fx: 'glow,rays,dust', light: [0.5, 0.25] },
  { text: 'वरदान मिला... एक ऐसा स्थान, जिसे कोई कभी छीन न सके।',
    prompt: `medium shot: ${VISHNU}, bending down and resting his open palm on the head of ${DHRUV} in blessing, the boy looks up with joined palms and tears of joy, golden light pouring over both, dark palace-like forest background filling the whole frame`, fx: 'glow,dust', light: [0.5, 0.2] },
  { text: 'आज भी, वही बच्चा आसमान में चमकता है... ध्रुव तारा बनकर।',
    prompt: `night sky only: one very bright pointed star with long thin cross-shaped light rays high in a deep navy sky with milky way and many tiny stars, far below a sleeping ancient Indian village with a temple silhouette and tiny warm lamps, no people, no moon, no face`, fx: 'stars,rays', light: [0.5, 0.3] },
];

