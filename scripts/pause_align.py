"""Find where each scene starts in ONE narration file, without speech recognition (Whisper misreads Hindi).
Scenes must start at a real pause; the best set of pauses is the one whose gaps fit the length of each scene's text
(dynamic programming, longer pauses preferred). Usage: python -X utf8 -I pause_align.py <voice.wav> <texts.json>
Prints {"starts": [...], "end": t, "pauses": [[a, b], ...]}; a scene starts at its pause's end."""
import json
import math
import re
import subprocess
import sys


def pauses(wav):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=-38dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True).stderr
    return list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", out)), map(float, re.findall(r"silence_end: ([\d.]+)", out))))


def align(wav, texts):
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
    P = pauses(wav)
    size = [len(re.sub(r"[\s.,।!?…]", "", t)) for t in texts]
    # spoken seconds (pauses left out) up to each candidate point
    pts = [(0.0, 0.0, 0.0)]                      # (start of next speech, spoken so far, pause length)
    quiet = 0.0
    for a, b in P:
        if b >= total - 0.3 or a < 0.2:
            continue
        pts.append((b, a - quiet, b - a))
        quiet += b - a
    spoken = total - quiet
    rate = spoken / sum(size)
    n, m = len(texts), len(pts)
    if m < n:
        raise SystemExit(f"only {m - 1} pauses for {n} scenes")
    best = [[math.inf] * m for _ in range(n)]
    back = [[0] * m for _ in range(n)]
    best[0][0] = 0
    fit = lambda sec, i: (sec - size[i] * rate) ** 2 / (0.25 + 0.12 * size[i] * rate)
    for i in range(1, n):
        for j in range(i, m):
            for k in range(i - 1, j):
                if best[i - 1][k] < math.inf:
                    c = best[i - 1][k] + fit(pts[j][1] - pts[k][1], i - 1) - 1.1 * min(1.2, pts[j][2])
                    if c < best[i][j]:
                        best[i][j], back[i][j] = c, k
    j = min(range(n - 1, m), key=lambda j: best[n - 1][j] + fit(spoken - pts[j][1], n - 1))
    path = [j]
    for i in range(n - 1, 0, -1):
        j = back[i][j]
        path.append(j)
    return {"starts": [round(pts[j][0], 3) for j in reversed(path)], "end": round(total, 3), "pauses": P}


if __name__ == "__main__":
    print(json.dumps(align(sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")))))
