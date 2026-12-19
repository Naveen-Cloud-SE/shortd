"""Music + sound design for Never Wake the Humans (original, code-synthesized; derived from the AURA I music)."""
import json, subprocess, numpy as np, soundfile as sf
SR = 48000
rng = np.random.default_rng(3)
BPM = 128; B = 60 / BPM
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4); return np.fft.irfft(X * m, len(x))


def env(n, a, d, sustain=0.0):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * (sustain + (1 - sustain) * np.exp(-t / max(d, 1e-4)))


def hz(m): return 440 * 2 ** ((m - 69) / 12)


def add(buf, t0, x, g=1.0):
    i = int(t0 * SR); j = min(len(buf), i + len(x))
    if i < len(buf) and j > max(0, i): buf[max(0, i):j] += g * x[max(0, -i): j - i]


def saw(f, d, harm=14, det=0.0):
    t = np.arange(int(d * SR)) / SR; y = np.zeros_like(t)
    for k in range(1, harm + 1):
        y += np.sin(2 * np.pi * f * (1 + det) * k * t + k) / k
    return y


def choir(notes, d, a=1.0):
    y = sum(saw(hz(m), d, 18, det) for m in notes for det in (-0.004, 0.0, 0.005))
    y = bp(y, 250, 1400) * 0.6 + bp(y, 2200, 3200) * 0.25
    n = len(y); e = np.minimum(1, np.arange(n) / (0.9 * SR)) * np.minimum(1, (n - np.arange(n)) / (1.2 * SR))
    return y * e * a / (len(notes) * 3)


def bell(f, d=2.5):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 2) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 4)) * np.exp(-t * 1.6)


def kick808(d=0.9, f0=160, f1=42):
    t = np.arange(int(d * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 28)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2); return np.tanh(y * 2.2)


def bass808(m, d):
    t = np.arange(int(d * SR)) / SR; f = hz(m) * (1 + 1.5 * np.exp(-t * 40))
    return np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.2))


def clap(d=0.25):
    n = int(d * SR); y = bp(rng.normal(0, 1, n), 900, 6000); return y * env(n, 0.002, 0.06)


def hat(d=0.06):
    n = int(d * SR); y = bp(rng.normal(0, 1, n), 7000, 16000); return y * env(n, 0.001, 0.015)


def cowbell(m, d=0.35):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    y = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.48 * t))
    return bp(y, 400, 4000) * np.exp(-t * 9) * 0.5


def braam(d=3.0, root=26):
    t = np.arange(int(d * SR)) / SR
    y = sum(saw(hz(m), d, 30, det) for m in (root, root + 12, root + 19) for det in (-0.006, 0.006))
    y = lp(y, 900) + 0.3 * bp(y, 900, 2500)
    e = np.minimum(1, t / 0.06) * np.exp(-t * 0.9); return np.tanh(y * e * 0.9)


def boom(d=2.5):
    t = np.arange(int(d * SR)) / SR; f = 30 + 70 * np.exp(-t * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5)
    nz = lp(rng.normal(0, 1, len(t)), 400) * np.exp(-t * 3) * 0.6
    return np.tanh((s + nz) * 1.8)


def riser(d=3.0, lo=200, hi=4000):
    n = int(d * SR); t = np.arange(n) / SR; k = t / d
    nz = rng.normal(0, 1, n); out = np.zeros(n); seg = SR // 10
    for i in range(0, n, seg):  # stepwise rising band of noise
        c = lo * (hi / lo) ** (i / n); out[i:i + seg] = bp(nz[i:i + seg + 0], c * 0.6, c * 1.6)[: len(out[i:i + seg])]
    tone = np.sin(2 * np.pi * np.cumsum(80 + 600 * k ** 2) / SR) * 0.4
    return (out * 0.8 + tone) * k ** 2


def tick():
    n = int(0.05 * SR); return bp(rng.normal(0, 1, n), 2000, 8000) * env(n, 0.0005, 0.006)


