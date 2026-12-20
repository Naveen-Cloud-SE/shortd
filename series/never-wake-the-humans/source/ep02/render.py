"""Never Wake the Humans, Part 2: One Question. Built on the Ep 1 Lego master (render_v9) - same sets, lighting, grade and captions.
Voices: ElevenLabs v4 takes (narrator Mark Vale, Kade Jacob L., captain Branok), assembled by build_voice.py."""
import sys, os, math, random, subprocess
sys.path.insert(0, "/home/claude/tools"); sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import numpy as np, cv2, cairocffi as cairo
import v3kit as K
from v3kit import sm, lerp, W, H
D = os.path.dirname(os.path.abspath(__file__))
K.init(D)
import nwkit as N
import brick3d as B
from brick3d import Ry, Rx, Rz, I3

T = K.T; TOTAL = K.TOTAL; FPS = 30
GREY = (0.40, 0.43, 0.48); DGREY = (0.20, 0.22, 0.26); MID = (0.28, 0.31, 0.36); BLK = (0.05, 0.055, 0.07)
TEAL = (0.20, 0.95, 1.0); EBLUE = (0.25, 0.55, 1.0); ICE = (0.80, 0.95, 1.0); RED = (1.0, 0.12, 0.10); RUST = (0.60, 0.32, 0.16); WARM_PR = (1.0, 0.64, 0.26); ORANGE = (1.0, 0.55, 0.15)
CAPT_PLATE = (0.75, 0.12, 0.10); CAPT_SEAM = (0.30, 0.95, 1.0)



def vl(a, b, k): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * k
def step(t, fps=12): return math.floor(t * fps) / fps


# ------------------------------------------------------------------ sets
def floor(S, x0, x1, z0, z1, col=DGREY, step_=4):
    for x in range(x0, x1, step_):
        for z in range(z0, z1, step_): S.plate((x + step_ / 2 - 0.5, 0, z + step_ / 2 - 0.5), step_, step_, col)


def pod(S, pos, open_k=0.0, eye=0.0, sleeper=True, frost=1.0, alarm=0.0, t=0.0, blink=1.0, label=True, kade_kw=None, clamp=None):
    p = np.asarray(pos, float); rng = random.Random(int(p[0] * 7 + p[2] * 3))
    S.brick(p, 4, 4, GREY, h=0.8)
    for dx, dz in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6)):
        S.boxp(p + (dx, 4.4, dz), (0.8, 7.2, 0.8), GREY)
        S.boxp(p + (dx, 4.4, dz + 0.41), (0.12, 6.0, 0.02), TEAL if dz > 0 else WARM_PR, emit=1.2)          # light strips on the columns
    S.brick(p + (0, 8.0, 0), 4, 4, MID, h=1.2)
    S.boxp(p + (0, 4.4, -1.6), (2.4, 7.2, 0.3), (0.10, 0.16, 0.20))
    S.boxp(p + (0, 4.4, -1.42), (1.8, 6.4, 0.05), (0.70, 0.46, 0.22), emit=0.42 + 0.25 * open_k)    # glowing back wall
    if alarm > 0:  # rotating red beacon on the roof
        S.cylp(p + (0, 9.55, 0), (0.9, 0.7, 0.9), RED, emit=1.0 + 2.0 * alarm * (0.5 + 0.5 * math.sin(t * 9)))
        S.glow(p + (0, 9.6, 0), 3.0, RED, alarm * (0.5 + 0.5 * math.sin(t * 9)))
    for i in range(4): S.boxp(p + (-1.2 + 0.8 * i, 1.0, 2.02), (0.5, 0.2, 0.05), RED if alarm > 0 and i % 2 else TEAL, emit=1.5)
    if sleeper:
        kw = dict(look=dict(frost=False), eye=eye, blink=blink, emotion="sleep" if blink >= 0.9 else "stern")
        if kade_kw: kw.update(kade_kw)
        B.fig(S, p + (0, 0.8, 0), **kw)
    dy = 7.0 * sm(open_k); door = p + (0, dy, 1.75)
    for (ox, oy, sx, sy) in ((0, 1.3, 3.2, 1.0), (0, 7.6, 3.2, 0.8), (-1.35, 4.4, 0.5, 5.6), (1.35, 4.4, 0.5, 5.6)):
        S.boxp(door + (ox, oy, 0), (sx, sy, 0.35), (0.62, 0.68, 0.74))
    if clamp is not None:  # locking clamps either side of the door, retract outwards
        for side in (-1, 1):
            cp = p + (side * (1.85 + 0.9 * clamp), 4.4, 2.05)
            S.boxp(cp, (0.7, 1.6, 0.7), MID); S.boxp(cp + (-side * 0.36, 0, 0), (0.06, 1.2, 0.5), RED if clamp > 0.05 else TEAL, emit=1.6)
    if frost > 0:
        for k in range(26):
            fx = rng.uniform(-1.5, 1.5); fy = rng.choice((rng.uniform(0.9, 2.2), rng.uniform(6.6, 8.0), rng.uniform(1, 8)))
            if abs(fx) < 1.0 and 2.2 < fy < 6.6: fx = math.copysign(rng.uniform(1.1, 1.5), fx)
            S.cylp(door + (fx, fy, 0.25), (0.28, 0.08, 0.28), (0.50, 0.57, 0.63), Rx(1.5708))
    if label:
        for i in range(3): S.boxp(door + (-0.5 + 0.5 * i, 1.3, 0.2), (0.3, 0.5, 0.05), WARM_PR, emit=1.6)
    S.glow(p + (0, 4.4, 2.2), 4.0, TEAL, 0.2)


