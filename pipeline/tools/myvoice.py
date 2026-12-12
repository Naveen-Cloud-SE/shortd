"""Use Naveen's own recording as narration.
usage: python3 myvoice.py <short_folder> <recording file>
Cleans the recording (RNNoise + light denoise, EQ, compression, -14 LUFS), trims silence at the ends,
splits it into the script's lines at the longest pauses, and writes voice.wav + timing.json
in the same format tts.py writes. Ask Naveen to pause about one second between lines."""
import json, subprocess, sys, os, numpy as np, soundfile as sf

d, src = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
model = os.path.join(here, "sh.rnnn")
if not os.path.exists(model):
    subprocess.run(["curl", "-sfL", "-o", model,
                    "https://raw.githubusercontent.com/GregorR/rnnoise-models/master/somnolent-hogwash-2018-09-01/sh.rnnn"], check=True)
chain = (f"highpass=f=80,arnndn=m={model}:mix=0.95,afftdn=nf=-30:nr=12,"
         "equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
         "loudnorm=I=-14:TP=-1.5:LRA=7")
clean = f"{d}/_clean.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-af", chain, "-ar", "24000", clean], check=True)
a, sr = sf.read(clean)

# speech activity per 20 ms
w = int(sr * 0.02)
rms = np.array([np.sqrt(np.mean(a[i:i + w] ** 2)) for i in range(0, len(a) - w, w)])
db = 20 * np.log10(rms + 1e-9)
thr = max(np.percentile(db, 15) + 12, np.percentile(db, 90) - 30)
voiced = db > thr
idx = np.where(voiced)[0]
first, last = idx[0], idx[-1]
# pauses inside speech
pauses, i = [], first
while i <= last:
    if not voiced[i]:
        j = i
        while j <= last and not voiced[j]:
            j += 1
        pauses.append((j - i, i, j))
        i = j
    else:
        i += 1

s = json.load(open(f"{d}/script.json"))
n = len(s["lines"])
cuts = sorted(sorted(pauses, reverse=True)[:n - 1], key=lambda p: p[1])
if len(cuts) < n - 1:
    sys.exit(f"Found only {len(cuts) + 1} spoken parts for {n} lines - ask for a recording with clear pauses between lines.")
bounds = [first] + [p[1] + (p[2] - p[1]) // 2 for p in cuts] + [last + 1]
lead = 0.25
seg = a[max(0, first * w - int(0.05 * sr)): (last + 1) * w + int(0.15 * sr)]
off = first * w / sr - 0.05
out = np.concatenate([np.zeros(int(lead * sr)), seg])
timing = []
for k, ln in enumerate(s["lines"]):
    st = bounds[k] * w / sr - off + lead
    en = bounds[k + 1] * w / sr - off + lead
    if k < n - 1:  # end the line where its speech ends, not mid-pause
        en = cuts[k][1] * w / sr - off + lead
    timing.append({"scene": ln["scene"], "text": ln["text"], "start": st, "end": en})
sf.write(f"{d}/voice.wav", out, sr)
total = len(out) / sr + 0.6
json.dump({"total": total, "lines": timing, "voice": "naveen"}, open(f"{d}/timing.json", "w"), indent=1)
print(round(total, 2), [round(t["end"] - t["start"], 2) for t in timing])
