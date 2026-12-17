"""Join the toon sample: voice timing -> 2.5D shots -> soft dissolves -> pill captions -> one rising score + temple SFX.
Usage: python -X utf8 build.py [--standin]   (--standin = test with the brand pictures when the images are missing)"""
import json
import os
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
O = os.path.join(HERE, os.environ.get("OUT", "out"))
STAND = "--standin" in sys.argv
W, H, XF, TAIL = 1080, 1920, 0.45, 1.6
sc = json.load(open(os.path.join(O, "scenes.json"), encoding="utf-8"))
KEYS = ["तारा", "बच्चे", "ध्रुव", "माँ", "जंगल", "भगवान", "नाम", "तपस्या", "लोक", "नारायण", "विष्णु", "राजकुमार", "पिता", "राजा", "भक्ति", "हरि", "लाइक", "सब्सक्राइब", "हैरान", "वरदान", "स्थान", "आसमान"]


def ff(*a, cwd=O):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True, cwd=cwd)


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(O, f)]))


# 1) where each scene starts in the one voice file (cuts fall in the pauses)
lst = os.path.join(O, "texts.json")
json.dump([s["text"] for s in sc], open(lst, "w", encoding="utf-8"), ensure_ascii=False)
info = json.loads(subprocess.check_output([sys.executable, "-X", "utf8", "-I", os.path.join(ROOT, "scripts", "pause_align.py"), os.path.join(O, "voice.wav"), lst]))
cuts = [max(0.0, t - 0.15) for t in info["starts"]] + [info["end"]]
sil = info["pauses"]
speech = [(a, b) for a, b in zip([0] + [p[1] for p in sil], [p[0] for p in sil] + [cuts[-1]]) if b > a]


def at(t0, t1, frac):
    """Clock time when `frac` of the spoken (non-silent) time between t0 and t1 has passed."""
    isl = [(max(a, t0), min(b, t1)) for a, b in speech if min(b, t1) > max(a, t0)]
    left = frac * sum(b - a for a, b in isl)
    for a, b in isl:
        if left <= b - a + 1e-6:
            return a + left
        left -= b - a
    return t1


total = cuts[-1] + TAIL
print("cuts", cuts)

# 2) shots: each overlaps the next by the dissolve
lens = []
for i in range(len(sc)):
    end = cuts[i + 1] if i < len(sc) - 1 else total
    lens.append(round((end - cuts[i] + (XF if i < len(sc) - 1 else 0)) * 30) / 30)


def shot(i):
    img = os.path.join(O, f"s{i}.jpg")
    if not os.path.exists(img):
        if not STAND:
            sys.exit(f"missing image {i}")
        img = os.path.join(ROOT, "brand", "src", ["scene_left.png", "scene_right.png", "emblem.png"][i % 3])
    out = os.path.join(O, f"c{i}.mp4")
    lx = ",".join(map(str, sc[i].get("light", [0.5, 0.25])))
    subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "toon_anim.py"), img, out, f"{lens[i]:.3f}", f"{W}x{H}", sc[i]["fx"], str(i), lx],
                   check=True, stderr=subprocess.DEVNULL)


with ThreadPoolExecutor(3) as ex:
    list(ex.map(shot, [i for i in range(len(sc)) if not os.path.exists(os.path.join(O, f"c{i}.mp4"))]))