def hall(S, z0=-90, z1=16, lights=1.0, alarm=0.0, t=0.0, rows_x=(-7, 7)):
    floor(S, -13, 13, z0, z1, DGREY)
    for z in range(z0, z1, 2):  # glowing guide lines in the floor
        for x in (-3.2, 3.2):
            S.boxp((x, 0.42, z), (0.32, 0.08, 1.9), (1.0, 0.52, 0.16), emit=0.95 * lights)
            if z % 6 == 0: S.glow((x, 0.6, z), 1.6, (1.0, 0.50, 0.15), 0.18 * lights)
    for x in rows_x:
        for z in range(z0 + 6, z1, 6):
            pod(S, (x, 0.4, z), sleeper=True, frost=0.8, alarm=alarm, t=t + z * 0.1, label=False)
        S.boxp((x * 1.62, 7, (z0 + z1) / 2), (0.8, 14, z1 - z0), (0.12, 0.14, 0.18))          # side walls
        for z in range(z0, z1, 3): S.boxp((x * 1.62 - math.copysign(0.42, x), 10.5, z), (0.05, 0.3, 2.2), WARM_PR if (z // 3) % 2 else TEAL, emit=1.0 * lights)
        for z in range(z0 + 3, z1, 6): S.boxp((x * 1.62 - math.copysign(0.42, x), 2.2, z), (0.05, 0.25, 1.2), (1.0, 0.70, 0.35), emit=0.9 * lights)   # low bronze wall lamps
    for z in range(z0, z1, 12):
        S.boxp((0, 13, z), (8, 0.3, 0.6), TEAL, emit=1.3 * lights); S.glow((0, 12.8, z), 3, TEAL, 0.25 * lights)
        S.__dict__.setdefault('beams', []).append((np.array([0, 12.7, z]), np.array([0, 0.5, z + 1.5]), 3.0, 8.0,
                                                   tuple(vl(TEAL, (1.0, 0.35, 0.3), 0.5 * alarm)), 0.075 * lights))
        if alarm > 0: S.glow((0, 12.5, z + 6), 5, RED, 0.6 * alarm * (0.5 + 0.5 * math.sin(t * 9 + z)))


def vault(S, pos, s=1.0, runes=1.0, t=0.0):
    p = np.asarray(pos, float)
    for a in (0, 1.0472, 2.0944): S.boxp(p, (12 * s, 34 * s, 6.93 * s), (0.08, 0.09, 0.11), Ry(a))
    rng = random.Random(3)
    for k in range(80):
        a = rng.choice((0, 1.0472, -1.0472)); R = Ry(a)
        y = rng.uniform(-15, 15) * s; x = rng.uniform(-2.5, 2.5) * s
        S.boxp(p + R @ np.array([x, y, 6.0 * s]), (0.5 * s, 0.9 * s, 0.1), TEAL, R, emit=runes * (0.9 + 0.9 * math.sin(t * 2 + k) ** 2))
    for k in range(6):
        a = k * 1.0472; S.stud(p + (math.cos(a) * 3.5 * s, 17 * s, math.sin(a) * 3.5 * s), (0.08, 0.09, 0.11), r=1.6 * s)
    S.glow(p, 22 * s, TEAL, 0.12)


EARTH = None


def earth(S, c, R=16):
    global EARTH
    if EARTH is None:
        rng = random.Random(5); EARTH = []
        for x in range(-R, R + 1):
            for y in range(-R, R + 1):
                for z in range(-R, R + 1):
                    d = math.sqrt(x * x + y * y + z * z)
                    if R - 1 < d <= R:
                        sea = math.sin(x * 0.35) + math.cos(z * 0.3 + y * 0.2) > 0.4
                        g = (0.24, 0.30, 0.40) if sea else rng.choice(((0.52, 0.53, 0.55), (0.42, 0.43, 0.46), (0.34, 0.35, 0.38)))
                        EARTH.append(((x, y, z), g, y > 0 and y * y > 0.4 * d * d))
    c = np.asarray(c, float)
    for (x, y, z), g, top in EARTH:
        S.boxp(c + (x, y, z), (1.0, 1.0, 1.0), g)
        if top: S.stud(c + (x, y + 0.5, z), g)


def ship(S, pos, yaw=0.0, eng=1.0, sc=1.0):
    p = np.asarray(pos, float); R = Ry(yaw)
    def b(off, size, col, emit=0.0): S.boxp(p + R @ (np.array(off) * sc), np.array(size) * sc, col, R, emit)
    b((0, 0, 0), (2.4, 1.6, 7), RUST); b((0, 0.9, -0.5), (1.6, 0.6, 3), (0.50, 0.28, 0.15)); b((0, 0.6, 3.2), (1.4, 0.8, 1.2), (0.7, 0.9, 1.0), 0.5)
    b((-2.0, -0.2, -1), (2.0, 0.4, 3.2), (0.45, 0.25, 0.13)); b((2.0, -0.2, -1), (2.0, 0.4, 3.2), (0.45, 0.25, 0.13))
    b((0, 0, -3.7), (1.6, 1.0, 0.4), ORANGE, 2.4 * eng); S.glow(p + R @ (np.array([0, 0, -4.2]) * sc), 2.6 * sc, ORANGE, 0.9 * eng)
    for i in range(3): S.stud(p + R @ (np.array([0, 0.8, -1.5 + 1.0 * i]) * sc), RUST)


def warship(S, pos, sc=1.0, lit=1.0):
    """Black brick warship flying toward +z: blue window strips, engine block at the back, engine trail."""
    p = np.asarray(pos, float); R = Ry(-math.pi / 2)
    def b(off, size, col, emit=0.0): S.boxp(p + R @ (np.array(off) * sc), np.array(size) * sc, col, R, emit)
    b((0, 0, 0), (6, 1.2, 2.2), (0.06, 0.07, 0.09)); b((2.8, 0, 0), (1.6, 0.6, 1.2), (0.06, 0.07, 0.09)); b((-0.5, 0.8, 0), (2.4, 0.5, 1.2), (0.08, 0.09, 0.11))
    hv = int(abs(p[0] * 7.3 + p[1] * 3.1 + p[2] * 1.7) * 10) % 10
    WIN = FL_AMBER if hv < 5 else (FL_CRIMSON if hv < 8 else FL_BLUE)       # mostly amber, some crimson, a few electric blue
    for i in range(4): b((-2 + i * 1.2, 0, 1.12), (0.4, 0.3, 0.05), WIN, 2.0 * lit); b((-2 + i * 1.2, 0, -1.12), (0.4, 0.3, 0.05), WIN, 2.0 * lit)
    b((-3.05, 0, 0), (0.1, 0.8, 1.6), FL_ENG, 2.8 * lit)
    eng = p + R @ (np.array([-3.3, 0, 0]) * sc)
    if lit > 0.02:
        S.glow(eng, 2.5 * sc, FL_ENG, 0.6 * lit)
        S.__dict__.setdefault('beams', []).append((eng, eng + np.array([0, 0, -14 * sc]), 1.0 * sc, 0.1, (1.0, 0.62, 0.25), 0.35 * lit))


# ------------------------------------------------------------------ cameras / grades
HALL_CAM = dict(amb=(0.22, 0.25, 0.30), keyc=(1.05, 1.08, 1.12), rimc=(0.25, 0.85, 1.0), fogc=(0.02, 0.06, 0.09), fogd=0.010, bright=1.08,
                sky_top=(0.02, 0.05, 0.08), sky_bot=(0.01, 0.03, 0.05), stars=0.0)
ALARM_CAM = dict(HALL_CAM, rimc=(1.0, 0.18, 0.12), fogc=(0.08, 0.02, 0.03), keyc=(1.0, 0.95, 0.95))
SPACE_CAM = dict(amb=(0.10, 0.10, 0.16), key=(1.0, 0.35, 0.25), keyc=(1.25, 1.0, 0.80), rim=(-0.6, 0.3, -1.0), rimc=(0.35, 0.65, 1.0),
                 fogd=0.0015, fogc=(0.02, 0.01, 0.05), sky_top=(0.07, 0.03, 0.14), sky_bot=(0.01, 0.03, 0.09), stars=1.2, bright=1.05)
G_ICE = ((0.02, 0.04, 0.06), (1.05, 1.05, 1.0), (1.08, 1.12, 1.18), 1.15)
G_HALL = ((0.03, 0.05, 0.07), (1.08, 1.06, 1.02), (1.12, 1.15, 1.18), 1.18)
G_SPACE = ((0.03, 0.01, 0.06), (1.0, 1.0, 1.05), (1.15, 1.05, 1.15), 1.25)
G_RED = ((0.06, 0.02, 0.03), (1.06, 1.0, 1.0), (1.18, 1.05, 1.05), 1.15)
G_KADE = ((0.02, 0.03, 0.05), (1.10, 1.06, 1.02), (1.15, 1.12, 1.15), 1.12)


# ------------------------------------------------------------------ v8 colour: Naveen's palette, relit + graded scene by scene
def hx(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
AMBER, CRIMSON, BURG, NAVY, BRONZE, IVORY = map(hx, ("#FFC247", "#D94832", "#641B35", "#101B35", "#D49A55", "#F5E3BE"))
FL_AMBER = (1.0, 0.72, 0.22); FL_CRIMSON = (1.0, 0.22, 0.14); FL_BLUE = (0.30, 0.55, 1.0); FL_ENG = (1.0, 0.62, 0.22)
TXT_HI = AMBER; TXT_MAIN = IVORY
def mul(c, k): return tuple(x * k for x in c)
LIGHT = {   # per-scene light rig: warm golden key, navy ambient (never grey), amber/red rims, cyan kept as practicals only
    "open":   dict(keyc=(1.12, 0.90, 0.58), amb=(0.50, 0.38, 0.24), rimc=(1.0, 0.66, 0.30), fogc=(0.04, 0.05, 0.10)),     # opening, sleeping human
    "vault":  dict(keyc=(1.22, 1.00, 0.70), amb=(0.12, 0.15, 0.27), rimc=(0.25, 0.80, 1.0), fogc=(0.03, 0.05, 0.11)),     # corridor: navy + cyan, warm key
    "space":  dict(keyc=(1.35, 1.02, 0.58), amb=(0.10, 0.11, 0.22), rimc=(1.0, 0.45, 0.25), sky_top=(0.07, 0.09, 0.20), sky_bot=(0.02, 0.03, 0.09), fogc=(0.03, 0.04, 0.10)),
    "pod":    dict(keyc=(1.45, 1.10, 0.62), amb=(0.14, 0.10, 0.16), rimc=(1.0, 0.30, 0.18), fogc=(0.06, 0.02, 0.05)),     # gold + burgundy + red
    "alarm":  dict(keyc=(1.30, 1.04, 0.70), amb=(0.12, 0.11, 0.20), rimc=(1.0, 0.24, 0.15), fogc=(0.05, 0.03, 0.08)),
    "face":   dict(keyc=(1.22, 1.04, 0.80), amb=(0.11, 0.13, 0.25), rimc=(1.0, 0.22, 0.14), fogc=(0.06, 0.03, 0.08)),     # confrontation
}
LOOK = {    # per-scene grade: navy shadow floor (no crushed blacks), warm highlight roll, contrast, saturation
    "open":  dict(sh=NAVY, hi=(1.05, 1.00, 0.90), con=0.12, sat=1.20, ex=1.10),
    "vault": dict(sh=NAVY, hi=(1.07, 1.00, 0.90), con=0.11, sat=1.30, ex=1.12),
    "space": dict(sh=NAVY, hi=(1.06, 1.00, 0.90), con=0.12, sat=1.35, ex=1.08),
    "pod":   dict(sh=BURG, hi=(1.07, 0.99, 0.86), con=0.12, sat=1.22, ex=1.14),
    "alarm": dict(sh=NAVY, hi=(1.07, 0.99, 0.86), con=0.12, sat=1.22, ex=1.12),
    "face":  dict(sh=NAVY, hi=(1.05, 1.00, 0.92), con=0.11, sat=1.12, ex=1.08),
}
SCENE = dict(sh_eye="open", sh_pullback="open", sh_title="vault", sh_space="space", sh_ship="space", sh_crew="vault", sh_captain="vault",
             sh_open="pod", sh_wake="pod", sh_trooper="alarm", sh_dark="alarm", sh_grave="face", sh_react="face", sh_silence="face",
             sh_kneel="face", sh_kneel_ecu="face", sh_tease="space")
_LUTS = {}
def look_lut(name):
    if name in _LUTS: return _LUTS[name]
    L = LOOK[name]; x = np.arange(256) / 255.0; out = []
    for ch in range(3):
        y = np.clip(x * L["ex"], 0, 1)
        y = y - L["con"] * np.sin(2 * np.pi * y) / (2 * np.pi) * 2.2           # S-curve: contrast without clipping
        y = y + 0.55 * L["sh"][ch] * (1 - y) ** 4                                 # coloured shadow floor: detail kept, never pure black
        y = y * (1 + (L["hi"][ch] - 1) * y ** 2)                                  # warm highlight roll
        y = 1 - (1 - np.clip(y, 0, 1.2)) ** 1.0 if False else y
        y = np.where(y > 0.92, 0.92 + (1 - np.exp(-(y - 0.92) * 8)) * 0.08 / 1.0, y)   # soft shoulder: no blown gold
        out.append(np.clip(y * 255, 0, 255).astype(np.uint8))
    _LUTS[name] = out; return out
def colour_grade(img, name):
    lut = look_lut(name)
    out = np.dstack([cv2.LUT(img[..., i], lut[i]) for i in range(3)])
    hsv = cv2.cvtColor(out, cv2.COLOR_RGB2HSV)
    s_ = hsv[..., 1].astype(np.float32); v_ = hsv[..., 2].astype(np.float32); h_ = hsv[..., 0]
    k = LOOK[name]["sat"] - 1
    s_ = s_ * (1 + k * (1 - s_ / 255) ** 0.8)                                     # vibrance: boosts muted colours, protects neon
    red = ((h_ < 12) | (h_ > 165)).astype(np.float32)
    s_ = s_ * (1 + 0.15 * red); v_ = v_ * (1 - 0.06 * red)                          # deeper, richer reds / burgundy
    hsv[..., 1] = np.clip(s_, 0, 255).astype(np.uint8); hsv[..., 2] = np.clip(v_, 0, 255).astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)



def walkp(t, sp=8.0, amp=0.5):
    a = math.sin(t * sp) * amp; return dict(legL=a, legR=-a, armL=-a * 0.8, armR=a * 0.8)


EYE_POD = np.array([0, 0.4, 6.0])               # pod 001
KZ = 9.2


def idle(t, talk=0.0, blink_every=2.7, seed=0.0):
    ph = (t + seed) % blink_every
    return dict(headY=0.07 * math.sin(t * 0.9 + seed), headX=0.03 * math.sin(t * 1.3 + seed) - 0.05 * talk,
                tilt=0.025 * math.sin(t * 0.7 + seed), blink=1.0 if ph < 0.09 else (0.5 if ph < 0.13 else 0.0))


# ------------------------------------------------------------------ Ep 2 timing (from timing.json)
L_ = {l["scene"]: l for l in K.L}
tCHAIR = T("chair")["start"] - 0.15
tINSIDE = T("locks")["start"] + 2.45          # "...from the INSIDE."
tOURS = T("reveal")["start"] + 2.93           # "We locked OURSELVES in."
tFLEET = T("fleet")["start"] - 0.15
tWAR = T("fleet")["start"] + 0.97             # "FOUR HUNDRED warships"
tWHO = T("fleet")["start"] + 4.6              # "...who didn't ask where he was."
tCARD = T("fleet")["end"] + 0.45
SEAT = np.array([0.0, 0.4, 0.0])             # chair base on the bridge
SIT = dict(legL=-1.5, legR=-1.5, armL=-0.75, armR=-0.75)
KADE_SIT = SEAT + (0, 0.62, 0.15)            # minifig root when seated (hips on the cushion)
CAPT = np.array([-4.6, 0.4, 6.2])            # salvage captain on the bridge


# ------------------------------------------------------------------ bridge set: the salvage ship's command deck
def chair(S, p, turn=0.0):
    p = np.asarray(p, float); R = Ry(turn)
    def b(off, size, col, emit=0.0): S.boxp(p + R @ np.array(off), size, col, R, emit)
    S.cylp(p + (0, 0.6, 0), (1.2, 1.2, 1.2), (0.10, 0.10, 0.12))
    b((0, 1.75, 0.0), (4.0, 0.8, 3.6), CAPT_PLATE); b((0, 2.25, 0.0), (3.4, 0.25, 3.0), (0.55, 0.09, 0.08))           # red seat, cushion
    b((0, 4.9, -1.55), (4.0, 5.6, 0.7), CAPT_PLATE); b((0, 4.9, -1.18), (2.6, 4.4, 0.06), (0.55, 0.09, 0.08))       # tall back
    b((0, 7.9, -1.55), (2.6, 0.5, 0.7), (0.10, 0.10, 0.12)); b((0, 7.0, -1.16), (1.6, 0.12, 0.05), AMBER, 1.6)      # crest light
    for sx in (-2.15, 2.15):
        b((sx, 2.9, 0.1), (0.7, 0.5, 3.0), (0.10, 0.10, 0.12)); b((sx, 3.2, 1.2), (0.5, 0.06, 0.6), AMBER, 1.4)   # armrests + buttons


def bridge(S, t=0.0, view=1.0, ships=0.0, lt_ships=0.0, alarm=0.0):
    floor(S, -18, 18, -14, 22, (0.09, 0.10, 0.14))
    for z in range(-12, 22, 4):
        S.boxp((0, 0.42, z), (0.3, 0.06, 3.6), AMBER, emit=0.8)
    for sx in (-1, 1):  # side consoles with glowing screens
        for z in (2, 7, 12):
            S.brick((sx * 9.5, 0.4, z), 3, 4, (0.12, 0.13, 0.17), h=2.4)
            S.boxp((sx * 8.6, 3.4, z), (0.2, 1.6, 3.2), (0.10, 0.11, 0.14), Rz(sx * 0.5))
            S.boxp((sx * 8.45, 3.45, z), (0.05, 1.2, 2.6), FL_AMBER if z != 7 else (0.3, 0.8, 1.0), Rz(sx * 0.5), emit=1.5 + 0.4 * math.sin(t * 3 + z))
            S.glow((sx * 8.3, 3.6, z), 2.5, FL_AMBER, 0.25)
        S.boxp((sx * 15, 7, 4), (0.8, 14, 36), (0.10, 0.11, 0.15))
        for z in range(-12, 22, 3): S.boxp((sx * 14.55, 11.0, z), (0.05, 0.3, 2.2), WARM_PR, emit=0.9)
    # the big window: a black frame with struts, space beyond
    for x in (-14, -7, 0, 7, 14): S.boxp((x, 7.5, -14), (0.8, 13, 0.8), (0.12, 0.13, 0.17))
    S.boxp((0, 1.4, -14), (30, 2.0, 1.0), (0.12, 0.13, 0.17)); S.boxp((0, 13.6, -14), (30, 1.4, 1.0), (0.12, 0.13, 0.17))
    if view > 0:
        earth(S, (12, -40, -190)); vault(S, (12, -3, -190), 0.9, t=t)
    if ships > 0:
        rng = random.Random(21)
        for i in range(60):
            p = np.array([rng.uniform(-90, 90), rng.uniform(-10, 60), rng.uniform(-260, -90)])
            warship(S, p + (0, 0, 6 * lt_ships), sc=rng.uniform(1.4, 2.6), lit=ships * sm((lt_ships - rng.uniform(0, 0.8)) / 0.2))
    chair(S, SEAT)


BRIDGE_CAM = dict(HALL_CAM, amb=(0.22, 0.22, 0.30), rimc=(1.0, 0.55, 0.25), fogc=(0.03, 0.03, 0.08), fogd=0.004, stars=1.0,
                  sky_top=(0.04, 0.04, 0.12), sky_bot=(0.01, 0.02, 0.07))


def kade_seated(S, t, talk_who="kade", emotion="determined", headY=0.0, eye=0.0, mouth=None, gaze=(0.0, 0.0)):
    tk = K.talk(talk_who, t) if talk_who else 0.0; iv = idle(t, tk)
    B.fig(S, KADE_SIT, **SIT, eye=eye, emotion=emotion, talk=tk, headY=headY + iv["headY"], headX=iv["headX"], tilt=iv["tilt"],
          blink=iv["blink"], gaze=gaze, mouth=mouth)


def captain(S, t, lean=0.0, flick=True, down=0.0):
    tk = K.talk("captain", t)
    fl = 0.35 + 0.65 * (1 if math.sin(t * 37) > 0.25 else 0) if flick else 1.0
    B.alien(S, CAPT + (0.5 * lean, 0, -0.9 * lean), yaw=2.49, rifle=False, armR=-0.5 - 0.3 * lean, armL=-0.35, seam=CAPT_SEAM, plate=CAPT_PLATE,
            visor=fl * (1.0 + 0.3 * tk), visor_h=lerp(0.8, 0.45, down) - 0.15 * tk, headX=0.25 * down - 0.08 * tk, tilt=-0.06, shoulder=(0, -0.05 * down, 0))


def troopers(S, t, z0=12.0):
    for i, (x, z, yaw) in enumerate(((5.5, z0, -2.6), (7.5, z0 + 3, -2.8))):
        B.alien(S, (x, 0.4, z), yaw=yaw, armR=-0.4, light=0.0, visor=0.45, headX=0.18)


# ------------------------------------------------------------------ shots
def sh_empty(t, lt, d):
    """Cold open: Pod 001 standing open and empty, steam still curling, a dead rifle on the floor."""
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.35, t=t, lights=0.6)
    pod(S, EYE_POD, open_k=1.0, sleeper=False, frost=0, alarm=0.35, t=t)
    S.boxp((2.0, 0.65, 12.0), (0.5, 0.5, 3.2), (0.10, 0.10, 0.12), Ry(0.6))
    q = sm(lt / d)
    cam = dict(ALARM_CAM, eye=vl((1.4, 3.0, 22.0), (0.5, 4.6, 15.5), q), tgt=vl((0, 4.6, 6), (0, 4.8, 6), q), fov=40, shadow_c=(0, 0, 8), shadow_r=16)
    return dict(S=S, cam=cam, focus=0.45, grade=G_RED, tilt=0.4, steam=0.4 * (1 - q * 0.6), glow=0.4, cap="bottom", dust=0.35)


def sh_walk(t, lt, d):
    """He walks out between the frozen troopers. Eyes forward. He never looks around."""
    S = B.Scene(); hall(S, z0=-40, z1=60, alarm=0.3, t=t, lights=0.6)
    pod(S, EYE_POD, open_k=1.0, sleeper=False, frost=0, alarm=0.3, t=t)
    z = KZ + 2.6 + 1.9 * lt
    B.fig(S, (0, 0.4, z), eye=0.35, emotion="determined", gaze=(0, 0), headY=0.0, **walkp(t, 6, 0.42))
    for i, (x, zz, yaw) in enumerate(((-3.6, 16.5, 1.9), (3.6, 17.5, -1.9), (-3.4, 21.5, 2.2), (3.4, 22.5, -2.2))):
        B.alien(S, (x, 0.4, zz), yaw=yaw + 0.4 * sm((lt - 0.3 - i * 0.25) / 0.3) * (1 if x < 0 else -1), armR=-0.35, light=0.0, visor=0.5,
                headX=0.1, legL=-0.15 * sm((lt - 0.5 - i * 0.2) / 0.3))
    cam = dict(ALARM_CAM, eye=(0.6, 3.2, z + 7.5), tgt=(0, 4.2, z), fov=40, shadow_c=(0, 0, z), shadow_r=16, amb=(0.24, 0.24, 0.30))
    return dict(S=S, cam=cam, focus=0.48, grade=G_RED, tilt=0.45, glow=0.4, cap="bottom", dust=0.3)


def sit_k(t): return sm((t - tCHAIR - 0.55) / 0.7)


def sh_chair(t, lt, d):
    """The bridge. He turns his back to the crew and sits in the captain's chair, as if he always had."""
    S = B.Scene(); bridge(S, t=t); troopers(S, t); captain(S, t, flick=False)
    k = sit_k(t)
    if k <= 0:   # walking the last steps to the chair, from behind it
        z = lerp(-4.5, -1.6, sm(lt / 0.55))
        B.fig(S, (0, 0.4, z), yaw=math.pi, eye=0.3, emotion="determined", **walkp(t, 6, 0.4))
    else:        # one smooth turn-and-sit
        yaw = lerp(math.pi, 0.0, sm(k / 0.6)); root = vl((0, 0.4, -1.0), KADE_SIT, k)
        B.fig(S, root, yaw=yaw, eye=0.3, emotion="determined", legL=lerp(0, SIT["legL"], k), legR=lerp(0, SIT["legR"], k),
              armL=lerp(0, SIT["armL"], k), armR=lerp(0, SIT["armR"], k), headY=0.0)
    q = sm(lt / d)
    cam = dict(BRIDGE_CAM, eye=vl((3.0, 3.0, 13.0), (1.4, 3.8, 9.5), q), tgt=vl((0, 4.4, -0.5), (0, 4.6, 0.3), q), fov=44, shadow_c=(0, 0, 3), shadow_r=18)
    return dict(S=S, cam=cam, focus=0.47, grade=G_HALL, tilt=0.4, glow=0.4, cap="bottom", dust=0.25)


KC = ((0.9, 5.4, 9.0), (0.05, 5.0, 0.3), 30)   # Kade seated: medium close-up
KC2 = ((0.5, 5.45, 6.6), (0.03, 5.25, 0.3), 27)


def kcam(base, **kw): e, g, f = base; return dict(BRIDGE_CAM, eye=e, tgt=g, fov=f, shadow_c=(0, 0, 1), shadow_r=10, **kw)


def sh_ask(t, lt, d):
    S = B.Scene(); bridge(S, t=t); captain(S, t, flick=False)
    kade_seated(S, t, gaze=(-0.5, 0), headY=-0.12)
    e, g, f = KC; q = sm(lt / d)
    return dict(S=S, cam=kcam((vl(e, (0.4, 5.5, 5.8), q), g, f)), focus=0.42, grade=G_KADE, tilt=0.45, glow=0.35, cap="bottom", dust=0.25)


def sh_answer(t, lt, d):
    """The captain answers. His visor flickers and narrows; his head drops."""
    S = B.Scene(); bridge(S, t=t); kade_seated(S, t, talk_who=None, headY=-0.12)
    q = sm(lt / d); captain(S, t, down=q)
    cam = dict(BRIDGE_CAM, eye=vl((0.4, 6.8, -0.2), (-0.2, 6.9, 0.6), q), tgt=CAPT + (0, 5.8, 0), fov=52, shadow_c=CAPT, shadow_r=12)
    return dict(S=S, cam=cam, focus=0.38, grade=G_RED, tilt=0.45, cap="bottom", dust=0.3)


def sh_forgot(t, lt, d):
    S = B.Scene(); bridge(S, t=t); captain(S, t, down=1.0)
    kade_seated(S, t, headY=lerp(-0.12, 0.18, sm(lt / 0.8)), gaze=(0.4, 0.1))
    e, g, f = KC; q = sm(lt / d)
    return dict(S=S, cam=kcam(cam_lerp((e, g, f), KC2, q)), focus=0.42, grade=G_KADE, tilt=0.45, glow=0.35, cap="bottom", dust=0.25)


def sh_what(t, lt, d):
    """'Forgotten... what?' Over Kade's shoulder, the captain leans in despite himself."""
    S = B.Scene(); bridge(S, t=t); kade_seated(S, t, talk_who=None, headY=0.1)
    q = sm(lt / d); captain(S, t, lean=q, down=1 - q)
    cam = dict(BRIDGE_CAM, eye=vl((-4.4, 6.6, -0.4), (-4.2, 6.8, 0.6), q), tgt=CAPT + (0.3, 5.8, -0.6), fov=50, shadow_c=(-2, 0, 3), shadow_r=12)
    return dict(S=S, cam=cam, focus=0.42, grade=G_RED, tilt=0.5, cap="bottom", dust=0.3)


def cam_lerp(a, b, k): return vl(a[0], b[0], k), vl(a[1], b[1], k), lerp(a[2], b[2], k)


def sh_locks(t, lt, d):
    """The slowest push of the episode, into his eyes. On 'INSIDE' his eye flares."""
    S = B.Scene(); bridge(S, t=t); captain(S, t, lean=1.0)
    flare = 0.8 * math.exp(-max(0, t - tINSIDE) * 2.5) if t > tINSIDE else 0.0
    kade_seated(S, t, eye=0.35 + flare, headY=lerp(0.1, 0.0, sm(lt / 1.0)), gaze=(0, 0))
    q = sm(min(t, tINSIDE + 0.3) - (tINSIDE - (lt)), ) if False else sm(lt / (tINSIDE + 0.3 - (t - lt)))
    ECU = ((0.25, 5.45, 4.2), (0.06, 5.35, 0.3), 24)
    return dict(S=S, cam=kcam(cam_lerp(KC2, ECU, q)), focus=0.42, grade=G_KADE, tilt=0.25, glow=0.35 + 0.2 * flare, cap="bottom",
                fps=24 if t > tINSIDE else 12)


def sh_door(t, lt, d):
    """Inside the vault: the great door, and every locking bar is on OUR side of it."""
    S = B.Scene(); hall(S, z0=-54, z1=20, lights=0.85, t=t)
    S.boxp((0, 9, -58), (26, 18, 2.0), (0.10, 0.11, 0.14))
    for i, y in enumerate((3.0, 6.5, 10.0, 13.5)):
        slam = sm((lt - 0.25 - i * 0.18) / 0.12)
        S.boxp((lerp(-20, 0, slam), y, -56.6), (22, 1.5, 1.4), (0.36, 0.38, 0.42))
        for k in range(-5, 6): S.boxp((lerp(-20, 0, slam) + k * 2.0, y, -55.85), (0.9, 1.3, 0.06), CRIMSON if k % 2 else AMBER, emit=0.9)
    for x in (-11.5, 11.5): S.boxp((x, 9, -56.8), (1.6, 17, 1.6), (0.22, 0.24, 0.28))
    S.glow((0, 8, -55), 12, AMBER, 0.25)
    q = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0.6, 5.5, -22), (0.4, 6.5, -30), q), tgt=(0, 8.0, -57), fov=50, shadow_c=(0, 0, -50), shadow_r=20, fogd=0.006)
    return dict(S=S, cam=cam, focus=0.5, grade=G_HALL, tilt=0.35, glow=0.4, cap="bottom", dust=0.3)


