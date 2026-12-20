"""tts_expr: tts_cast with per-line delivery (mystery, discovery, threat, confront, command): speed, pitch, gain, fx per line.
Multi-voice narration for cartoon episodes. Each line may set "speaker"; the "cast" block in script.json maps
speaker -> {voice, speed, pitch_semitones, fx}. Narrator defaults to the locked channel voice (am_puck, +3).
Writes voice.wav (mono 24 kHz, -14 LUFS) and timing.json (adds "speaker" per line).
usage: python3 tts_cast.py <folder>"""
import json, sys, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

d = sys.argv[1]
s = json.load(open(f"{d}/script.json"))
cast = {"narrator": {"voice": "am_puck", "speed": 1.0, "pitch_semitones": 3}}
PRESETS = json.load(open("/home/claude/tools/voices.json"))
for who, c in s.get("cast", {}).items():  # a cast entry may be a preset name ("sid") or a full dict
    cast[who] = dict(PRESETS[c]) if isinstance(c, str) else c
k = Kokoro("/home/claude/models/kokoro-v1.0.onnx", "/home/claude/models/voices-v1.0.bin")
SR = 24000
FX = {"": "",
      "phone": ",highpass=f=350,lowpass=f=3800,vibrato=f=7:d=0.08,aecho=0.8:0.6:18:0.25",
      "robot": ",flanger=delay=2:depth=2:regen=40:speed=0.6,aecho=0.8:0.5:12:0.3,equalizer=f=1800:t=q:w=1:g=3",
      "holo": ",chorus=0.5:0.9:25:0.2:0.25:2,aecho=0.8:0.4:45:0.12,highpass=f=120",
      "villain": ",aecho=0.8:0.6:30:0.35,equalizer=f=150:t=q:w=1:g=4",
      "warm": ",highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=4500:t=q:w=1.5:g=1.2,aecho=0.8:0.5:40:0.06",
      "bright": ",highpass=f=110,equalizer=f=3200:t=q:w=1.2:g=2",
      "sparkle": ",highpass=f=140,equalizer=f=4000:t=q:w=1.2:g=2.5,aecho=0.8:0.4:22:0.12",
      "bixy": ",highpass=f=150,flanger=delay=0.5:depth=0.6:speed=0.4:width=40,equalizer=f=4000:t=q:w=1.2:g=2",
      "well": ",highpass=f=90,lowpass=f=6000,aecho=0.8:0.7:90|180|270:0.35|0.22|0.12,equalizer=f=300:t=q:w=1:g=3",
      "epic": ",highpass=f=60,equalizer=f=110:t=q:w=1:g=4,equalizer=f=3000:t=q:w=1.5:g=1.5,aecho=0.8:0.55:70|140:0.16|0.08",
      "intimate": ",highpass=f=70,equalizer=f=220:t=q:w=1:g=3,equalizer=f=3500:t=q:w=1.4:g=2.5,aecho=0.8:0.4:25:0.05",
      "command": ",highpass=f=60,equalizer=f=140:t=q:w=1:g=4,equalizer=f=2500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3,aecho=0.8:0.45:40:0.10",
      "kade_close": ",highpass=f=60,equalizer=f=160:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1.3:g=2.5,aecho=0.8:0.35:18:0.10",
      "alien": ",flanger=delay=1.5:depth=1.5:regen=30:speed=0.5,aecho=0.8:0.5:14:0.25,equalizer=f=160:t=q:w=1:g=4,equalizer=f=1800:t=q:w=1:g=2",
      "memory": ",highpass=f=120,lowpass=f=7000,aecho=0.8:0.6:60|120:0.25|0.12,equalizer=f=2500:t=q:w=1.2:g=1.5"}


DELIV = {"mystery": dict(speed=0.95, pitch=0.0, gain=-3.5, fx="intimate"), "discovery": dict(speed=1.04, pitch=0.6, gain=-0.5, fx="epic"),
         "command": dict(speed=1.0, pitch=0.0, gain=1.0, fx="command"), "threat": dict(speed=0.94, pitch=-0.5, gain=1.5, fx="alien"),
         "confront": dict(speed=0.94, pitch=0.0, gain=2.5, fx="kade_close"), "cold": dict(speed=0.9, pitch=-0.3, gain=0.5, fx="kade_close")}


def say(text, c):
    v = c["voice"]
    if isinstance(v, dict):  # blend of Kokoro voices -> one style vector
        v = sum(w * k.get_voice_style(n) for n, w in v.items())
    a, sr = k.create(text, voice=v, speed=c.get("speed", 1.0), lang="en-us")
    sf.write("/tmp/_line.wav", a, sr)
    semis = c.get("pitch_semitones", 0)
    chain = f"rubberband=pitch={2 ** (semis / 12):.4f}:formant={c.get('formant', 'shifted')}:pitchq=quality,highpass=f=80" + FX[c.get("fx", "")]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_line.wav", "-af", chain, "-ar", str(SR), "-ac", "1", "/tmp/_line2.wav"], check=True)
    b, _ = sf.read("/tmp/_line2.wav", dtype="float32")
    e = np.abs(b) > 0.01  # trim edges
    if e.any():
        b = b[max(0, np.argmax(e) - 600): len(b) - np.argmax(e[::-1]) + 2400]
    return b / max(1e-6, np.abs(b).max()) * 0.9  # even out speakers before the final loudness pass


out, timing, t = [np.zeros(int(SR * 0.25), np.float32)], [], 0.25
for ln in s["lines"]:
    who = ln.get("speaker", "narrator")
    c = dict(cast[who]); dl = DELIV.get(ln.get("delivery", ""), {})
    c["speed"] = c.get("speed", 1.0) * dl.get("speed", 1.0) * ln.get("speed", 1.0)
    c["pitch_semitones"] = c.get("pitch_semitones", 0) + dl.get("pitch", 0) + ln.get("pitch", 0)
    if "fx" in dl: c["fx"] = dl["fx"]
    if "fx" in ln: c["fx"] = ln["fx"]
    a = say(ln.get("say", ln["text"]), c) * 10 ** ((dl.get("gain", 0) + ln.get("gain", 0)) / 20)  # "say" = phonetic spelling, captions keep "text"
    dur = len(a) / SR
    timing.append({"scene": ln["scene"], "text": ln["text"], "speaker": who, "start": t, "end": t + dur})
    gap = ln.get("gap", 0.35)
    out += [a, np.zeros(int(SR * gap), np.float32)]
    t += dur + gap
sf.write(f"{d}/_voice_raw.wav", np.concatenate(out), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/_voice_raw.wav", "-af",
                "equalizer=f=3000:t=q:w=1.2:g=1.5,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80,"
                "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), f"{d}/voice.wav"], check=True)
json.dump({"total": t + 0.8, "lines": timing}, open(f"{d}/timing.json", "w"), indent=1)
print(round(t + 0.8, 2), [(x["speaker"][:5], round(x["end"] - x["start"], 2)) for x in timing])