# 3) captions: 2-4 words in a dark pill, key word in gold (like the niche; our own fonts and colours)
T = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
ev = []
for i, s in enumerate(sc):
    # phrase by phrase, each split into even parts of at most 4 words (no lonely last word)
    chunks, phrase = [], []
    words = s["text"].split()
    for n, w in enumerate(words):
        phrase.append(w)
        if w[-1] in ".,।!?" or n == len(words) - 1:
            k = -(-len(phrase) // 4)
            cutp = [round(len(phrase) * q / k) for q in range(k + 1)]
            chunks += [phrase[x:y] for x, y in zip(cutp, cutp[1:])]
            phrase = []
    weight = [sum(len(w.strip(".,।!")) for w in c) for c in chunks]
    done = 0
    for c, wt in zip(chunks, weight):
        t = at(cuts[i], cuts[i + 1], done / sum(weight) + 1e-4); done += wt
        e = min(at(cuts[i], cuts[i + 1], done / sum(weight)), cuts[i + 1])
        txt = " ".join(r"{\c&H4FC4FF&}" + w + r"{\c&HFFFFFF&}" if any(k in w for k in KEYS) else w for w in c)
        ev.append(f"Dialogue: 0,{T(t)},{T(e)},Cap,,0,0,0,,{{\\fad(110,60)}}{txt}")
open(os.path.join(O, "s.ass"), "w", encoding="utf-8").write(
    f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
    "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: Cap,Mukta ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H50080404,&H50080404,0,0,0,0,100,100,0,0,3,16,0,2,60,60,330,1\n\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
fonts = os.path.join(O, "fonts"); os.makedirs(fonts, exist_ok=True)
for f in os.listdir(os.path.join(ROOT, "fonts")):
    if f.endswith(".ttf"):
        open(os.path.join(fonts, f), "wb").write(open(os.path.join(ROOT, "fonts", f), "rb").read())

g, last, t = "", "[0:v]", 0
for i in range(1, len(sc)):
    t += lens[i - 1] - XF
    g += f"{last}[{i}:v]xfade=transition=fade:duration={XF}:offset={t:.3f}[v{i}];"; last = f"[v{i}]"
# the lower part sinks into darkness so captions always read; gentle fade in/out
g += (f"color=black:s={W}x{H}:r=30:d={total:.3f},format=yuva420p,geq=lum=0:cb=128:cr=128:a='215*clip((Y/H-0.75)/0.20,0,1)'[dk];"
      f"{last}[dk]overlay=shortest=1,vignette=PI/11,subtitles=s.ass:fontsdir=fonts,fade=t=in:d=0.5,fade=t=out:st={total - .8:.2f}:d=0.8,format=yuv420p[v]")
ff(*sum([["-i", f"c{i}.mp4"] for i in range(len(sc))], []), "-filter_complex", g, "-map", "[v]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
   "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "v.mp4")

# 4) sound: CC0 temple bell / conch / impact from Freesound, one score from start to end that rises to the darshan
def fs(name, sid):
    out = os.path.join(O, name + ".mp3")
    if os.path.exists(out):
        return
    x = json.load(urllib.request.urlopen(urllib.request.Request(f"https://freesound.org/apiv2/sounds/{sid}/?fields=id,name,username,license,previews",
                                                                headers={"Authorization": "Token " + os.environ["FREESOUND_API_KEY"]})))
    assert "publicdomain/zero" in x["license"], x["license"]
    open(out, "wb").write(urllib.request.urlopen(x["previews"]["preview-hq-mp3"]).read())
    open(os.path.join(HERE, "CREDITS.md"), "a", encoding="utf-8").write(f"- {name}: \"{x['name']}\" by {x['username']}, CC0, https://freesound.org/s/{x['id']}/\n")


fs("bell", 466652); fs("conch", 746592); fs("boom", 826215)
# the score climbs to the darshan, then rests under the ending
R = next((i for i, s in enumerate(sc) if s.get("rise")), 4)
D = next((i for i, s in enumerate(sc) if s.get("darshan")), 5)
music = os.path.join(ROOT, "music", "Vastness.mp3")
ms = lambda x: int(max(0, x) * 1000)
a = (f"[0:a]aresample=48000,volume=-4dB,lowpass=f=13000,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad=whole_dur={total:.3f},asplit[v1][v2];"
     f"[1:a]aresample=48000,atrim=0:{total:.3f},loudnorm=I=-18:TP=-2,aresample=48000,volume='if(lt(t,{cuts[R]:.2f}),0.34+0.16*t/{cuts[R]:.2f},if(lt(t,{cuts[D + 1]:.2f}),0.66,0.46))':eval=frame,"
     f"afade=t=in:d=1.5,afade=t=out:st={total - 2.2:.2f}:d=2.2[m];[m][v1]sidechaincompress=threshold=0.06:ratio=2.2:attack=40:release=500[md];"
     f"[2:a]aresample=48000,atrim=0:6,afade=t=out:st=4:d=2,volume=0.30,adelay={ms(0.1)}:all=1[b];[3:a]aresample=48000,atrim=0:5,afade=t=out:st=3.5:d=1.5,volume=0.28,adelay={ms(cuts[D] - .3)}:all=1[c];"
     f"[4:a]aresample=48000,volume=0.55,adelay={ms(cuts[R] + .1)}:all=1[i];"
     f"[v2][md][b][c][i]amix=inputs=5:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,volume=1.7dB,alimiter=limit=0.7:level=false[o]")
ff("-i", "voice.wav", "-i", music, "-i", "bell.mp3", "-i", "conch.mp3", "-i", "boom.mp3", "-filter_complex", a, "-map", "[o]", "-ac", "2", "-t", f"{total:.3f}", "mix.wav")
ff("-i", "v.mp4", "-i", "mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "sample.mp4")
print("sample", dur("sample.mp4"), "s")