def sh_rows(t, lt, d):
    """We locked OURSELVES in: a high crane over endless rows of sleeping humans."""
    S = B.Scene(); hall(S, z0=-110, z1=20, lights=1.0, t=t)
    q = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0, 9, 18), (0, 16, 26), q), tgt=(0, 2, -40), fov=48, shadow_c=(0, 0, -20), shadow_r=40, fogd=0.006)
    return dict(S=S, cam=cam, focus=0.55, grade=G_HALL, tilt=0.45, glow=0.45, cap="bottom", dust=0.3)


SHIPS = None
def sh_fleet(t, lt, d):
    """Hundreds of warships drop out of the dark over Earth and the vault."""
    global SHIPS
    if SHIPS is None:
        rng = random.Random(9)
        SHIPS = [((rng.uniform(-110, 110), rng.uniform(10, 90), rng.uniform(-300, -30)), rng.uniform(0.8, 1.8), rng.uniform(0, 1.0)) for _ in range(380)]
        SHIPS += [((rng.choice((-1, 1)) * rng.uniform(9, 22), rng.uniform(22, 44), rng.uniform(-90, -50)), rng.uniform(1.3, 2.0), rng.uniform(0.3, 0.9)) for _ in range(20)]
        SHIPS[0] = ((-6.0, 30.0, -32.0), 1.7, 0.0)
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    v = 7.0; lw = t - tWAR + 0.3
    for i, (p, sc, dl) in enumerate(SHIPS):
        on = sm((lw - 0.05) / 0.1) if i == 0 else sm((lw - 0.25 - dl * 0.8) / 0.12)
        warship(S, np.array(p) + (0, 0, v * lt), sc=sc, lit=on)
    k = sm((lt - 0.3) / (d - 0.3))
    lead = np.array(SHIPS[0][0]) + (0, 0, v * lt)
    eye = vl(lead + (3.0, 2.2, -13.0), (24, 62, -330), k ** 0.85)
    tgt = vl(lead + (0.0, 0.5, 8.0), (0, 14, 0), k)
    cam = dict(SPACE_CAM, eye=eye, tgt=tgt, fov=lerp(42, 50, k), shadow_r=90, far=1400, fogd=0.0011, fogc=(0.04, 0.03, 0.10))
    return dict(S=S, cam=cam, focus=0.5, grade=G_SPACE, tilt=0.15, cap="bottom", haze=k)


