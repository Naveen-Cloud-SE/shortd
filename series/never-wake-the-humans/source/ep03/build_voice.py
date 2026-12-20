"""Assemble Ep 3 voice.wav + timing.json from the three ElevenLabs takes (one take per character, made 20 Dec)."""
import json, numpy as np, soundfile as sf, subprocess, os
R = "/home/claude/ep03/raw"; SR = 48000
def load(n):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{R}/{n}.mp3", "-ac", "1", "-ar", str(SR), f"/tmp/_{n}.wav"], check=True)
    return sf.read(f"/tmp/_{n}.wav", dtype="float32")[0]
A = {n: load(n) for n in ("narrator", "kade", "admiral")}
# (scene, speaker, file, src start, src end, gap before, text)
LINES = [
 ("hook",    "narrator", 0.08, 4.65, 0.30, "400 warships... One man. No weapon."),
 ("space",   "narrator", 5.59, 9.88, 0.45, "No helmet. In open space... breathing nothing."),
 ("surrender","admiral", 0.02, 3.85, 0.45, "Surrender, primate. Every gun is aimed at you."),
 ("engines", "kade",     0.12, 4.12, 0.55, "Your engines... your shields... your guns."),
 ("designed","kade",     5.07, 7.82, 0.50, "Who do you think... designed them?"),
 ("dark",    "narrator", 11.21, 14.50, 0.55, "400 ships went dark... at once."),
 ("garbage", "kade",     9.12, 12.95, 0.65, "You built your empire... from our garbage."),
 ("black",   "narrator", 15.52, 19.82, 0.60, "Except one ship. Black... older than all of them."),
 ("guns",    "narrator", 20.59, 25.55, 0.50, "Its guns were still on. Aimed at one man... with no weapon."),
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
