"""Turn one still picture into a living 2.5D shot (free, CPU only): depth parallax camera + light, dust, fog, flicker.
Depth = Depth Anything V2 Small (Apache-2.0, commercial OK).
Usage: python -I toon_anim.py <img> <out.mp4> <seconds> <WxH> <fx,fx,...> <shot index> [lightx,lighty]
fx: rays, glow, flicker, dust, embers, stars, fog, water, shake"""
import math
import subprocess
import sys

import cv2
import numpy as np

src, out, secs, size, fx, idx = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], set(sys.argv[5].split(",")), int(sys.argv[6])
LX, LY = (float(v) for v in (sys.argv[7] if len(sys.argv) > 7 else "0.5,0.25").split(","))
W, H = (int(v) for v in size.split("x"))
FPS = 30
N = round(secs * FPS)
rng = np.random.default_rng(1000 + idx)

# picture: cover-fit with a 12% margin, so the moving camera never shows an edge
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
M = 1.12
s = max(W * M / img.shape[1], H * M / img.shape[0])
img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
IH, IW = img.shape[:2]


def depth_map(bgr):
    import torch
    from PIL import Image
    from transformers import pipeline
    torch.set_num_threads(8)
    est = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=-1)
    small = cv2.resize(bgr, None, fx=700 / max(bgr.shape[:2]), fy=700 / max(bgr.shape[:2]))
    d = np.array(est(Image.fromarray(small[:, :, ::-1]))["depth"], np.float32)
    d = (d - np.percentile(d, 2)) / max(1e-3, np.percentile(d, 98) - np.percentile(d, 2))
    return np.clip(d, 0, 1)


d = cv2.resize(depth_map(img), (IW, IH), interpolation=cv2.INTER_CUBIC)
# near edges win a little (dilate), then soften: outlines move with their figure instead of tearing
k = max(3, int(IW * 0.012) | 1)
d = cv2.GaussianBlur(cv2.dilate(d, np.ones((k, k), np.uint8)), (0, 0), IW * 0.008)

# work at half size for soft light layers
hw, hh = W // 2, H // 2
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
hy, hx = np.mgrid[0:hh, 0:hw].astype(np.float32)
lx, ly = LX * hw, LY * hh
ang = np.arctan2(hy - ly, hx - lx)
dist = np.hypot(hx - lx, hy - ly) / hh
ray_fall = np.clip(1.15 - dist, 0, 1) ** 1.5
glow = np.exp(-(dist / 0.33) ** 2)
GOLD = np.array([70, 175, 255], np.float32) / 255   # BGR

fog_tex = None
if "fog" in fx:
    f = sum(cv2.resize(rng.random((4 * 2 ** o, 6 * 2 ** o)).astype(np.float32), (hw * 2, hh), interpolation=cv2.INTER_CUBIC) / 2 ** o for o in range(4))
    fog_tex = np.clip((f - f.mean()) / (f.std() * 2) + 0.35, 0, 1)
    fog_tex = np.concatenate([fog_tex, fog_tex[:, ::-1]], 1)   # seamless when it scrolls

P = {"embers": 70, "dust": 90}.get("embers" if "embers" in fx else "dust", 0) if fx & {"embers", "dust"} else 0
px, py, pz = rng.random(P), rng.random(P), rng.random(P) ** 1.6
pph = rng.random(P) * 6.28
S = 130 if "stars" in fx else 0
luma0 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
stars = [(x, y, rng.random() * 6.28, rng.random() * 1.2 + .5) for x, y in
         zip(rng.integers(0, IW, S), rng.integers(0, int(IH * 0.55), S)) if d[y, x] < 0.25 and luma0[y, x] < 90]

# warm, bright spots (lamps, gold, halo) breathe with the flame
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
warm = ((hsv[..., 0] < 32) & (hsv[..., 1] > 90) & (hsv[..., 2] > 185)).astype(np.float32)
warm = cv2.GaussianBlur(warm, (0, 0), IW * 0.02)