def sh_final(t, lt, d):
    """Back on the bridge: the window behind him fills with engine light. He doesn't turn around."""
    S = B.Scene(); bridge(S, t=t, ships=1.0, lt_ships=lt + 1.0); captain(S, t, down=1.0)
    kade_seated(S, t, talk_who=None, eye=0.45, mouth="smirk" if t > tWHO + 0.6 else None, gaze=(0, 0))
    q = sm(lt / max(0.1, tCARD - (t - lt)))
    cam = dict(BRIDGE_CAM, eye=vl((0.8, 4.6, 11.5), (0.45, 5.0, 8.6), q), tgt=(0.03, 5.6, -2.0), fov=42, shadow_c=(0, 0, 1), shadow_r=12, far=900)
    return dict(S=S, cam=cam, focus=0.42, grade=G_KADE, tilt=0.35, glow=0.6, cap="bottom", fps=12)


SHOTS = [(0.0, sh_empty), (2.75, sh_walk), (tCHAIR, sh_chair), (T("ask")["start"] - 0.2, sh_ask), (T("answer")["start"] - 0.2, sh_answer),
         (T("forgot")["start"] - 0.2, sh_forgot), (T("what")["start"] - 0.15, sh_what), (T("locks")["start"] - 0.25, sh_locks),
         (T("reveal")["start"] - 0.25, sh_door), (tOURS - 0.15, sh_rows), (tFLEET, sh_fleet), (tWHO - 0.25, sh_final)]
