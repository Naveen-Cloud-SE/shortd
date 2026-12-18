"""Aura music + sound design for AURA I. Writes _music.wav, _sfx.wav, then mixes final.mp4."""
import json, subprocess, numpy as np, soundfile as sf
SR = 48000
D = "/home/claude/aura1"
tm = json.load(open(f"{D}/timing.json")); TOTAL = tm["total"]; Ls = {l["scene"]: l for l in tm["lines"]}
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(3)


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


mus = np.zeros(N); sfx = np.zeros(N)
BPM = 128; B = 60 / BPM
t_dam = Ls["dam"]["start"] - 0.3; t_aura_build = 18.9; t_drop = Ls["aura"]["end"] - 0.6
t_frozen = Ls["frozen"]["start"] - 0.3 - 0.4 + 0.4  # shot start
t_frozen = 22.69; t_stack = Ls["stack"]["start"] - 0.3; t_hill = Ls["hill"]["start"] - 0.3
t_flare = Ls["end"]["end"] - 0.3; t_card = Ls["end"]["end"] + 0.35

# --- title hit
add(mus, 0.05, braam(2.6, 26), 0.55); add(mus, 0.05, boom(2.0), 0.7)

# --- intro: dark choir pad + bell arp in D minor (0 -> dam)
prog = [(50, 53, 57), (46, 50, 53), (48, 52, 55), (45, 49, 52)]  # Dm Bb C A
t = 1.6; i = 0
while t < t_dam:
    ch = prog[i % 4]; d = 4 * B * 2
    add(mus, t, choir([m - 12 for m in ch] + [ch[0]], min(d + 0.8, t_dam - t + 0.5)), 0.9)
    for j, m in enumerate([ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12] * 4):
        tb = t + j * B / 2
        if tb < t_dam - 0.1: add(mus, tb, bell(hz(m), 1.6), 0.07)
    for b in range(0, 8, 2):
        tb = t + b * B
        if tb < t_dam: add(mus, tb, kick808(0.6, 90, 40), 0.25)  # heartbeat-like pulse
    t += d; i += 1

# --- dam: impact + taiko-like hits accelerating + riser into aura
add(mus, t_dam + 0.85, braam(2.5, 26), 0.6); add(sfx, t_dam + 0.8, boom(3.0), 0.9)
tb = t_dam + 0.9; gap = 0.5
while tb < t_aura_build:
    add(mus, tb, kick808(0.4, 120, 50), 0.55); add(mus, tb, clap(0.12), 0.08); tb += gap; gap = max(0.14, gap * 0.9)
add(mus, t_aura_build - 0.5, riser(t_drop - t_aura_build + 0.5, 150, 6000), 0.35)
add(mus, t_aura_build, choir([38, 45, 50, 53], t_drop - t_aura_build + 0.3), 1.3)

# --- THE DROP: braam + phonk 808 beat with cowbell melody
add(mus, t_drop, braam(3.5, 26), 0.9); add(mus, t_drop, boom(2.5), 0.9)


