// Dhruv Tara in the owner's own words (2026-12-17): question hook → full katha in easy spoken Hindi → like/subscribe → jaikara.
const DHRUV = 'Dhruv, a small five-year-old Indian boy with big expressive eyes, light brown skin, black hair in a tiny topknot, ' +
  'plain yellow dhoti, bare chest, small wooden bead necklace';
const VISHNU = 'Lord Vishnu with FOUR ARMS: two raised back hands holding a spinning golden disc and a white conch shell, two front hands ' +
  'with a golden mace and a pink lotus; blue skin, calm youthful clean-shaven face with no beard, tall golden crown, vertical tilak, ' +
  'yellow silk dhoti, flower garland, radiant golden halo';
const KING = 'a kind Indian king, a man with a black moustache, gold crown, white and gold royal clothes';
const QUEEN = 'a beautiful proud young Indian queen, a woman with long black hair, gold crown and nose ring, crimson and gold saree';
const MOTHER = 'a gentle young Indian mother, a woman with long black braided hair, simple green saree with thin gold border, small earrings';

// img: 'old:N' reuses the approved picture N of the first sample
export const scenes = [
  { text: 'क्या आप जानते हैं कि आसमान में चमकने वाला ध्रुव तारा, आखिर बना कैसे?', img: 'old:0', fx: 'stars,rays', light: [0.5, 0.2] },
  { text: 'इसके पीछे एक छोटे से बच्चे की ऐसी कहानी है, जिसे सुनकर आप भी हैरान रह जाएँगे!',
    prompt: `close-up of the face of ${DHRUV}, bare shoulders, no shirt, looking up in wonder, one bright star reflected in his big eyes, deep night blue background with floating golden sparks`, fx: 'glow,embers', light: [0.5, 0.15] },
  { text: 'बहुत समय पहले, ध्रुव नाम का एक छोटा राजकुमार था।',
    prompt: `wide shot: ${DHRUV} standing happily in the middle of a grand ancient Indian palace courtyard at dusk, tall carved pillars, hanging oil lamps, banners, golden light`, fx: 'flicker,dust' },
  { text: 'एक दिन वह अपने पिता की गोद में बैठना चाहता था,',
    prompt: `${KING} sitting on a golden throne smiling with open arms, ${DHRUV} running happily toward him up the steps, lamp-lit palace hall`, fx: 'flicker,dust' },
  { text: 'लेकिन उसकी सौतेली माँ ने उसे वहाँ से हटा दिया,', img: 'old:1', fx: 'flicker,dust' },
  { text: 'और अपमानित करते हुए कहा कि अगर राजा की गोद में बैठना है, तो पहले मेरी कोख से जन्म लेना पड़ेगा!',
    prompt: `dramatic close-up of ${QUEEN}, angry and arrogant expression, looking down and speaking harshly, dark palace behind her with burning torches, red light on one side of her face`, fx: 'flicker,embers' },
  { text: 'यह बात छोटे से ध्रुव के दिल में इतनी गहराई तक उतर गई, कि वह रोते हुए अपनी माँ के पास पहुँचा।',
    prompt: `${MOTHER} kneeling and hugging ${DHRUV} who is crying on her shoulder, small oil lamp beside them, dark quiet room with moonlight from a window`, fx: 'flicker,dust' },
  { text: 'माँ ने उसे समझाया, कि अगर तुम्हें सच में सबसे बड़ा स्थान पाना है, तो भगवान विष्णु की शरण में जाओ।',
    prompt: `${MOTHER} sitting with one arm around ${DHRUV} and pointing up at the sky through a large palace window, in the clouds a faint golden glowing vision of ${VISHNU}, night`, fx: 'glow,dust', light: [0.6, 0.2] },
  { text: 'बस फिर क्या था! महज़ पाँच साल का वह बच्चा, सब कुछ छोड़कर घने जंगल में चला गया,', img: 'old:2', fx: 'fog,embers,rays', light: [0.5, 0.1] },
  { text: 'और भगवान विष्णु की कठोर तपस्या करने लगा।', img: 'old:3', fx: 'glow,embers', light: [0.5, 0.38] },
  { text: 'उसकी भक्ति इतनी सच्ची थी,', img: 'old:4', fx: 'shake,rays,embers', light: [0.5, 0.2], rise: true },
  { text: 'कि आखिरकार भगवान विष्णु, स्वयं उसके सामने प्रकट हो गए।',
    prompt: `wide shot: ${VISHNU}, gigantic, rising out of a burst of golden light above dark forest trees, smiling gently down; ${DHRUV} small, seen from behind in the center of the picture, looking up at him with joined palms`, fx: 'glow,rays,dust', light: [0.5, 0.2], darshan: true },
  { text: 'भगवान ने प्रसन्न होकर, ध्रुव को आकाश में एक ऐसा विशेष स्थान दिया,', img: 'old:6', fx: 'glow,dust', light: [0.5, 0.2] },
  { text: 'जहाँ वह हमेशा चमकता रहेगा, और कभी अपना स्थान नहीं बदलेगा।',
    prompt: `${DHRUV} peacefully floating up into a vast starry night sky, his body glowing and dissolving into golden light and stardust, a huge bright star forming above him, clouds below`, fx: 'stars,rays,embers', light: [0.5, 0.15] },
  { text: 'और तभी से ध्रुव तारा, उत्तर दिशा में अपनी चमक बिखेर रहा है।', img: 'old:7', fx: 'stars,rays', light: [0.5, 0.22] },
  { text: 'अगर आप भी भगवान विष्णु में विश्वास रखते हैं, तो वीडियो को लाइक करें, और ऐसी ही अद्भुत धार्मिक कहानियों के लिए, चैनल को सब्सक्राइब ज़रूर करें।',
    prompt: `front portrait of ${VISHNU}, one front palm raised in blessing, gentle smile, big golden halo, flower petals falling, deep blue starry background`, fx: 'glow,rays,dust', light: [0.5, 0.25] },
  { text: 'जय श्री हरि!',
    prompt: `full view of ${VISHNU} standing on a pink lotus above glowing clouds, golden rays spreading behind him, flower petals in the air, starry sky`, fx: 'glow,rays,embers', light: [0.5, 0.25] },
];