DISSOLVE = {tCHAIR: 0.3, T("reveal")["start"] - 0.25: 0.35, tWHO - 0.25: 0.3}
SCENE = dict(sh_empty="alarm", sh_walk="alarm", sh_chair="face", sh_ask="face", sh_answer="alarm", sh_forgot="face", sh_what="alarm",
             sh_locks="face", sh_door="vault", sh_rows="open", sh_fleet="space", sh_final="face")




def shot_at(t):
    i = max(j for j, (s0, _) in enumerate(SHOTS) if s0 <= t + 1e-6)
    s0, fn = SHOTS[i]; s1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    return fn, s0, s1


CACHE = {}


def project(VP, p):
    q = VP @ np.array([*p, 1.0])
    if q[3] <= 0.05: return None
    return (q[0] / q[3] * 0.5 + 0.5) * W, (1 - (q[1] / q[3] * 0.5 + 0.5)) * H


def sharpen(img):
    return cv2.addWeighted(img, 1.75, cv2.GaussianBlur(img, (0, 0), 1.1), -0.75, 0)


def gl_frame(t, idx=None):
    if idx is None:
        fn, s0, s1 = shot_at(t)
    else:
        s0, fn = SHOTS[idx]; s1 = SHOTS[idx + 1][0]
    r = fn(t, t - s0, s1 - s0)
    ta = step(t, r.get("fps", 12)); key = (fn.__name__, s0, ta)
    if key in CACHE: return CACHE[key]
    r = fn(ta, ta - s0, s1 - s0)
    sc_ = SCENE[fn.__name__]
    r["cam"].update(LIGHT[sc_]); r["scene"] = sc_
    img, glows, VP = B.render(r["S"], **r["cam"])
    r["VP"] = VP
    out = (sharpen(colour_grade(B.post(img, r["focus"], tilt=0.0, bloom=0.35, grade=None), sc_)), glows, r, fn)   # HD pass: no tilt-shift blur, light bloom
    if len(CACHE) > 3: CACHE.clear()
    CACHE[key] = out
    return out