def phonk(t0, t1, gain=1.0, bass_notes=(38, 38, 41, 36)):
    mel = [74, 74, 77, 74, 72, 74, 69, 72, 74, 74, 77, 79, 77, 74, 72, 69]
    bars = int((t1 - t0) / (4 * B)) + 1
    for bar in range(bars):
        tb = t0 + bar * 4 * B
        for s16 in range(16):
            ts = tb + s16 * B / 4
            if ts >= t1: return
            if s16 in (0, 10): add(mus, ts, kick808(0.7), 0.75 * gain)
            if s16 in (0, 6, 10): add(mus, ts, bass808(bass_notes[bar % 4], 0.5 if s16 else 0.9), 0.35 * gain)
            if s16 in (4, 12): add(mus, ts, clap(), 0.35 * gain)
            if s16 % 2 == 0 or s16 in (13, 15): add(mus, ts, hat(), 0.12 * gain)
            if s16 % 2 == 0: add(mus, ts, cowbell(mel[(bar * 8 + s16 // 2) % 16]), 0.30 * gain)


phonk(t_drop + 0.0, t_frozen, 1.0)

# --- frozen: silence, sub drone + clock ticks + heartbeat
add(sfx, t_frozen, boom(2.0), 0.7)
dr = lp(saw(hz(26), t_stack - t_frozen + 0.5, 10), 200); dr *= np.minimum(1, np.arange(len(dr)) / (0.5 * SR)); add(mus, t_frozen, dr, 0.35)
tb = t_frozen + 0.3
while tb < t_stack:
    add(sfx, tb, tick(), 0.5); tb += 0.5
for hb in np.arange(t_frozen + 0.6, t_stack, 1.1):
    add(mus, hb, kick808(0.4, 80, 40), 0.4); add(mus, hb + 0.22, kick808(0.4, 80, 40), 0.3)

# --- stack: ticking accelerates, drums return and build
tb = t_stack; gap = 0.4
while tb < t_hill:
    add(sfx, tb, tick(), 0.55); tb += gap; gap = max(0.04, gap * 0.93)
phonk(t_stack + 0.3, t_hill - 0.2, 0.8)
add(mus, t_hill - 2.2, riser(2.2, 300, 7000), 0.3)

# --- hill: big resolving choir chord, then quiet pad through "who"
add(mus, t_hill, braam(3.0, 29), 0.45)
add(mus, t_hill, choir([41, 48, 53, 57, 60], Ls["who"]["end"] - t_hill + 0.6), 1.4)
for j, m in enumerate([65, 69, 72, 77, 72, 69] * 3):
    tb = t_hill + 0.6 + j * B
    if tb < Ls["who"]["end"]: add(mus, tb, bell(hz(m), 2.0), 0.06)

# --- end: low pulse under Ravi's line, then flare + final drop over end card
add(mus, Ls["who"]["end"], choir([38, 45, 50], t_flare - Ls["who"]["end"] + 0.3), 1.1)
add(mus, t_flare - 1.6, riser(1.6, 200, 5000), 0.3)
add(mus, t_flare, braam(3.5, 26), 1.0); add(mus, t_flare, boom(2.5), 0.9)
phonk(t_flare, TOTAL, 1.0)

# --- SFX: rain + water roar, thunder, whooshes
n = len(sfx); tt = np.arange(n) / SR
rain_n = bp(rng.normal(0, 1, n), 1500, 9000) * 0.03
roar = lp(np.cumsum(rng.normal(0, 1, n)) * 0.02, 300); roar -= lp(roar, 20); roar = roar / (np.abs(roar).max() + 1e-9) * 0.35
m_rain = ((tt > t_dam) & (tt < t_frozen)) | ((tt > t_hill) & (tt < Ls["who"]["end"]))
m_roar = np.clip((tt - (t_dam + 0.9)) / 1.0, 0, 1) * (tt < t_frozen) + 0.5 * ((tt > t_hill) & (tt < t_hill + 4))
sm = np.ones(4800) / 4800
sfx += rain_n * np.convolve(m_rain.astype(float), sm, "same") + roar * np.convolve(m_roar, sm, "same")
for th in (t_dam + 0.8, t_dam + 2.5):
    add(sfx, th, lp(rng.normal(0, 1, int(2.5 * SR)), 600) * env(int(2.5 * SR), 0.01, 0.7), 0.5)
for wt in (t_dam, Ls["kid"]["start"] - 0.3, t_frozen, Ls["who"]["start"] - 0.3):  # whoosh on hard cuts
    w = riser(0.45, 400, 5000)[::-1] * 0.8; add(sfx, wt - 0.05, w, 0.5)
add(sfx, t_card, boom(2.0), 0.5)

mus /= np.abs(mus).max() + 1e-9; sfx = np.clip(sfx, -1, 1)
sf.write(f"{D}/_music.wav", (mus[: int(TOTAL * SR)] * 0.9).astype(np.float32), SR)
sf.write(f"{D}/_sfx.wav", sfx[: int(TOTAL * SR)].astype(np.float32), SR)
fc = ("[1:a]aresample=48000,apad[v];[2:a]volume=0.55[m];[3:a]volume=0.7[s];"
      "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=4:attack=10:release=300[md];"
      "[v1]volume=1.15[vv];[vv][md][s]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=10[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/_video.mp4", "-i", f"{D}/voice.wav", "-i", f"{D}/_music.wav", "-i", f"{D}/_sfx.wav",
                "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{TOTAL:.2f}",
                "-movflags", "+faststart", f"{D}/AURA_I_The_One_Second_Man.mp4"], check=True)
print("done")
