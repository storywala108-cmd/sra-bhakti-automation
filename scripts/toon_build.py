"""SRA Bhakti "toon" look (owner OK 2026-12-17): every still becomes a living 2.5D shot (toon_anim.py), soft dissolves,
dark lower fade, 2-4 word pill captions with gold key words, chapter cards, one rising suspense score + temple SFX.
Same builder for the long video (1920x1080) and the standalone reel (1080x1920).
Usage: python -X utf8 -I toon_build.py <work dir>   (reads <dir>/toon.json, prints {"total":..,"starts":[..]} last)
toon.json: {"size":"1920x1080","voice":"voice.wav","out":"final.mp4","cuts":[scene starts..., end] or null,
            "music":[mp3...],"sfx":"<dir with bell/conch/boom.mp3>","fonts":"<dir>","anim":"<toon_anim.py>",
            "scenes":[{"text","img","fx","light":[x,y],"keys":[..],"rise","darshan","chapter"}]}"""
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

D = os.path.abspath(sys.argv[1])
J = json.load(open(os.path.join(D, "toon.json"), encoding="utf-8"))
W, H = (int(v) for v in J["size"].split("x"))
VERT = H > W
# shots are animated at 2/3 size (the AI pictures are only 1024x576 / 576x1024) and scaled up once at the end,
# under full-size captions: ~2.2x faster, same look
RW, RH = round(W * 2 / 3 / 2) * 2, round(H * 2 / 3 / 2) * 2
XF, TAIL, FPS = 0.45, float(J.get("tail", 1.6)), 30
sc = J["scenes"]
N = len(sc)
CLIPS = os.path.join(D, "toon_clips")
os.makedirs(CLIPS, exist_ok=True)
GOD_KEYS = ["शिव", "महादेव", "शंकर", "भोलेनाथ", "विष्णु", "नारायण", "हरि", "राम", "कृष्ण", "हनुमान", "गणेश", "ब्रह्मा", "लक्ष्मी",
            "पार्वती", "दुर्गा", "माता", "इंद्र", "नारद", "असुर", "दानव", "देवता", "वरदान", "तपस्या", "भक्ति", "लाइक", "सब्सक्राइब", "LIKE", "SUBSCRIBE"]


def ff(*a):
    t0 = time.time()
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True, cwd=D)
    print(f"ffmpeg {a[-1]}: {time.time() - t0:.0f} s", file=sys.stderr, flush=True)


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(D, f)]))


def silences(wav):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=-38dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True, cwd=D).stderr
    return list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", out)), map(float, re.findall(r"silence_end: ([\d.]+)", out))))


# 1) scene starts in the one voice file
if J.get("cuts"):
    cuts = J["cuts"]
else:
    lst = os.path.join(D, "toon_texts.json")
    json.dump([s["text"] for s in sc], open(lst, "w", encoding="utf-8"), ensure_ascii=False)
    info = json.loads(subprocess.check_output([sys.executable, "-X", "utf8", "-I", os.path.join(os.path.dirname(J["anim"]), "pause_align.py"),
                                               os.path.join(D, J["voice"]), lst]))
    cuts = [max(0.0, t - 0.15) for t in info["starts"]] + [info["end"]]
    cuts[0] = 0.0
sil = silences(J["voice"])
speech = [(a, b) for a, b in zip([0] + [p[1] for p in sil], [p[0] for p in sil] + [cuts[-1]]) if b > a]
total = cuts[-1] + TAIL


def at(t0, t1, frac):
    """Clock time when `frac` of the spoken (non-silent) time between t0 and t1 has passed."""
    isl = [(max(a, t0), min(b, t1)) for a, b in speech if min(b, t1) > max(a, t0)]
    left = frac * sum(b - a for a, b in isl)
    for a, b in isl:
        if left <= b - a + 1e-6:
            return a + left
        left -= b - a
    return t1


# 2) living shots, each overlapping the next by the dissolve
lens = []
for i in range(N):
    end = cuts[i + 1] if i < N - 1 else total
    lens.append(round((end - cuts[i] + (XF if i < N - 1 else 0)) * FPS) / FPS)
clip = lambda i: os.path.join(CLIPS, f"c{i:03d}.mp4")