def base_frame(t):
    """The rendered picture, with a dissolve from the previous shot across location changes."""
    img, glows, r, fn = gl_frame(t)
    for b0, dur in DISSOLVE.items():
        if b0 <= t < b0 + dur:
            i = [j for j, (s0, _) in enumerate(SHOTS) if abs(s0 - b0) < 1e-6][0]
            prev = gl_frame(t, i - 1)[0]; k = sm((t - b0) / dur)
            img = cv2.addWeighted(prev, 1 - k, img, k, 0)
    return img, glows, r, fn


# ------------------------------------------------------------------ overlays
def frost_overlay(c, t, a):
    rng = random.Random(4)
    for i in range(60):
        x = rng.uniform(0, W); y = rng.uniform(0, H)
        if 260 < x < 820 and 500 < y < 1300: continue
        K.glow(c, x, y, rng.uniform(80, 220), (1.0, 0.90, 0.72), a * rng.uniform(0.12, 0.3))


def cracks(c, t, dt):
    if dt is None or dt < 0 or dt > 1.6: return
    k = sm(dt / 0.1); a = 1.0 - sm((dt - 0.6) / 1.0)
    rng = random.Random(11); c.set_line_cap(1)
    for i in range(9):
        ang = rng.uniform(0, 6.28); x, y = W / 2 + 30, H * 0.46; ln = rng.uniform(380, 760) * k
        c.move_to(x, y)
        for s_ in range(6):
            ang += rng.uniform(-0.5, 0.5); x += math.cos(ang) * ln / 6; y += math.sin(ang) * ln / 6; c.line_to(x, y)
        c.set_source_rgba(0.9, 0.98, 1.0, 0.85 * a); c.set_line_width(4); c.stroke()


def steam(c, t, a):
    if a <= 0: return
    rng = random.Random(2)
    for i in range(34):
        x = W / 2 + rng.uniform(-420, 420) + math.sin(t * 2 + i) * 40; y = H * 0.55 + rng.uniform(-500, 500) - (t * 60 + i * 30) % 300
        K.glow(c, x, y, rng.uniform(180, 380), (1.0, 0.86, 0.66) if i % 3 else (1.0, 0.45, 0.30), a * rng.uniform(0.12, 0.28))


def jet(c, t, x, y, a):
    if a <= 0.01: return
    rng = random.Random(int(t * 24))
    for i in range(14):
        u = i / 14; px = x + rng.uniform(-30, 30) * (1 + u * 3); py = y - u * 520 + rng.uniform(-20, 20)
        K.glow(c, px, py, 60 + 160 * u, (1.0, 0.90, 0.72), a * (0.55 - 0.35 * u))


def sparks(c, t):
    rng = random.Random(int(t * 30))
    for i in range(40):
        x = 540 + rng.uniform(-260, 260); y = 700 + rng.uniform(-200, 220)
        c.set_source_rgba(1, rng.uniform(0.55, 0.9), 0.3, rng.uniform(0.5, 1)); c.arc(x, y, rng.uniform(2, 6), 0, 6.3); c.fill()
    K.glow(c, 540, 700, 300, (1, 0.6, 0.2), 0.45)


def zap(c, t, x, y, age):
    """Electric short-out at a rifle: forked arcs, a spark burst, a blue-white flash."""
    if age > 0.55: return
    a = 1 - sm(age / 0.55); rng = random.Random(int(t * 30) + int(x))
    N.add_glow(c, x, y, 230 * (1 + age * 2), (1.0, 0.55, 0.15), 1.0 * a)
    c.set_line_cap(1)
    for k in range(5):
        ang = rng.uniform(0, 6.28); px, py = x, y; c.move_to(px, py)
        for s_ in range(5):
            ang += rng.uniform(-0.9, 0.9); px += math.cos(ang) * 62; py += math.sin(ang) * 62; c.line_to(px, py)
        c.set_source_rgba(1.0, 0.85 if k % 2 else 0.55, 0.35 if k % 2 else 0.2, a); c.set_line_width(5); c.stroke()
    for k in range(34):
        ang = rng.uniform(0, 6.28); dist = age * rng.uniform(260, 700)
        c.set_source_rgba(1, rng.uniform(0.45, 0.85), 0.15, a); c.arc(x + math.cos(ang) * dist, y + math.sin(ang) * dist + 300 * age * age, rng.uniform(2, 5), 0, 6.3); c.fill()


def shockwave(c, x, y, age):
    if age is None or age < 0 or age > 0.6: return
    k = sm(age / 0.6); a = 1 - k
    for i, (rr, w) in enumerate(((1500 * k, 34 * a + 3), (1100 * k, 14 * a + 2))):
        c.set_source_rgba(1.0, 0.70, 0.30, 0.75 * a); c.set_line_width(w); c.arc(x, y, max(1, rr), 0, 6.3); c.stroke()
    N.add_glow(c, x, y, 500, (1.0, 0.62, 0.25), 0.8 * a)


def beam(c, VP, p0, p1, w0, w1, col, a):
    ends = []
    for p, w in ((p0, w0), (p1, w1)):
        l_ = project(VP, np.asarray(p) - (w / 2, 0, 0)); r_ = project(VP, np.asarray(p) + (w / 2, 0, 0))
        if l_ is None or r_ is None: return
        ends.append((l_, r_))
    (a0, b0), (a1, b1) = ends
    cx0, cy0 = (a0[0] + b0[0]) / 2, (a0[1] + b0[1]) / 2; cx1, cy1 = (a1[0] + b1[0]) / 2, (a1[1] + b1[1]) / 2
    if max(abs(cx0), abs(cx1), abs(cy0), abs(cy1)) > 6000: return
    g = cairo.LinearGradient(cx0, cy0, cx1, cy1); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.move_to(*a0); c.line_to(*b0); c.line_to(*b1); c.line_to(*a1); c.close_path(); c.set_source(g); c.fill()


def haze(c, k):
    if k <= 0: return
    for i, (y, col) in enumerate(((1250, (0.85, 0.55, 0.25)), (1500, (0.55, 0.15, 0.25)), (900, (0.2, 0.3, 0.7)))):
        g = cairo.LinearGradient(0, y - 260, 0, y + 260); g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(0.5, *col, 0.10 * k); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.rectangle(0, y - 260, W, 520); c.fill()


def ornament(c, y, a, w=220):
    c.set_source_rgba(0.85, 0.95, 1.0, 0.85 * a); c.set_line_width(3)
    c.move_to(W / 2 - w, y); c.line_to(W / 2 - 24, y); c.move_to(W / 2 + 24, y); c.line_to(W / 2 + w, y); c.stroke()
    c.move_to(W / 2, y - 14); c.line_to(W / 2 + 14, y); c.line_to(W / 2, y + 14); c.line_to(W / 2 - 14, y); c.close_path()
    c.set_source_rgba(*TEAL, a); c.fill()


tTITLE = tCHAIR + 0.35
def title_card(c, t):
    lt = t - tTITLE
    if lt < 0 or lt > 2.4: return
    a = sm(lt / 0.1) * (1 - sm((lt - 2.0) / 0.4)); s = lerp(1.25, 1.0, sm(lt / 0.2))
    c.save(); c.translate(W / 2, 330); c.scale(s, s); c.translate(-W / 2, -330)
    g = cairo.LinearGradient(0, 200, 0, 470); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.45 * a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.rectangle(0, 200, W, 270); c.fill()
    N.cinzel(c, "NEVER WAKE THE HUMANS", W / 2, 300, 62, a=a, fill=TXT_MAIN, glow_a=0.5)
    ornament(c, 340, a, 180)
    N.cinzel(c, "PART 2 \u00b7 ONE QUESTION", W / 2, 405, 48, a=a, fill=TXT_HI, glow_a=0.3)
    c.restore()


# sentence captions on a rounded pill, placed away from faces: "bottom" (above the Shorts UI) or "top" (below the header)
KEYW = {"001...", "WHERE", "CAPTAIN'S", "HIS.", "ASLEEP?", "ELEVEN...", "THOUSAND", "FORGOTTEN.", "WHAT?", "LOCKED...", "INSIDE.",
        "JAILED", "OURSELVES", "400", "WARSHIPS", "ONE", "MAN..."}
CAP_HIDE = [(tCARD - 0.1, TOTAL + 1)]