# camera path: each shot pushes or drifts a different way, eased, never the same twice in a row
PATH = [(0.0, -0.35, 1), (0.9, 0.1, 1), (-0.9, 0.1, -1), (0.35, 0.6, 1), (-0.5, -0.5, -1), (0.0, 0.7, 1)][idx % 6]
ease = lambda u: u * u * (3 - 2 * u)
AMP = W * 0.030    # parallax between far and near, px

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", "scale=out_color_matrix=bt709,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", out], stdin=subprocess.PIPE)
for n in range(N):
    t, u = n / FPS, n / max(1, N - 1)
    e = ease(u) * 0.75 + u * 0.25
    c = (e - 0.5) * 2
    zoom = 1.0 + 0.07 * (e if PATH[2] > 0 else 1 - e)
    camx, camy = PATH[0] * c, PATH[1] * c
    sx = sy = 0.0
    if "shake" in fx:
        a = W * 0.006 * (0.4 + 0.6 * abs(math.sin(t * 2.1)))
        sx, sy = a * math.sin(t * 31) + a * .6 * math.sin(t * 47 + 1), a * math.sin(t * 37 + 2)
    # base sampling position in the enlarged picture
    bx = (xx - W / 2) / zoom + IW / 2 + camx * W * 0.018 + sx
    by = (yy - H / 2) / zoom + IH / 2 + camy * W * 0.018 + sy
    dd = cv2.remap(d, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - 0.45
    # near things travel further and grow faster than the background
    push = 1 + dd * 0.055 * (e if PATH[2] > 0 else 1 - e)
    mx = (bx - IW / 2) / push + IW / 2 + dd * AMP * camx
    my = (by - IH / 2) / push + IH / 2 + dd * AMP * camy
    if "water" in fx:
        wm = np.clip((yy / H - 0.55) * 4, 0, 1)
        mx += wm * 5 * np.sin(yy / 19 + t * 2.4)
        my += wm * 3 * np.sin(xx / 43 + yy / 27 - t * 1.9)
    f = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)

    fl = 0.5 + 0.5 * (0.6 * math.sin(t * 7.3) + 0.4 * math.sin(t * 12.7 + 1.3))
    if "flicker" in fx or "glow" in fx:
        wmap = cv2.remap(warm, mx, my, cv2.INTER_LINEAR)
        f *= 1 + wmap[..., None] * (0.10 + 0.22 * fl)
    add = np.zeros((hh, hw), np.float32)
    if "rays" in fx:
        r = 0.5 + 0.5 * np.sin(ang * 23 + t * 0.55) * np.sin(ang * 9 - t * 0.33 + 1)
        add += np.clip(r - 0.35, 0, 1) * ray_fall * 0.42 * min(1, t / 0.8)
    if "glow" in fx:
        add += glow * (0.20 + 0.10 * math.sin(t * 2.2))
    if P:
        # drifting specks; embers rise, dust floats; nearer ones are bigger and softer
        rise = 0.11 if "embers" in fx else 0.025
        X = (px + 0.03 * np.sin(t * 0.9 + pph) - camx * 0.03 * pz) % 1 * hw
        Y = (py - t * rise * (0.4 + pz)) % 1 * hh
        tw = 0.45 + 0.55 * np.sin(t * 3.1 + pph * 3)
        layer = np.zeros((hh, hw), np.float32)
        for x, y, z, b in zip(X, Y, pz, tw):
            if b > 0:
                cv2.circle(layer, (int(x), int(y)), 1 + int(z * 3.2), float(b * (0.95 - z * 0.45)), -1, cv2.LINE_AA)
        add += layer * 0.55 + cv2.GaussianBlur(layer, (0, 0), 5) * 1.1
    if add.any():
        L = cv2.resize(add, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * GOLD * 255
        f = 255 - (255 - f) * (255 - np.clip(L, 0, 255)) / 255       # screen blend
    if fog_tex is not None:
        o = int(t * hw * 0.045) % (hw * 2)
        g = np.roll(fog_tex, -o, 1)[:, :hw] * np.clip((hy / hh - 0.25) * 1.6, 0, 1) * np.clip((1.02 - hy / hh) * 3, 0, 1)
        g = cv2.resize(g, (W, H))[..., None] * 0.34
        f = f * (1 - g) + np.array([150, 128, 108], np.float32) * g
    f = np.clip(f, 0, 255).astype(np.uint8)
    for x, y, ph, sp in stars:
        b = math.sin(t * 2.4 * sp + ph)
        if b > 0.25:
            X, Y = int((x - IW / 2) * zoom + W / 2 - camx * W * 0.018), int((y - IH / 2) * zoom + H / 2 - camy * W * 0.018)
            v, r = int(255 * b), 1 + int(b > 0.85)
            cv2.circle(f, (X, Y), r, (v, v, int(v * .92)), -1, cv2.LINE_AA)
    enc.stdin.write(f.tobytes())
enc.stdin.close()
sys.exit(enc.wait())
