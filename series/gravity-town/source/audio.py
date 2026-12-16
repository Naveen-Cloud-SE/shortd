"""Sound design + mix for Gravity Town -> final.mp4 (needs _video.mp4, voice.wav, timing.json)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
import bluedoor as B

K.init(HERE)
SR = K.SR
L = {l["scene"]: l for l in K.L}
TAU_OFF = L["lift"]["start"] + 0.6
TAU_BACK = L["fall"]["start"] + 1.25
SIREN0 = L["siren"]["start"] + 1.6


def siren(d):
    tt = np.arange(int(d * SR)) / SR
    f = 700 + 380 * (0.5 - 0.5 * np.cos(2 * np.pi * tt / 1.6))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    env = np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.3)
    return K.band(x * env, 300, 3000) * 0.5


def crash(seed):
    th = B.fx_thud(SR); n = K.noise(0.35, 300, 4000, seed) * 0.5
    out = np.zeros(max(len(th), len(n))); out[:len(th)] += th; out[:len(n)] += n; return out


def splash(seed):
    return K.noise(0.9, 400, 6000, seed) * np.exp(-np.linspace(0, 4, int(0.9 * SR)))


cues = [
    (0.0, B.fx_rise(SR, 1.2), 0.5),
    (SIREN0, siren(TAU_OFF - SIREN0 - 0.2), 0.32),
    (TAU_OFF - 0.25, B.fx_whoosh(SR, 1.4), 0.9),
    (TAU_OFF, K.tone(220, 1.6, 0.4, sweep=660), 0.35),
    (L["float"]["start"] + 0.2, B.fx_chime(SR, 2.0, 1568), 0.25),
    (TAU_BACK - 0.15, K.tone(880, 0.7, 0.45, sweep=-700), 0.4),
    (L["science"]["start"] + 1.2, B.fx_rise(SR, 2.0), 0.55),
    (L["science"]["start"] + 1.3, K.buzz(2), 0.18),
    (5.6, B.fx_boing(SR), 0.35), (L["float"]["start"] + 2.9, B.fx_whoosh(SR, 0.8), 0.5),
    (L["twist"]["start"] + 1.4, B.fx_thud(SR), 0.9),
    (L["twist"]["start"] + 1.4, B.fx_drone(SR, 3.0), 0.5),
]
for i, dt in enumerate([0.75, 0.95, 1.05, 1.2, 1.35, 1.5, 1.7, 1.95]):  # things landing
    cues.append((TAU_BACK + dt, crash(i + 3), 0.75 - 0.05 * i))
for i, dt in enumerate([0.9, 1.3, 1.7]):
    cues.append((TAU_BACK + dt, splash(i + 20), 0.3))
T0 = L["twist"]["start"] + 1.4
for i in range(14):
    cues.append((SIREN0 + 0.3 + i * 0.16, K.noise(0.06, 200, 1500, 40 + i), 0.25))
music = [("magic", 3, 0.0, 7.3, 1.0), ("suspense", 5, 7.3, TAU_OFF, 0.9), ("magic", 9, TAU_OFF, TAU_BACK, 1.0),
         ("bouncy", 11, TAU_BACK + 2.0, T0, 0.85), ("suspense", 13, T0 + 0.3, K.TOTAL, 0.9)]
K.mix(music, cues, amb="town", amb_quiet=("float", "twist"), out_name="final.mp4")