_WT = {}
def word_times(l, words):
    """Word onsets spread over the moments the voice is actually sounding, so pauses don't push highlights early."""
    key = (l["scene"], len(words))
    if key in _WT: return _WT[key]
    f0, f1 = int(l["start"] * K.FPS), int(l["end"] * K.FPS)
    env = K.ENV[f0:f1]; act = [f0 + i for i, e in enumerate(env) if e > 0.12] or list(range(f0, f1))
    wts = [len(w) + 2 for w in words]; tot = sum(wts); acc = 0; out = []
    for w_ in wts:
        out.append(act[min(len(act) - 1, int(len(act) * acc / tot))] / K.FPS); acc += w_
    _WT[key] = out; return out


def wrap(words, maxc=16):
    lines = [[]]
    for w in words:
        if lines[-1] and len(" ".join(lines[-1] + [w])) > maxc: lines.append([])
        lines[-1].append(w)
    return lines


def rrect(c, x, y, w, h, r):
    c.new_path(); c.arc(x + w - r, y + r, r, -1.5708, 0); c.arc(x + w - r, y + h - r, r, 0, 1.5708)
    c.arc(x + r, y + h - r, r, 1.5708, 3.1416); c.arc(x + r, y + r, r, 3.1416, 4.7124); c.close_path()


def captions(c, t, where):
    if any(a <= t < b for a, b in CAP_HIDE): return
    for l in K.L:
        if not (l["start"] - 0.05 <= t < l["end"] + 0.25): continue
        lt = t - l["start"]; a = sm((lt + 0.05) / 0.12) * (1 - sm((t - l["end"] - 0.1) / 0.15))
        allw = l["text"].upper().split(); wt_all = word_times(l, allw)
        cuts = [0] + [i + 1 for i, w in enumerate(allw[:-1]) if w.endswith((".", "?", "!")) and not w.endswith("...")] + [len(allw)]
        if len(allw) <= 7: cuts = [0, len(allw)]
        ci = max(j for j in range(len(cuts) - 1) if wt_all[cuts[j]] - 0.08 <= t or j == 0)
        words = allw[cuts[ci]:cuts[ci + 1]]; wt = wt_all[cuts[ci]:cuts[ci + 1]]; lines = wrap(words)
        size = 86; lh = 102
        c.select_font_face("Cinzel", 0, 1); c.set_font_size(size)
        widths = [c.text_extents(" ".join(lw))[4] for lw in lines]
        rise = (1 - a) * 16
        y0 = (1560 - (len(lines) - 1) * lh) if where == "bottom" else 330
        y0 += rise
        bw = max(widths) + 70; bx = W / 2 - 12 - bw / 2; by = y0 - size * 0.95; bh = (len(lines) - 1) * lh + size * 1.35
        rrect(c, bx, by, bw, bh, 26); c.set_source_rgba(0.0, 0.02, 0.04, 0.58 * a); c.fill()
        idx = 0
        for li, lw in enumerate(lines):
            x = W / 2 - 12 - widths[li] / 2; y = y0 + li * lh
            for w in lw:
                on = t >= wt[min(idx, len(wt) - 1)]; key = w.strip(",") in KEYW
                col = TXT_MAIN if l["speaker"] == "kade" else ((1.0, 0.78, 0.5) if l["speaker"] == "captain" else (1, 1, 1))
                if key: col = TXT_HI if l["speaker"] != "kade" else (1.0, 1.0, 1.0)
                aw = a * (1.0 if on else 0.75)
                c.move_to(x, y); c.text_path(w); c.set_source_rgba(0.01, 0.02, 0.04, aw); c.set_line_width(size * 0.12); c.set_line_join(1); c.stroke_preserve()
                c.set_source_rgba(*col, aw); c.fill()
                if key and on: N.add_glow(c, x + c.text_extents(w)[4] / 2, y - size * 0.35, size * 1.1, col, 0.22 * a)
                x += c.text_extents(w + " ")[4]; idx += 1


def end_card(c, t):
    lt = t - tCARD
    if lt < 0: return
    a = sm(lt / 0.06); s = lerp(1.22, 1.0, sm(lt / 0.16))
    c.set_source_rgba(0, 0, 0, 0.45 * a); c.paint()
    c.save(); c.translate(W / 2, 760); c.scale(s, s); c.translate(-W / 2, -760)
    N.cinzel(c, "LOCKED", W / 2, 690, 170, a=a, fill=(1, 1, 1), glow_a=0.6)
    N.cinzel(c, "FROM THE INSIDE.", W / 2, 840, 92, a=a, fill=TXT_MAIN, glow_a=1.0)
    ornament(c, 905, a, 270)
    c.restore()
    N.cinzel(c, "WHY WOULD WE LOCK OURSELVES IN?", W / 2, 1060, 42, a=0.85 * sm((lt - 0.6) / 0.3), fill=(0.86, 0.92, 0.96), glow_a=0)
    N.cinzel(c, "COMMENT BELOW", W / 2, 1115, 36, a=0.7 * sm((lt - 0.8) / 0.3), fill=(0.80, 0.86, 0.9), glow_a=0)
    N.cinzel(c, "PART 3", W / 2, 1400, 70, a=sm((lt - 1.2) / 0.15), fill=TXT_HI, glow_a=0.6)
    N.cinzel(c, "400 WARSHIPS. ONE MAN.", W / 2, 1500, 62, a=sm((lt - 1.5) / 0.15), fill=(1, 1, 1), glow_a=0.4)
    N.cinzel(c, "TOMORROW \u00b7 6 PM", W / 2, 1590, 46, a=sm((lt - 1.9) / 0.2), fill=TXT_HI, glow_a=0)


def glitch(bgra, amt):
    if amt <= 0: return bgra
    out = bgra.copy(); sh = int(14 * amt)
    out[..., 2] = np.roll(bgra[..., 2], sh, axis=1); out[..., 0] = np.roll(bgra[..., 0], -sh, axis=1)
    return out


def frame(t):
    img, glows, r, fn = base_frame(t)
    bgra = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_RGB2BGRA))
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); VP = r["VP"]
    c.set_operator(cairo.OPERATOR_ADD)
    for (x, y, rr, col, a) in glows:
        if -300 < x < W + 300 and -300 < y < H + 300: K.glow(c, x, y, max(10, min(rr, 320)), col, 0.3 * a * r.get('glow', 1.0))
    for (p0, p1, w0, w1, col, a) in getattr(r["S"], "beams", []): beam(c, VP, p0, p1, w0, w1, col, a)
    if r.get("haze"): haze(c, r["haze"])
    if fn is not sh_fleet: N.particles(c, t, 0.6 * r.get("dust", 0.25), n=40, seed=8, col=(1.0, 0.82, 0.52), rise=12)
    if r.get("steam"): steam(c, t, r["steam"])
    c.set_operator(cairo.OPERATOR_OVER)
    K.flash(c, t, tINSIDE, col=(0.8, 0.95, 1.0), dur=0.14, a=0.5)
    K.flash(c, t, tOURS - 0.15, col=(1, 0.85, 0.6), dur=0.12, a=0.35)
    K.flash(c, t, tWAR - 0.05, col=(1, 0.66, 0.3), dur=0.18, a=0.55)
    K.flash(c, t, tCARD, col=(1, 1, 1), dur=0.1, a=0.55)
    K.vignette(c, 0.38)
    title_card(c, t); captions(c, t, r.get("cap", "bottom")); end_card(c, t)
    surf.flush()
    return bgra


