"""Sound design + mix for 2090 Ep 2 v3: waves + night ambience, ship hum, beam, robot beeps, phone buzz,
alert sting, running footsteps, music (suspense -> tense -> chase -> cliffhanger) ducked under voice."""
import sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
from shortkit import make_music
from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone

D = "/home/claude/cine/ep2v3"; sr = 48000
tm = json.load(open(f"{D}/timing.json")); L = tm["lines"]; total = tm["total"]; n = int(total * sr)
T = lambda s: next(l for l in L if l["scene"] == s)
rng = np.random.default_rng(5); t = np.arange(n) / sr


def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr)
    m = np.clip((f - lo * 0.7) / (lo * 0.3 + 1e-9), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(X * m, len(x))


# ambience: slow waves + crickets, quieter in the memory and phone-screen shots
waves = band(rng.normal(0, 1, n), 200, 2500) * (0.55 + 0.45 * np.sin(2 * np.pi * t / 5.5) ** 2) * 0.012
crick = np.sin(2 * np.pi * 4400 * t) * (np.sin(2 * np.pi * 28 * t) > 0.6) * (np.sin(2 * np.pi * 0.9 * t) > 0) * 0.004
amb = waves + crick
lvl = np.ones(n)
for sc, g in (("recap", 0.35), ("msg", 0.2), ("end2", 0.4)):
    l = T(sc); i0 = int((l["start"] - 0.3) * sr); i1 = int((l["end"] + 0.3) * sr); lvl[i0:i1] = g
amb *= np.convolve(lvl, np.ones(4800) / 4800, mode="same")


def seg(mood, seed, t0, t1, gain):
    m = make_music(t1 - t0 + 0.5, sr, seed=seed, mood=mood)[: int((t1 - t0) * sr)]
    f = int(0.4 * sr); m[:f] *= np.linspace(0, 1, f); m[-f:] *= np.linspace(1, 0, f)
    out = np.zeros(n); i = int(t0 * sr); out[i:i + len(m)] = m[: n - i] * gain; return out


music = (seg("suspense", 11, 0, T("recap")["start"] - 0.2, 1.0) + seg("magic", 4, T("recap")["start"] - 0.4, T("beamdown")["start"], 0.7)
         + seg("magic", 17, T("beamdown")["start"] - 0.3, T("hide")["start"], 0.9) + seg("suspense", 23, T("hide")["start"] - 0.3, T("run")["start"] - 0.3, 0.9)
         + seg("bouncy", 8, T("run")["start"] - 0.3, T("end")["start"] - 0.2, 1.0) + seg("suspense", 29, T("end")["start"] - 0.3, total, 1.0))

sfx = np.zeros(n)
def put(t0, clip, g):
    i = int(t0 * sr); j = min(n, i + len(clip))
    if i < n: sfx[i:j] += g * clip[: j - i]
def tone(f, d, a=1.0, sweep=0.0):
    tt = np.arange(int(d * sr)) / sr; e = np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f + sweep * tt / d) / sr) * e * a

# ship hum fly-over + beam slam
m = int(3.6 * sr); tt = np.arange(m) / sr
hum = (np.sin(2 * np.pi * 70 * tt) + 0.6 * np.sin(2 * np.pi * 105 * tt) + 0.3 * np.sin(2 * np.pi * 141 * tt)) * np.minimum(1, tt / 1.2) * np.exp(-np.maximum(0, tt - 2.4) * 2)
put(0.0, hum * 0.10, 1.0); put(0.6, fx_whoosh(sr, 1.2), 0.7)
put(1.6, fx_thud(sr), 0.9); put(1.6, fx_rise(sr, 1.0), 0.5)
# beam shimmer during beamdown, Bolt's landing beep
put(T("beamdown")["start"] - 0.3, fx_rise(sr, 3.0), 0.35)
for k, f in enumerate((880, 1320, 1760)): put(T("hello")["start"] - 0.25 + 0.09 * k, tone(f, 0.08, 0.25), 1.0)
# hide: little whoosh as the phone goes behind her back
put(T("hide")["start"] + 0.2, fx_whoosh(sr, 0.6), 0.5)
# buzz: phone vibration pattern
bz = np.sign(np.sin(2 * np.pi * 150 * np.arange(int(0.35 * sr)) / sr)) * 0.5
bz = band(np.concatenate([bz, np.zeros(int(0.15 * sr))] * 3), 80, 900)
put(T("buzz")["start"] + 0.75, bz, 0.5)
# message: alert sting + hit on RUN
put(T("msg")["start"] - 0.3, np.concatenate([tone(988, 0.12, 0.3), tone(1319, 0.2, 0.3)]), 1.0)
put(T("msg")["end"] - 0.55, fx_thud(sr), 1.0); put(T("msg")["end"] - 0.6, fx_whoosh(sr, 0.8), 0.6)
# running feet on sand
for k in range(14): put(T("run")["start"] - 0.2 + 0.24 * k, band(rng.normal(0, 1, int(0.07 * sr)) * np.hanning(int(0.07 * sr)), 150, 1800), 0.25)
# chase: Bolt's thruster
m = int((T("chase")["end"] - T("chase")["start"] + 0.6) * sr)
put(T("chase")["start"] - 0.3, band(rng.normal(0, 1, m), 300, 3000) * np.hanning(m) * 0.05, 1.0)
# cliffhanger
put(T("end")["start"] - 0.35, fx_drone(sr, 2.6), 0.4); put(T("end2")["start"] - 0.3, fx_chime(sr), 0.5)

sf.write(f"{D}/_amb.wav", amb.astype(np.float32), sr); sf.write(f"{D}/_music.wav", music.astype(np.float32), sr); sf.write(f"{D}/_sfx.wav", sfx.astype(np.float32), sr)
fc = ("[1:a]aresample=48000,apad[v];[2:a]volume=0.24[m];[3:a]volume=0.8[s];[4:a]volume=1.0[am];"
      "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=350[md];"
      "[v1][md][s][am]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/_video.mp4", "-i", f"{D}/voice.wav", "-i", f"{D}/_music.wav", "-i", f"{D}/_sfx.wav", "-i", f"{D}/_amb.wav",
                "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.2f}",
                "-movflags", "+faststart", f"{D}/2090-ep2-bolt-v3.mp4"], check=True)
print("mixed", total)