def shot(i):
    lx = ",".join(str(v) for v in (sc[i].get("light") or [0.5, 0.25]))
    fx = sc[i].get("fx") or "dust"
    tmp = clip(i) + ".tmp.mp4"
    r = subprocess.run([sys.executable, "-I", J["anim"], sc[i]["img"], tmp, f"{lens[i]:.3f}", f"{RW}x{RH}", fx, str(i), lx], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"shot {i} failed: {r.stderr[-600:]}")
    os.replace(tmp, clip(i))
    print(f"shot {i + 1}/{N}", flush=True, file=sys.stderr)


todo = [i for i in range(N) if not os.path.exists(clip(i))]
with ThreadPoolExecutor(int(J.get("workers", max(1, min(4, (os.cpu_count() or 2) - 1))))) as ex:
    list(ex.map(shot, todo))


# 3) captions: phrase by phrase, even parts of at most 4 words, key words in gold; chapter cards
T = lambda t: f"{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}"
esc = lambda s: re.sub(r"[{}\\]", "", str(s))
ev = []
for i, s in enumerate(sc):
    keys = [k for k in (s.get("keys") or []) if k] + GOD_KEYS
    chunks, phrase = [], []
    words = esc(s["text"]).split()
    for n, w in enumerate(words):
        phrase.append(w)
        if w[-1] in ".,।!?" or n == len(words) - 1:
            k = -(-len(phrase) // 4)
            cp = [round(len(phrase) * q / k) for q in range(k + 1)]
            chunks += [phrase[x:y] for x, y in zip(cp, cp[1:])]
            phrase = []
    weight = [max(1, sum(len(w.strip(".,।!?")) for w in c)) for c in chunks]
    done = 0
    for c, wt in zip(chunks, weight):
        t = at(cuts[i], cuts[i + 1], done / sum(weight) + 1e-4)
        done += wt
        e = min(at(cuts[i], cuts[i + 1], done / sum(weight)), cuts[i + 1])
        txt = " ".join(r"{\c&H4FC4FF&}" + w + r"{\c&HFFFFFF&}" if any(k in w for k in keys) else w for w in c)
        ev.append(f"Dialogue: 0,{T(t)},{T(max(e, t + 0.3))},Cap,,0,0,0,,{{\\fad(110,60)}}{txt}")
    if s.get("chapter"):
        ev.append(f"Dialogue: 1,{T(cuts[i] + 0.3)},{T(cuts[i] + 3.8)},Chapter,,0,0,0,,{{\\fad(400,400)}}{esc(s['chapter'])}")
cap = (78, 330, 16) if VERT else (60, 64, 13)
chap = (86, 260) if VERT else (72, 70)
open(os.path.join(D, "toon.ass"), "w", encoding="utf-8").write(
    f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, "
    "SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    f"Style: Cap,Mukta ExtraBold,{cap[0]},&H00FFFFFF,&H00FFFFFF,&H50080404,&H50080404,0,0,0,0,100,100,0,0,3,{cap[2]},0,2,60,60,{cap[1]},1\n"
    f"Style: Chapter,Tiro Devanagari Hindi,{chap[0]},&H0060D0FF,&H0060D0FF,&H60080404,&H60080404,0,0,0,0,100,100,0,0,3,22,0,8,80,80,{chap[1]},1\n\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
fonts = os.path.join(D, "fonts")
os.makedirs(fonts, exist_ok=True)
for f in os.listdir(J["fonts"]):
    if f.endswith(".ttf"):
        open(os.path.join(fonts, f), "wb").write(open(os.path.join(J["fonts"], f), "rb").read())


# 4) dissolves in groups of 12 (one giant xfade graph is slow), then the groups, then the look + captions
def xchain(files, ls, out):
    if len(files) == 1:
        ff("-i", files[0], "-c", "copy", out)
        return
    g, last, t = "", "[0:v]", 0.0
    for k in range(1, len(files)):
        t += ls[k - 1] - XF
        g += f"{last}[{k}:v]xfade=transition=fade:duration={XF}:offset={t:.3f}[v{k}];"
        last = f"[v{k}]"
    ff(*sum([["-i", f] for f in files], []), "-filter_complex", g[:-1], "-map", last, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", out)


groups, glens = [], []
for g in range(0, N, 12):
    idx = list(range(g, min(N, g + 12)))
    out = os.path.join(CLIPS, f"g{g // 12}.mp4")
    if not os.path.exists(out):
        xchain([clip(i) for i in idx], [lens[i] for i in idx], out + ".tmp.mp4")
        os.replace(out + ".tmp.mp4", out)
    groups.append(out)
    glens.append(sum(lens[i] for i in idx) - XF * (len(idx) - 1))
xchain(groups, glens, os.path.join(D, "toon_raw.mp4"))
lo, span, alpha = (0.74, 0.20, 240) if VERT else (0.70, 0.27, 200)
# the dark lower fade is drawn once as a picture (geq on every frame took minutes)
ff("-f", "lavfi", "-i", f"color=black:s={W}x{H}:d=1,format=rgba,geq=r=0:g=0:b=0:a='max({alpha}*clip((Y/H-{lo})/{span},0,1),175*clip(hypot(X/W-0.5,(Y/H-0.5)*H/W)/hypot(0.5,0.5*H/W)*1.6-0.75,0,1))'", "-frames:v", "1", "toon_fade.png")
g = (f"[0:v]scale={W}:{H}:flags=lanczos[up];[up][1:v]overlay=0:0,subtitles=toon.ass:fontsdir=fonts,fade=t=in:d=0.5,fade=t=out:st={total - .8:.2f}:d=0.8,"
     "format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]")
ff("-i", "toon_raw.mp4", "-loop", "1", "-i", "toon_fade.png", "-filter_complex", g, "-map", "[v]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19" if VERT else "20",
   "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "toon_v.mp4")

# 5) sound: suspense score (tracks chained with 3 s crossfades) that climbs to the darshan, temple bell / conch / impact
R = next((i for i, s in enumerate(sc) if s.get("rise")), round(N * 0.55))
Dn = next((i for i, s in enumerate(sc) if s.get("darshan")), min(N - 1, max(R, round(N * 0.7))))
r0, d1 = cuts[min(R, N - 1)], cuts[min(Dn + 1, N)]
bed, cov = [], 0.0
mus = J["music"]
while cov < total + 4:
    bed.append(mus[len(bed) % len(mus)])
    cov += float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", bed[-1]])) - 3
nb = len(bed)
a = "".join(f"[{k + 1}:a]aresample=48000,loudnorm=I=-18:TP=-2,aresample=48000[m{k}];" for k in range(nb))
last = "[m0]"
for k in range(1, nb):
    a += f"{last}[m{k}]acrossfade=d=3[x{k}];"
    last = f"[x{k}]"
sfx = J["sfx"]
ms = lambda x: int(max(0, x) * 1000)
b = nb + 1
a += (f"[0:a]aresample=48000,volume=-4dB,lowpass=f=13000,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad=whole_dur={total:.3f},asplit[v1][v2];"
      f"{last}atrim=0:{total:.3f},volume='if(lt(t,{r0:.2f}),0.34+0.16*t/{max(r0, 1):.2f},if(lt(t,{d1:.2f}),0.66,0.46))':eval=frame,"
      f"afade=t=in:d=1.5,afade=t=out:st={total - 2.2:.2f}:d=2.2[m];[m][v1]sidechaincompress=threshold=0.06:ratio=2.2:attack=40:release=500[md];"
      f"[{b}:a]aresample=48000,atrim=0:6,afade=t=out:st=4:d=2,volume=0.30,adelay={ms(0.1)}:all=1[sb];"
      f"[{b + 1}:a]aresample=48000,atrim=0:5,afade=t=out:st=3.5:d=1.5,volume=0.28,adelay={ms(cuts[Dn] - .3)}:all=1[sc];"
      f"[{b + 2}:a]aresample=48000,volume=0.55,adelay={ms(r0 + .1)}:all=1[si];"
      f"[v2][md][sb][sc][si]amix=inputs=5:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,volume=1.7dB,alimiter=limit=0.7:level=false[o]")
ff("-i", J["voice"], *sum([["-i", m] for m in bed], []), "-i", os.path.join(sfx, "bell.mp3"), "-i", os.path.join(sfx, "conch.mp3"),
   "-i", os.path.join(sfx, "boom.mp3"), "-filter_complex", a, "-map", "[o]", "-ac", "2", "-t", f"{total:.3f}", "toon_mix.wav")
ff("-i", "toon_v.mp4", "-i", "toon_mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
   J["out"] + ".tmp.mp4")
os.replace(os.path.join(D, J["out"] + ".tmp.mp4"), os.path.join(D, J["out"]))
print(json.dumps({"total": round(dur(J["out"]), 3), "starts": [round(c, 3) for c in cuts[:-1]]}))