# ------------------------------------------------------------------ audio: original score (Naveen's Ep 1 tracks aren't in this workspace) + synced sound design
def audio():
    import nwmusic as M, soundfile as sf
    SR = 48000; N_ = int((TOTAL + 1) * SR)
    mus = np.zeros(N_, np.float32); sfx = np.zeros(N_, np.float32)
    def add(buf, t0, x, g=1.0):
        i0 = int(t0 * SR); n = min(len(x), len(buf) - i0)
        if n > 0: buf[i0:i0 + n] += np.asarray(x[:n], np.float32) * g
    def pad(notes, t0, t1, g):
        d = t1 - t0; x = M.choir([M.hz(m) for m in notes], d) if True else None
        n = len(x); fade = np.minimum(1, np.minimum(np.arange(n) / (0.8 * SR), (n - np.arange(n)) / (0.8 * SR))); add(mus, t0, x * fade, g)
    # score: D minor drone bed, rising with the reveal, then the fleet theme
    add(mus, 0.0, M.hum(tCHAIR + 1.0, 36.7), 0.5)
    pad((50, 53, 57), 0.0, T("locks")["start"], 0.32)                     # Dm, cold and still
    pad((46, 50, 53), T("ask")["start"], T("locks")["start"] + 0.5, 0.22)   # Bb under the questions
    for k in range(int((T("locks")["start"] - T("ask")["start"]) / 1.1)):  # slow heartbeat under the dialogue
        add(mus, T("ask")["start"] + k * 1.1, M.heartbeat(), 0.35)
    pad((48, 52, 55, 59), T("locks")["start"], tINSIDE + 0.2, 0.30)       # tension cluster into 'INSIDE'
    add(mus, T("locks")["start"], M.riser(tINSIDE - T("locks")["start"], 120, 3000), 0.18)
    pad((50, 57, 62, 65), tINSIDE + 0.5, tFLEET, 0.34)                    # the reveal: open, sad Dm
    add(mus, tINSIDE + 0.5, M.bell(M.hz(74), 3.0), 0.25); add(mus, tOURS, M.bell(M.hz(69), 2.5), 0.25)
    pad((38, 45, 50, 53, 57), tFLEET, tCARD + 0.2, 0.45)                   # fleet: wide and heavy
    for k in range(10): add(mus, tWAR + k * 0.6, M.kick808(0.5, 90, 40), 0.5 * (1 - k / 14))
    add(mus, tCARD, M.braam(2.6, 26), 0.8)
    # sound design
    def click(): return M.bp(M.rng.normal(0, 1, int(0.03 * SR)), 2500, 9000) * M.env(int(0.03 * SR), 0.0005, 0.004) * 1.5
    def engine(d):
        n = int(d * SR); tt = np.arange(n) / SR
        return M.lp(M.rng.normal(0, 1, n), 500) * np.minimum(1, tt / 0.4) * 1.4 + np.sin(2 * np.pi * 55 * tt) * 0.3 * np.minimum(1, tt / 0.3)
    add(sfx, 0.0, M.hiss(1.8), 0.35); add(sfx, 0.15, M.boom(2.0), 0.5)
    for k in range(5): add(sfx, 2.9 + k * 0.52, click(), 0.6); add(sfx, 2.9 + k * 0.52, M.kick808(0.35, 60, 38), 0.55)   # his steps
    add(sfx, tCHAIR - 0.2, M.whoosh(), 0.3); add(sfx, tCHAIR + 0.55 + 0.7, M.lock_clunk(), 0.5)                            # sits: the chair takes his weight
    add(sfx, T("answer")["start"] - 0.2, M.whoosh(), 0.15)
    add(sfx, tINSIDE, M.boom(2.2), 0.9); add(sfx, tINSIDE, M.braam(2.2, 26), 0.5)
    for i in range(4): add(sfx, T("reveal")["start"] - 0.25 + 0.25 + i * 0.18, M.lock_clunk(), 0.7)                        # the locking bars slam
    add(sfx, T("reveal")["start"] - 0.25, M.whoosh(), 0.3)
    add(sfx, tWAR - 0.5, M.riser(0.5, 200, 8000), 0.5); add(sfx, tWAR - 0.05, M.boom(2.8), 1.0); add(sfx, tWAR - 0.05, M.braam(3.0, 26), 0.7)
    add(sfx, tWAR, engine(tCARD - tWAR + 1.0), 0.8)
    for i in range(8): add(sfx, tWAR + 0.15 + i * 0.09, click(), 0.25)
    add(sfx, tCARD, M.boom(2.2), 0.9)
    add(sfx, TOTAL - 1.4, M.bell(M.hz(74), 1.4), 0.25)
    mus /= np.abs(mus).max() + 1e-9; sfx = np.clip(sfx, -1, 1)
    # ElevenLabs SFX (20 Dec): if the 19 files are present they replace the code-made effects, each at its planned time and level
    PLAN = [  # (match words in the ElevenLabs file name, [start times], gain)
        ("rumbling ambience inside", [0.0], 0.35), ("residual steam", [0.10], 0.45), ("five slow", [2.90], 0.8), ("dying electrical", [3.40], 0.25),
        ("deep cinematic whoosh transition", [5.25], 0.45), ("command bridge ambience", [5.40, 33.23], 0.28), ("sitting down", [6.00], 0.7),
        ("flickering electronic visor", [11.55], 0.22), ("armour plates", [17.20], 0.5), ("rising energy charge", [19.80], 0.45),
        ("energy surge", [21.97], 0.9), ("dark cinematic whoosh, fast", [23.60], 0.45), ("locking bars", [24.0], 0.9),
        ("cryogenic storage hall", [26.82], 0.3), ("tension riser", [29.35], 0.5), ("engines igniting", [29.85], 1.0),
        ("fleet of warships flying", [30.0], 0.75), ("muffled warship", [33.23], 0.4), ("boom impact with a long", [35.87], 0.95)]
    SFXD = f"{D}/sfx_elevenlabs"
    if os.path.isdir(SFXD) and len(os.listdir(SFXD)) >= 10:
        files = os.listdir(SFXD); sfx = np.zeros(N_, np.float32); used = []
        for i_, (key, times, g) in enumerate(PLAN):
            hit = sorted(f for f in files if f.startswith(f"ep02_sfx_{i_ + 1:02d}_"))
            if not hit: print("missing sfx:", key); continue
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{SFXD}/{hit[0]}", "-ac", "1", "-ar", str(SR), "/tmp/_sfx1.wav"], check=True)
            x, _ = sf.read("/tmp/_sfx1.wav", dtype="float32"); x /= np.abs(x).max() + 1e-9; used.append(hit[0])
            for t0 in times:
                seg = x.copy()
                if key == "command bridge ambience":   # bed: trim to the bridge scenes, fade out at the cut
                    dur = (19.27 - 5.40) if t0 < 20 else (TOTAL - 33.23); seg = seg[:int(dur * SR)]; f_ = min(len(seg), int(0.4 * SR)); seg[-f_:] *= np.linspace(1, 0, f_)
                add(sfx, t0, seg, g)
        i0, i1 = int(21.5 * SR), int(21.97 * SR); sfx[i0:i1] *= np.linspace(1, 0.15, i1 - i0)          # near-silence before INSIDE
        i0, i1 = int(29.30 * SR), int(29.35 * SR); sfx[i0:i1] *= 0.1
        print("ElevenLabs sfx placed:", len(used))
        sfx = np.clip(sfx, -1, 1)
    EL = f"{D}/music_elevenlabs.mp3"                       # ElevenLabs score (Naveen's pick, 20 Dec) replaces the code-made score
    if os.path.exists(EL):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", EL, "-ac", "1", "-ar", str(SR), "/tmp/_elmus.wav"], check=True)
        el, _ = sf.read("/tmp/_elmus.wav", dtype="float32"); n = min(len(el), N_)
        mus = np.zeros(N_, np.float32); mus[:n] = el[:n]
        f = int(1.2 * SR); e_ = int(TOTAL * SR); mus[max(0, e_ - f):e_] *= np.linspace(1, 0, min(f, e_))
        mus /= np.abs(mus).max() + 1e-9
    sf.write(f"{D}/_music.wav", mus[: int(TOTAL * SR)] * 0.9, SR); sf.write(f"{D}/_sfx.wav", sfx[: int(TOTAL * SR)], SR)
    fc = ("[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[v];[2:a]aformat=channel_layouts=stereo,volume=0.55[m];[3:a]aformat=channel_layouts=stereo,volume=0.75[s];"
          "[v]asplit=3[v1][v2][v3];[m][v2]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=350[md];"
          "[s][v3]sidechaincompress=threshold=0.05:ratio=2.5:attack=8:release=200[sd];"
          "[v1]volume=1.5[vv];[vv][md][sd]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/_video.mp4", "-i", f"{D}/voice.wav", "-i", f"{D}/_music.wav", "-i", f"{D}/_sfx.wav",
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", f"{D}/final.mp4"], check=True)
    print("mixed")


def main():
    if sys.argv[1:2] == ["stills"]:
        times = [float(x) for x in sys.argv[2:]]
        tiles = [cv2.resize(frame(t)[..., :3], (270, 480), interpolation=cv2.INTER_AREA) for t in times]
        while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(f"{D}/stills.jpg", np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); return
    if sys.argv[1:2] == ["audio"]: audio(); return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "13", "-tune", "film", "-pix_fmt", "yuv420p", f"{D}/_tmp_video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(f"{D}/_tmp_video.mp4", f"{D}/_video.mp4")
    print("video done", TOTAL)


if __name__ == "__main__":
    main()