def phonk(t0, t1, gain=1.0, bass_notes=(38, 38, 41, 36)):
    mel = [74, 74, 77, 74, 72, 74, 69, 72, 74, 74, 77, 79, 77, 74, 72, 69]
    bars = int((t1 - t0) / (4 * B)) + 1
    for bar in range(bars):
        tb = t0 + bar * 4 * B
        for s16 in range(16):
            ts = tb + s16 * B / 4
            if ts >= t1: return
            if s16 in (0, 10): add(BUF[0], ts, kick808(0.7), 0.75 * gain)
            if s16 in (0, 6, 10): add(BUF[0], ts, bass808(bass_notes[bar % 4], 0.5 if s16 else 0.9), 0.35 * gain)
            if s16 in (4, 12): add(BUF[0], ts, clap(), 0.35 * gain)
            if s16 % 2 == 0 or s16 in (13, 15): add(BUF[0], ts, hat(), 0.12 * gain)
            if s16 % 2 == 0: add(BUF[0], ts, cowbell(mel[(bar * 8 + s16 // 2) % 16]), 0.30 * gain)


BUF = [None]


def hiss(d=1.2):
    n = int(d * SR); return bp(rng.normal(0, 1, n), 1800, 9000) * env(n, 0.01, d / 3)


def metal(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t) for f in (1830, 2470, 3310, 4120)) * np.exp(-t * 6)
    return y * 0.25 + bp(rng.normal(0, 1, n), 3000, 9000) * env(n, 0.001, 0.15) * 0.6


def powerdown(d=1.0, f0=900, f1=60):
    t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - t / d) * 0.6


def alarm(reps=2):
    out = []
    for _ in range(reps): out += [saw(880, 0.25, 8) * 0.25, np.zeros(int(0.12 * SR))]
    return bp(np.concatenate(out), 300, 3000)


def lock_clunk():
    return np.tanh(kick808(0.5, 220, 60) * 1.5) * 0.8 + metal(0.5) * 0.4


def whoosh(): return riser(0.45, 400, 5000)[::-1] * 0.8


def hum(d, f=60):
    t = np.arange(int(d * SR)) / SR
    return lp(sum(np.sin(2 * np.pi * f * k * t * (1 + 0.003 * k)) / k for k in range(1, 6)), 400) * 0.3


def heartbeat():
    return np.concatenate([kick808(0.22, 80, 40), np.zeros(int(0.0 * SR)), kick808(0.4, 80, 40) * 0.7])


SFX = dict(hiss=hiss, metal=metal, powerdown=powerdown, alarm=alarm, lock=lock_clunk, whoosh=whoosh, boom=boom, braam=braam,
           tick=tick, bell=lambda: bell(hz(86), 2.5), heartbeat=heartbeat)


def build(D, drop, hard_cuts=(), card=None, extra=(), out="final.mp4", hum_until=None):
    tm = json.load(open(f"{D}/timing.json")); TOTAL = tm["total"]; Ls = {l["scene"]: l for l in tm["lines"]}
    N = int(TOTAL * SR) + SR; mus = np.zeros(N); sfx = np.zeros(N); BUF[0] = mus
    card = card if card is not None else tm["lines"][-1]["end"] + 0.15

    # series logo: cryo hiss + bell on frame 1
    add(sfx, 0.0, hiss(1.0), 0.6); add(mus, 0.0, bell(hz(74), 3.0), 0.35); add(mus, 0.0, boom(2.0), 0.6)
    # intro: low D-minor choir drone + heartbeat + sparse bells, tension riser into the drop
    pre = drop - 0.45
    prog = [(38, 45, 50), (34, 41, 46), (36, 43, 48), (33, 40, 45)]
    t = 0.3; i = 0
    while t < pre:
        d = min(3.75, pre - t + 0.3); add(mus, t, choir(list(prog[i % 4]), d), 0.8)
        for j, m in enumerate((74, 77, 81, 77)):
            tb = t + j * 0.94
            if tb < pre - 0.2: add(mus, tb, bell(hz(m), 1.8), 0.05)
        t += 3.75; i += 1
    for hb in np.arange(0.9, pre, 1.05): add(mus, hb, heartbeat(), 0.35)
    add(mus, max(0, pre - 2.6), riser(2.6, 150, 6000), 0.35)
    i0 = int(pre * SR); i1 = int(drop * SR); mus[i0:i1] *= np.linspace(1, 0, i1 - i0) ** 4  # hard silence before the drop
    # the drop
    add(mus, drop, braam(3.5, 26), 1.0); add(mus, drop, boom(2.5), 1.0); add(sfx, drop, boom(2.0), 0.5)
    phonk(drop + 0.02, card, 1.0, bass_notes=(38, 38, 41, 36))
    # end card hit
    add(mus, card, braam(2.5, 26), 0.6); add(mus, card, bell(hz(74), 2.5), 0.3); add(sfx, card, boom(2.0), 0.4)
    for sc in hard_cuts:
        if sc in Ls: add(sfx, Ls[sc]["start"] - 0.35, whoosh(), 0.45)
    for (tt, kind, g) in extra:
        clip = SFX[kind]() if callable(SFX[kind]) else SFX[kind]
        add(sfx, tt, clip, g)
    if hum_until: add(sfx, 0.0, hum(hum_until), 0.25)
    mus /= np.abs(mus).max() + 1e-9; sfx = np.clip(sfx, -1, 1)
    sf.write(f"{D}/_music.wav", (mus[: int(TOTAL * SR)] * 0.9).astype(np.float32), SR)
    sf.write(f"{D}/_sfx.wav", sfx[: int(TOTAL * SR)].astype(np.float32), SR)
    fc = ("[1:a]aresample=48000,apad[v];[2:a]volume=0.5[m];[3:a]volume=0.75[s];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=10:release=300[md];"
          "[v1]volume=1.2[vv];[vv][md][s]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=10[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/_video.mp4", "-i", f"{D}/voice.wav", "-i", f"{D}/_music.wav", "-i", f"{D}/_sfx.wav",
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{TOTAL:.2f}",
                    "-movflags", "+faststart", f"{D}/{out}"], check=True)
    print("mixed", out)
