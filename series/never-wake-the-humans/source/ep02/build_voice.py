"""Assemble Ep 2 voice.wav + timing.json from the three ElevenLabs takes (one take per character, made 20 Dec)."""
import json, numpy as np, soundfile as sf, subprocess, os
R = "/home/claude/ep02/raw"; SR = 48000
def load(n):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{R}/{n}.mp3", "-ac", "1", "-ar", str(SR), f"/tmp/_{n}.wav"], check=True)
    return sf.read(f"/tmp/_{n}.wav", dtype="float32")[0]
A = {n: load(n) for n in ("narrator", "kade", "captain")}
# (scene, speaker, file, src start, src end, gap before, text)
LINES = [
 ("hook",   "narrator", 0.10, 4.95, 0.35, "The man from Pod 001... didn't ask where he was."),
 ("chair",  "narrator", 5.88, 8.85, 0.35, "He sat down in the captain's chair... like it was his."),
 ("ask",    "kade",     0.12, 2.47, 0.45, "How long... was I asleep?"),
 ("answer", "captain",  0.08, 2.75, 0.40, "Eleven... thousand years."),
 ("forgot", "kade",     3.70, 5.80, 0.45, "Then they've... forgotten."),
 ("what",   "captain",  3.52, 5.25, 0.35, "Forgotten... what?"),
 ("locks",  "kade",     6.75, 10.72, 0.50, "Why the vault was locked... from the inside."),
 ("reveal", "narrator", 9.66, 14.05, 0.55, "Nobody jailed humanity. We locked ourselves in."),
 ("fleet",  "narrator", 14.86, 21.40, 0.45, "Then... 400 warships arrived. For one man... who didn't ask where he was."),
]
END_HOLD = 3.4
out = []; t = 0.0; pieces = []
for sc, sp, a, b, gap, txt in LINES:
    t += gap; seg = A[sp][int(a * SR):int(b * SR)].copy()
    f = int(0.01 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    pieces.append((t, seg)); out.append(dict(scene=sc, speaker=sp, text=txt, start=round(t, 3), end=round(t + len(seg) / SR, 3)))
    t += len(seg) / SR
total = round(t + END_HOLD, 2)
v = np.zeros(int(total * SR) + SR, np.float32)
for t0, seg in pieces: i = int(t0 * SR); v[i:i + len(seg)] += seg
sf.write("voice.wav", v[:int(total * SR)], SR)
json.dump(dict(lines=out, total=total), open("timing.json", "w"), indent=1)
for l in out: print(f"{l['start']:6.2f} {l['end']:6.2f} {l['speaker']:8s} {l['text']}")
print("total", total)
