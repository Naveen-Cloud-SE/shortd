"""Narrate script.json line by line with Kokoro. Writes voice.wav and timing.json."""
import json, sys, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

d = sys.argv[1]
s = json.load(open(f"{d}/script.json"))
k = Kokoro("/home/claude/models/kokoro-v1.0.onnx", "/home/claude/models/voices-v1.0.bin")
gap = 0.35
out, timing, t = [], [], 0.25
sr = 24000
out.append(np.zeros(int(sr * 0.25), dtype=np.float32))
for ln in s["lines"]:
    a, sr = k.create(ln["text"], voice=s["voice"], speed=s.get("speed", 1.0), lang="en-us")
    a = a.astype(np.float32)
    dur = len(a) / sr
    timing.append({"scene": ln["scene"], "text": ln["text"], "start": t, "end": t + dur})
    out += [a, np.zeros(int(sr * gap), dtype=np.float32)]
    t += dur + gap
audio = np.concatenate(out)
audio = audio / max(1e-6, np.abs(audio).max()) * 0.9
sf.write(f"{d}/_voice_raw.wav", audio, sr)
semis = s.get("pitch_semitones", 3)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/_voice_raw.wav", "-af",
                f"rubberband=pitch={2 ** (semis / 12):.4f}:formant=shifted:pitchq=quality,highpass=f=90,"
                "equalizer=f=3000:t=q:w=1.2:g=1.5,loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", "24000", f"{d}/voice.wav"], check=True)
json.dump({"total": t + 0.6, "lines": timing}, open(f"{d}/timing.json", "w"), indent=1)
print(round(t + 0.6, 2), [round(x["end"] - x["start"], 2) for x in timing])
