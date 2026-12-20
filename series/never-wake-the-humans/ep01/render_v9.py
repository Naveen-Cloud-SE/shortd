"""Never Wake the Humans, Part 1: Pod 001. Lego-style v7 master (20 Dec 2026).
Cold open on an eye macro, title after the hook, expressive faces, per-scene colour, quick cuts,
slow-motion reveal, sentence captions, staged sound, ending on KNEEL OR LEAVE? + Part 2 teaser."""
import sys, os, math, random, subprocess
sys.path.insert(0, "/home/claude/tools")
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

L_ = {l["scene"]: l for l in K.L}
tE0 = 0.30                                    # the eye snaps open
tTITLE = T("title")["start"]
tOPEN = T("open")["start"]
tSIL0 = T("grave")["end"] + 0.05               # silence before the final line
tDROP = T("kneel")["start"]
tCARD = T("kneel")["end"] + 0.35               # KNEEL OR LEAVE? slam
tTEASE = tCARD + 1.45                          # Part 2 teaser
tSHIP = T("vault")["start"] + 1.8              # cut to the tracking shot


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
KADE_EYE = EYE_POD + (0.24, 0.8 + 3.72 + 0.66, 0.62)


# ------------------------------------------------------------------ character life
KZ = 9.2                                         # Kade's mark after he steps out


def idle(t, talk=0.0, blink_every=2.7, seed=0.0):
    """Breathing head sway, a nod on spoken words and periodic blinks."""
    ph = (t + seed) % blink_every
    return dict(headY=0.07 * math.sin(t * 0.9 + seed), headX=0.03 * math.sin(t * 1.3 + seed) - 0.05 * talk,
                tilt=0.025 * math.sin(t * 0.7 + seed), blink=1.0 if ph < 0.09 else (0.5 if ph < 0.13 else 0.0))


def alien_tip(root, yaw, s=1.45, shoulder=0.0):
    return np.asarray(root, float) + Ry(yaw) @ (np.array([0.3, 2.7 + shoulder, 2.45]) * s)


# ------------------------------------------------------------------ shots: fn(t, lt, d) -> dict
def sh_eye(t, lt, d):
    S = B.Scene(); hall(S, z0=-30, z1=10, lights=0.9)
    k = 0.0 if t < tE0 else sm((t - tE0) / 0.12)
    look = (0.0, 0.0) if t < tE0 + 0.9 else (sm((t - tE0 - 0.9) / 0.2) * -1.0, 0.0)
    kw = dict(emotion="sleep" if k < 0.5 else "determined", gaze=look)
    if k >= 0.5: kw.update(headY=-0.06 * sm((t - tE0 - 1.0) / 0.4), headX=-0.03 * math.sin(t * 1.2))
    pod(S, EYE_POD, eye=k, blink=1 - k, frost=0.55, kade_kw=kw)
    push = sm(lt / d); jolt = 0.012 * math.exp(-max(0, t - tE0) * 8) * math.sin(t * 60) if t > tE0 else 0
    cam = dict(HALL_CAM, eye=KADE_EYE + (0.10 + jolt, 0.05, 3.6), tgt=KADE_EYE + (lerp(-0.24, -0.05, push), lerp(-0.12, -0.02, push), 0),
               fov=lerp(24, 15, push), shadow_c=EYE_POD, shadow_r=10, near=0.05, amb=(0.26, 0.28, 0.32))
    return dict(S=S, cam=cam, focus=0.45, grade=G_ICE, tilt=0.3, frost=0.18, crack=(t - tE0) if t > tE0 else None, glow=0.3, cap="bottom")


def sh_pullback(t, lt, d):
    S = B.Scene(); hall(S, z0=-60, z1=14, lights=1.0)
    iv = idle(t); iv["blink"] = 0.0
    pod(S, EYE_POD, eye=1.0, blink=0.0, frost=1.0, kade_kw=dict(emotion="determined", gaze=(-0.6, 0), headY=iv["headY"], headX=iv["headX"]))
    k = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0.4, 5.6, 10.5), (2.5, 7.5, 19.5), k), tgt=vl((0.1, 5.4, 6), (0, 5.0, 2), k), fov=36, shadow_c=(0, 0, 4), shadow_r=16)
    return dict(S=S, cam=cam, focus=0.42, grade=G_HALL, tilt=0.5, cap="bottom")


def sh_title(t, lt, d):
    S = B.Scene(); hall(S, z0=-110, z1=20, lights=1.0)
    k = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0, 6, 22), (0, 15, 16), k), tgt=(0, 3, -40), fov=46, shadow_c=(0, 0, -10), shadow_r=40, fogd=0.006)
    return dict(S=S, cam=cam, focus=0.55, grade=G_HALL, tilt=0.45, cap="bottom")


def sh_space(t, lt, d):
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    k = sm(lt / d); ship(S, vl((-30, 2, 30), (-14, 4, 20), k), yaw=2.3, sc=1.2)
    cam = dict(SPACE_CAM, eye=vl((-30, 0, 62), (-16, 10, 66), k), tgt=vl((-4, 2, 0), (0, 6, 0), k), fov=42, shadow_r=40)
    return dict(S=S, cam=cam, focus=0.5, grade=G_SPACE, tilt=0.25, cap="bottom")


def sh_ship(t, lt, d):
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    k = sm(lt / d); sp = vl((-12, 5, 22), (-6, 7, 12), k)
    ship(S, sp, yaw=2.6, sc=1.0)
    push = sm((lt - d + 0.6) / 0.6)
    cam = dict(SPACE_CAM, eye=vl(sp + vl((-7, 2.0, 7), (-5, 2.5, 6), k), (0, 8, 16), push * 0.55), tgt=vl(sp + (4, 1, -6), (0, 8, 0), push),
               fov=44, shadow_c=sp, shadow_r=14)
    return dict(S=S, cam=cam, focus=0.5, grade=G_SPACE, tilt=0.45, cap="bottom")


def sh_crew(t, lt, d):
    S = B.Scene(); hall(S, z0=-70, z1=40, lights=0.95)
    sweep = math.sin(t * 2.2) * 0.35
    for i, (x, z0_) in enumerate(((-2.6, 14), (0.2, 12), (2.8, 15))):
        z = z0_ - lt * 1.6
        B.alien(S, (x, 0.4, z), yaw=math.pi + sweep * (0.5 if i != 1 else -0.4), light=1.0, headY=0.45 * math.sin(t * 1.7 + i * 2),
                **dict(walkp(t + i, 7, 0.35), armR=-1.45))
    k = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0.6, 5.2, -6.0), (0.4, 5.6, -4.5), k), tgt=(0, 5.6, 12), fov=42, shadow_c=(0, 0, 8), shadow_r=24,
               amb=(0.28, 0.31, 0.36), bright=1.12)
    return dict(S=S, cam=cam, focus=0.45, grade=G_HALL, tilt=0.4, sparks=lt < 1.0, cap="bottom")


tLAUGH, tOPENIT = 14.50, 15.98                  # in Naveen's take: "...primates in ice." | laugh | "Open it."


def captain_fig(S, t, phase):
    laugh = phase == "laugh"; point = sm((t - tOPENIT + 0.05) / 0.22) if phase == "point" else 0.0
    bob = 0.08 * abs(math.sin(t * 15)) if laugh else 0.01 * math.sin(t * 3)
    tk = K.talk("captain", t)
    B.alien(S, (-1.0, 0.4, 5.0), yaw=lerp(0.35, 0.95, point), rifle=False, armR=lerp(-0.35, -1.6, point), armL=-0.3 if not laugh else -0.6,
            headX=(-0.42 if laugh else -0.06 * tk) * (1 - point), tilt=0.12 if laugh else 0.04 * math.sin(t * 2), headY=0.3 * point,
            shoulder=(0, bob, 0), seam=CAPT_SEAM, plate=CAPT_PLATE, visor=1.3 + 0.3 * tk, visor_h=0.5 if laugh else 1.0 - 0.2 * tk)


def sh_captain(t, lt, d):
    S = B.Scene(); hall(S, z0=-50, z1=20, lights=1.0)
    pod(S, (5.0, 0.4, 1.0), frost=1.0, label=True)
    if t < tLAUGH:            # slow arc while he sneers
        captain_fig(S, t, "talk")
        k = sm(lt / (tLAUGH - SHOTS_T["captain"])); ang = lerp(0.42, 0.22, k); r = 13.0
        cam = dict(HALL_CAM, eye=(-1.0 + math.sin(ang) * r, 6.5, 5.0 + math.cos(ang) * r), tgt=(-0.4, 5.4, 4.5), fov=40)
    elif t < tOPENIT - 0.05:  # punch in on the laugh
        captain_fig(S, t, "laugh"); q = sm((t - tLAUGH) / (tOPENIT - tLAUGH))
        cam = dict(HALL_CAM, eye=vl((1.6, 6.9, 14.2), (1.3, 7.0, 13.4), q), tgt=(-0.8, 6.3, 5.0), fov=36)
    else:                     # over his shoulder, down his pointing arm to Pod 001
        captain_fig(S, t, "point"); q = sm((t - tOPENIT) / (SHOTS_T["open"] - tOPENIT))
        ang = lerp(0.22, 0.1, q); r = 12.4
        cam = dict(HALL_CAM, eye=(-1.0 + math.sin(ang) * r, 6.6, 5.0 + math.cos(ang) * r), tgt=(0.6, 5.2, 3.8), fov=42)
    cam.update(shadow_c=(0, 0, 4), shadow_r=14, amb=(0.26, 0.28, 0.33))
    return dict(S=S, cam=cam, focus=0.4, grade=G_HALL, tilt=0.3, cap="bottom")


OPEN_STEPS = (0.85, 1.20, 1.55, 1.90)          # the door rises in four hydraulic jerks
def door_k(lt):
    k = 0.0
    for i, s0 in enumerate(OPEN_STEPS): k += 0.25 * sm((lt - s0) / 0.2)
    return k


def sh_open(t, lt, d):
    """Mechanical opening: lights flicker, alarm kicks in, clamps retract with vent jets, door climbs in four jerks, steam."""
    flick = 1.0 if lt > 0.3 or int(t * 24) % 3 else 0.15
    alarm = sm((lt - 0.3) / 0.05)
    S = B.Scene(); hall(S, z0=-40, z1=16, alarm=alarm, t=t, lights=0.9 * flick if lt < 0.3 else 0.65)
    clamp = sm((lt - 0.4) / 0.18)
    k = door_k(lt)
    pod(S, EYE_POD, open_k=k, eye=1.0, blink=0.0, frost=1 - k, alarm=alarm, t=t, clamp=clamp,
        kade_kw=dict(emotion="determined", headX=-0.1 * sm((lt - 2.1) / 0.3), gaze=(0, 0.3 * sm((lt - 2.1) / 0.3))))
    B.alien(S, (-4.2, 0.4, 11.5), yaw=2.5, armR=-1.45, light=1.0, headX=0.1 * sm((lt - 1.0) / 0.3))
    vents = [EYE_POD + (-2.2, 0.9, 2.1), EYE_POD + (2.2, 0.9, 2.1)]
    q = sm(lt / d)   # one continuous low-angle crane, rising with the door
    cam = dict(ALARM_CAM if alarm > 0 else HALL_CAM, eye=vl((0.9, 1.6, 17.0), (0.4, 4.4, 13.4), q), tgt=vl((0, 3.6, 6), (0, 5.1, 6), q), fov=38)
    cam.update(shadow_c=(0, 0, 6), shadow_r=14)
    jets = [(v, sm((lt - 0.42) / 0.06) * (1 - sm((lt - 1.3) / 0.4))) for v in vents]
    return dict(S=S, cam=cam, focus=0.45, grade=G_RED if alarm > 0 else G_HALL, tilt=0.4, steam=0.55 * sm((lt - 1.9) / 0.6), glow=0.35,
                jets=jets, cap="bottom")


def sh_wake(t, lt, d):
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.6, t=t, lights=0.65)
    pod(S, EYE_POD, open_k=1.0, sleeper=False, frost=0, alarm=0.6, t=t)
    k = sm(lt / 1.4); pos = vl((0, 0.4, 6.0), (0, 0.4, KZ), k)
    iv = idle(t)
    kw = dict(eye=1.0, emotion="determined" if lt > 1.0 else "stern", blink=1.0 if 0.9 < lt < 1.0 else 0.0,
              headY=-0.45 * sm((lt - 1.1) / 0.3) + iv["headY"], headX=iv["headX"], gaze=(-1.0 * sm((lt - 1.05) / 0.2), 0))
    if k < 1: kw.update({k_: v for k_, v in walkp(t, 6, 0.45).items() if k_ in ("legL", "legR", "armL")})
    B.fig(S, pos, **kw)
    B.alien(S, (-4.6, 0.4, 13), yaw=2.6, armR=-1.45, light=1.0, headX=-0.12 * sm((lt - 0.8) / 0.3))
    cam = dict(ALARM_CAM, eye=vl((1.6, 2.4, 17.5), (0.9, 3.2, 15.8), sm(lt / d)), tgt=(0, 4.4, 8.5), fov=36, shadow_c=(0, 0, 8), shadow_r=16,
               amb=(0.24, 0.24, 0.28))
    return dict(S=S, cam=cam, focus=0.45, grade=G_RED, tilt=0.45, steam=max(0, 1 - lt / 1.2) * 0.3, glow=0.4, cap="bottom")


tTROOP = 21.5                                    # after "stepped": cut to a trooper flinching


def sh_trooper(t, lt, d):
    """Reaction: a trooper's visor flares, his head snaps back, the rifle jerks up toward the pod."""
    S = B.Scene(); hall(S, z0=-40, z1=30, alarm=0.6, t=t, lights=0.6)
    j = sm(lt / 0.18)
    B.alien(S, (-4.6, 0.4, 13), yaw=2.6, armR=lerp(-1.2, -1.6, j), light=1.0, headX=lerp(0.05, -0.28, j), tilt=0.06 * j,
            visor=1.0 + 0.9 * j, visor_h=lerp(0.7, 1.35, j), shoulder=(0, 0.05 * j, 0))
    sh = 0.05 * math.exp(-lt * 6)
    cam = dict(ALARM_CAM, eye=(0.1, 6.6, 5.6 - 0.25 * sm(lt / d)), tgt=(-4.6, 6.0, 13.0), fov=36, shadow_c=(-4, 0, 13), shadow_r=12,
               amb=(0.24, 0.24, 0.30))
    return dict(S=S, cam=cam, focus=0.36, grade=G_RED, tilt=0.35, cap="bottom", dust=0.3)


TROOPERS = ((-3.4, 14.5, 2.75), (-1.3, 17.5, 2.98), (1.3, 17.5, -2.98), (3.4, 14.5, -2.75))
tSHOCK = 0.9                                     # seconds into the rifle shot when Kade's pulse hits


def sh_dark(t, lt, d):
    """Rifles up, flashlights flicker, Kade's eye flares, an electric pulse rolls out and every rifle shorts out, sparking."""
    S = B.Scene(); hall(S, z0=-40, z1=30, alarm=0.6, t=t, lights=0.55)
    pod(S, EYE_POD, open_k=1.0, sleeper=False, frost=0, alarm=0.6, t=t)
    if lt < 1.75:
        iv = idle(t)
        B.fig(S, (0, 0.4, KZ), eye=1.0 + (1.5 * math.exp(-(lt - tSHOCK) * 4) if lt > tSHOCK else 0), emotion="determined",
              headY=iv["headY"], headX=iv["headX"])
        tips = []; zaps = []
        for i, (x, z, yaw) in enumerate(TROOPERS):
            td = tSHOCK + 0.08 + i * 0.12
            off = sm((lt - td) / 0.05)
            flick = 1.0 if lt < 0.5 or lt > td or int(t * 24 + i) % 3 else 0.3
            root = (x, 0.4, z + 0.5 * sm((lt - td) / 0.2))
            arm = lerp(-1.45, -0.4, off)
            B.alien(S, root, yaw=yaw, armR=arm, light=(1 - off) * flick, visor=1 - 0.5 * off, headX=-0.2 * off)
            tip = alien_tip(root, yaw); tips.append(tip)
            if lt > td: zaps.append((tip, lt - td))
        q = sm(lt / 1.75); sh = 0.04 * math.exp(-max(0, lt - tSHOCK) * 8) if lt > tSHOCK else 0
        cam = dict(ALARM_CAM, eye=vl((0.8, 8.0, 26.0), (0.6, 7.4, 23.5), q) + (sh * math.sin(t * 47), sh * math.cos(t * 39), 0), tgt=(0, 4.4, KZ), fov=46,
                   shadow_c=(0, 0, 12), shadow_r=20, amb=(0.2, 0.22, 0.28))
        return dict(S=S, cam=cam, focus=0.5, grade=G_RED, tilt=0.4, cap="bottom", pts=dict(head=(0, 0.4 + 4.75, KZ)),
                    shock=(lt - tSHOCK) if lt > tSHOCK else None, zaps=zaps, glitch=1.0 if tSHOCK < lt < tSHOCK + 0.08 else 0.0)
    q = sm((lt - 1.75) / (d - 1.75))
    fl = 0.3 + 0.7 * (1 if math.sin(t * 40) > 0.3 else 0)
    B.alien(S, (0.0, 0.4, lerp(14, 15.6, q)), yaw=math.pi + 0.05, rifle=False, armR=lerp(-0.9, -1.4, q), armL=lerp(-0.9, -1.3, q), seam=CAPT_SEAM,
            plate=CAPT_PLATE, visor=fl, visor_h=lerp(1.0, 0.45, q), headX=0.12, tilt=-0.08 + 0.04 * math.sin(t * 25), headY=0.08 * math.sin(t * 9),
            legL=0.25 * q, legR=-0.2 * q)
    hs = 0.0
    cam = dict(ALARM_CAM, eye=vl((0.6, 7.6, 9.0), (0.5, 7.4, 10.0), q) + (hs * math.sin(t * 13), hs * math.cos(t * 11), 0), tgt=(0, 7.0, 15),
               fov=36, shadow_c=(0, 0, 14), shadow_r=14, amb=(0.24, 0.24, 0.30))
    return dict(S=S, cam=cam, focus=0.38, grade=G_RED, tilt=0.4, cap="bottom")


# the three Kade close-ups are one continuous camera move: low push-in -> rise -> slow orbit
G0, G1 = ((0.9, 2.6, KZ + 7.3), (0.1, 4.6, KZ), 34), ((0.6, 3.6, KZ + 5.6), (0.1, 4.8, KZ), 31)
S1 = ((0.35, 5.2, KZ + 5.0), (0.05, 5.05, KZ), 27)


def cam_lerp(a, b, k): return vl(a[0], b[0], k), vl(a[1], b[1], k), lerp(a[2], b[2], k)


def kade_cam(t, base):
    e, g, f = base
    return dict(ALARM_CAM, eye=e, tgt=g, fov=f, shadow_c=(0, 0, KZ), shadow_r=12, amb=(0.22, 0.22, 0.26), keyc=(1.0, 0.97, 0.97))


def sh_grave(t, lt, d):
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.6, t=t, lights=0.6)
    tk = K.talk("kade", t); iv = idle(t, tk)
    B.fig(S, (0, 0.4, KZ), eye=0.75, emotion="determined", talk=tk, headY=-0.15 + iv["headY"], headX=iv["headX"], tilt=iv["tilt"], blink=iv["blink"], gaze=(-0.4, 0))
    kk = sm((t - (T("grave")["start"] - 0.1)) / (tSIL0 - T("grave")["start"] + 0.1))
    return dict(S=S, cam=kade_cam(t, cam_lerp(G0, G1, kk)), focus=0.42, grade=G_KADE, tilt=0.45, glow=0.5, cap="bottom", dust=0.3)


tR0, tR1 = 26.74, 28.02                          # reaction cut: "You're standing on my | planet's ... | grave."


def sh_react(t, lt, d):
    """Over Kade's shoulder: the captain hears it. Visor flickers and narrows, head drops, he leans away; a trooper behind lowers his dead rifle."""
    S = B.Scene(); hall(S, z0=-40, z1=30, alarm=0.6, t=t, lights=0.55)
    B.fig(S, (0, 0.4, KZ), eye=1.0, emotion="determined", headY=-0.15)
    q = sm(lt / d); fl = 0.35 + 0.65 * (1 if math.sin(t * 37) > 0.2 else 0)
    B.alien(S, (0.3, 0.4, lerp(15.6, 16.2, q)), yaw=math.pi + 0.1, rifle=False, armR=-0.9, armL=-0.8, seam=CAPT_SEAM, plate=CAPT_PLATE,
            visor=fl, visor_h=lerp(0.7, 0.35, q), headX=lerp(0.05, 0.3, q), tilt=-0.1, legL=0.2 * q)
    B.alien(S, (3.4, 0.4, 18.5), yaw=-2.85, armR=lerp(-0.6, -0.15, q), light=0.0, visor=0.5, headX=0.15)
    cam = dict(ALARM_CAM, eye=vl((-1.25, 6.4, KZ - 2.6), (-1.1, 6.5, KZ - 2.2), q), tgt=(0.3, 6.2, 16.0), fov=42, shadow_c=(0, 0, 13), shadow_r=16,
               amb=(0.24, 0.24, 0.30))
    return dict(S=S, cam=cam, focus=0.36, grade=G_RED, tilt=0.5, cap="bottom", dust=0.35)


def sh_silence(t, lt, d):
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.5, t=t, lights=0.5)
    bl = 1.0 if 0.32 < lt < 0.43 else 0.0
    B.fig(S, (0, 0.4, KZ), eye=0.75, emotion="determined", blink=bl, headY=lerp(-0.15, 0.0, sm(lt / d)), gaze=(lerp(-0.4, 0, sm(lt / d)), 0))
    return dict(S=S, cam=kade_cam(t, cam_lerp(G1, S1, sm(lt / d))), focus=0.4, grade=G_KADE, tilt=0.4, glow=0.35, cap="top")


tKPAUSE = 30.62                                  # the pause inside "Kneel, ... or leave my planet."


def sh_kneel_ecu(t, lt, d):
    """Extreme close-up on the eyes for '...or leave my planet.', creeping in; dead still through the silence."""
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.8, t=t, lights=0.55)
    tk = K.talk("kade", t)
    B.fig(S, (0, 0.4, KZ), eye=0.7 + 0.2 * sm((t - T("kneel")["end"] + 0.5) / 0.3), emotion="determined", talk=tk, headX=-0.03 * tk)
    tend = T("kneel")["end"] + 0.05; q = sm((min(t, tend) - tKPAUSE) / (tend - tKPAUSE))
    cam = kade_cam(t, (vl((0.3, 4.9, KZ + 4.4), (0.2, 4.85, KZ + 3.7), q), (0.1, 4.62, KZ), 28))
    return dict(S=S, cam=cam, focus=0.42, grade=G_KADE, tilt=0.2, glow=0.3, cap="top", fps=24 if t < tend else 12)


def sh_kneel(t, lt, d):
    """Slow orbit continuing from the silence; a small punch-in on 'Kneel'; then a dead-still hold before the card."""
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.8, t=t, lights=0.6)
    tk = K.talk("kade", t)
    B.fig(S, (0, 0.4, KZ), eye=0.7 + 0.2 * sm((t - T("kneel")["end"] + 0.6) / 0.3), emotion="determined", talk=tk, headX=-0.04 * tk, gaze=(0, 0))
    tend = tKPAUSE
    k = sm((min(t, tend) - tDROP) / (tend - tDROP))
    e, g, f = S1; r0 = float(np.linalg.norm(np.array(e) - np.array(g))); ang = lerp(math.atan2(e[0] - g[0], e[2] - g[2]), -0.38, k)
    r = lerp(r0, 4.3, k); punch = 2.5 * sm((t - tDROP) / 0.15) * (1 - sm((t - tDROP - 0.6) / 0.5))
    eye = np.array([g[0] + math.sin(ang) * r, lerp(e[1], 5.1, k), g[2] + math.cos(ang) * r])
    cam = kade_cam(t, (eye, g, f - punch))
    return dict(S=S, cam=cam, focus=0.4, grade=G_KADE, tilt=0.4, glow=0.35, cap="top", fps=24 if t < tend else 12)


SHIPS = None
def sh_tease(t, lt, d):
    """Engines ignite on one warship; the camera pulls back through the fleet until hundreds of ships fill the sky over Earth, then holds."""
    global SHIPS
    if SHIPS is None:
        rng = random.Random(9)
        SHIPS = [((rng.uniform(-110, 110), rng.uniform(10, 90), rng.uniform(-300, -30)), rng.uniform(0.8, 1.8), rng.uniform(0, 1.0)) for _ in range(380)]
        SHIPS += [((rng.choice((-1, 1)) * rng.uniform(9, 22), rng.uniform(22, 44), rng.uniform(-90, -50)), rng.uniform(1.3, 2.0), rng.uniform(0.3, 0.9)) for _ in range(20)]
        SHIPS[0] = ((-6.0, 30.0, -32.0), 1.7, 0.0)
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    v = 7.0
    for i, (p, sc, dl) in enumerate(SHIPS):
        on = sm((lt - 0.05) / 0.1) if i == 0 else sm((lt - 0.35 - dl) / 0.12)
        warship(S, np.array(p) + (0, 0, v * lt), sc=sc, lit=on)
    k = sm((lt - 0.45) / 2.6)
    lead = np.array(SHIPS[0][0]) + (0, 0, v * lt)
    eye = vl(lead + (3.0, 2.2, -13.0), (24, 62, -330), k ** 0.85)        # behind the lead engine, pulling back and up behind the fleet
    tgt = vl(lead + (0.0, 0.5, 8.0), (0, 14, 0), k)                      # ...until the fleet streams toward a distant Earth
    cam = dict(SPACE_CAM, eye=eye, tgt=tgt, fov=lerp(42, 50, k), shadow_r=90, far=1400, fogd=0.0011, fogc=(0.04, 0.03, 0.10))
    return dict(S=S, cam=cam, focus=0.5, grade=G_SPACE, tilt=0.15, cap="bottom", haze=k)


SHOTS = [(0.0, sh_eye), (2.05, sh_pullback), (tTITLE, sh_title), (T("vault")["start"] - 0.1, sh_space), (tSHIP, sh_ship),
         (T("crew")["start"] - 0.1, sh_crew), (T("captain")["start"] - 0.1, sh_captain), (tOPEN - 0.15, sh_open),
         (T("wake")["start"] - 0.1, sh_wake), (tTROOP, sh_trooper), (T("dark")["start"] - 0.1, sh_dark), (T("grave")["start"] - 0.1, sh_grave),
         (tR0, sh_react), (tR1, sh_grave), (tSIL0, sh_silence), (tDROP - 0.05, sh_kneel), (tKPAUSE, sh_kneel_ecu), (tTEASE, sh_tease)]
SHOTS_T = dict(captain=T("captain")["start"] - 0.1, open=tOPEN - 0.15)
DISSOLVE = {T("vault")["start"] - 0.1: 0.3, T("crew")["start"] - 0.1: 0.35, T("grave")["start"] - 0.1: 0.2}   # location changes dissolve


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
    return cv2.addWeighted(img, 1.4, cv2.GaussianBlur(img, (0, 0), 1.3), -0.4, 0)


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
    if fn is sh_open and r["cam"].get("rimc") == HALL_CAM["rimc"]: sc_ = "vault"     # before the alarm the pod bay is still the cold vault
    r["cam"].update(LIGHT[sc_]); r["scene"] = sc_
    img, glows, VP = B.render(r["S"], **r["cam"])
    r["VP"] = VP
    out = (sharpen(colour_grade(B.post(img, r["focus"], tilt=0.7 * r.get("tilt", 0.5), grade=None), sc_)), glows, r, fn)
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


def title_card(c, t):
    lt = t - tTITLE
    if lt < 0 or lt > 2.0: return
    a = sm(lt / 0.08) * (1 - sm((lt - 1.7) / 0.3)); s = lerp(1.35, 1.0, sm(lt / 0.18))
    c.save(); c.translate(W / 2, 780); c.scale(s, s); c.translate(-W / 2, -780)
    c.set_source_rgba(0, 0, 0, 0.35 * a); c.rectangle(0, 610, W, 360); c.fill()
    N.cinzel(c, "NEVER WAKE", W / 2, 740, 118, a=a, glow_a=0.4)
    N.cinzel(c, "THE HUMANS", W / 2, 880, 136, a=a, fill=TXT_MAIN, glow_a=1.0)
    ornament(c, 935, a)
    c.restore()


# sentence captions on a rounded pill, placed away from faces: "bottom" (above the Shorts UI) or "top" (below the header)
KEYW = {"RULE.", "NEVER", "WAKE", "HUMANS.", "ELEVEN", "THOUSAND", "VAULT.", "SALVAGE", "PRIMATES", "ICE.", "001", "OPEN.", "SOMETHING",
        "RIFLE", "DIED", "GRAVE.", "KNEEL...", "LEAVE", "PLANET."}
CAP_HIDE = [(tTITLE - 0.05, T("title")["end"] + 0.3), (tCARD - 0.1, TOTAL + 1)]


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
        txt = "POD 001 HISSED OPEN." if l["scene"] == "open" else l["text"].upper()
        words = txt.split(); lines = wrap(words)
        wt = word_times(l, words)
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
                on = t >= wt[idx]; key = w.strip(",") in KEYW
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
    if t < tTEASE:
        a = sm(lt / 0.05); s = lerp(1.22, 1.0, sm(lt / 0.14))
        c.set_source_rgba(0, 0, 0, 0.42 * a); c.paint()
        c.save(); c.translate(W / 2, 760); c.scale(s, s); c.translate(-W / 2, -760)
        N.cinzel(c, "KNEEL", W / 2, 700, 180, a=a, fill=(1, 1, 1), glow_a=0.6)
        N.cinzel(c, "OR LEAVE?", W / 2, 870, 158, a=a, fill=TXT_MAIN, glow_a=1.0)
        ornament(c, 935, a, 270)
        c.restore()
        N.cinzel(c, "KNEEL OR LEAVE? COMMENT BELOW", W / 2, 1520, 40, a=0.72 * sm((lt - 0.8) / 0.3), fill=(0.82, 0.9, 0.94), glow_a=0)
        return
    lt2 = t - tTEASE
    N.cinzel(c, "PART 2", W / 2, 330, 70, a=sm((lt2 - 1.3) / 0.15), fill=TXT_HI, glow_a=0.6)
    N.cinzel(c, "400 WARSHIPS.", W / 2, 1330, 104, a=sm((lt2 - 1.8) / 0.12), fill=(1, 1, 1), glow_a=0.4)
    N.cinzel(c, "ONE MAN.", W / 2, 1460, 112, a=sm((lt2 - 2.5) / 0.12), fill=TXT_MAIN, glow_a=0.9)
    N.cinzel(c, "TOMORROW \u00b7 6 PM", W / 2, 1580, 50, a=sm((lt2 - 3.0) / 0.2), fill=TXT_HI, glow_a=0)


def glitch(bgra, amt):
    if amt <= 0: return bgra
    out = bgra.copy(); sh = int(14 * amt)
    out[..., 2] = np.roll(bgra[..., 2], sh, axis=1); out[..., 0] = np.roll(bgra[..., 0], -sh, axis=1)
    return out


def frame(t):
    img, glows, r, fn = base_frame(t)
    bgra = np.ascontiguousarray(glitch(cv2.cvtColor(img, cv2.COLOR_RGB2BGRA), r.get("glitch", 0)))
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); VP = r["VP"]
    c.set_operator(cairo.OPERATOR_ADD)
    for (x, y, rr, col, a) in glows:
        if -300 < x < W + 300 and -300 < y < H + 300: K.glow(c, x, y, max(10, min(rr, 420)), col, 0.5 * a * r.get('glow', 1.0))
    for (p0, p1, w0, w1, col, a) in getattr(r["S"], "beams", []): beam(c, VP, p0, p1, w0, w1, col, a)
    if r.get("haze"): haze(c, r["haze"])
    if fn not in (sh_space, sh_ship, sh_tease, sh_eye): N.particles(c, t, r.get("dust", 0.25), n=55, seed=8, col=(1.0, 0.82, 0.52), rise=12)
    if r.get("frost"): frost_overlay(c, t, r["frost"])
    if r.get("steam"): steam(c, t, r["steam"])
    for p, a in r.get("jets", []):
        q = project(VP, p)
        if q: jet(c, t, q[0], q[1], a)
    if r.get("sparks"): sparks(c, t)
    c.set_operator(cairo.OPERATOR_OVER)
    for p, age in r.get("zaps", []):
        q = project(VP, p)
        if q: zap(c, t, q[0], q[1], age)
    if r.get("shock") is not None:
        q = project(VP, r["pts"]["head"])
        if q: shockwave(c, q[0], q[1], r["shock"])
    cracks(c, t, r.get("crack"))
    K.flash(c, t, tE0, col=(1, 0.88, 0.62), dur=0.14, a=0.5)
    K.flash(c, t, tTITLE, col=(1, 1, 1), dur=0.12, a=0.6)
    K.flash(c, t, tOPEN - 0.15 + 0.3, col=(1, 0.3, 0.25), dur=0.15, a=0.35)
    K.flash(c, t, T("dark")["start"] - 0.1 + tSHOCK, col=(1, 0.72, 0.35), dur=0.2, a=0.7)
    K.flash(c, t, tCARD, col=(1, 1, 1), dur=0.1, a=0.55)
    K.flash(c, t, tTEASE + 0.05, col=(1, 0.66, 0.3), dur=0.18, a=0.6)
    K.vignette(c, 0.38)
    title_card(c, t); captions(c, t, r.get("cap", "bottom")); end_card(c, t)
    surf.flush()
    return bgra


# ------------------------------------------------------------------ audio: Naveen's licensed tracks + synced sound design
MUS = "/home/claude/music"
TR = dict(myst=f"{MUS}/5dce67a9-sonican-futuristic-mystery-352700.mp3",
          corp=f"{MUS}/8695d54e-vasilyatsevich-corporate-power-suspense-sci-fi-background-145902.mp3",
          void=f"{MUS}/f4b61a4d-alexgrohl-void-protocol-dark-suspense-sci-fi-465799.mp3",
          tens=f"{MUS}/2f5d7f9d-sonican-sci-fi-tension-suspenseful-trailer-loop-272050.mp3")


def load(name, af=""):
    out = f"/tmp/_{name}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", TR[name], "-ac", "2", "-ar", "48000"] + (["-af", af] if af else []) + [out], check=True)
    import soundfile as sf
    x, _ = sf.read(out, dtype="float32"); return x


def audio():
    import nwmusic as M, soundfile as sf
    SR = 48000; N_ = int((TOTAL + 1) * SR)
    mus = np.zeros((N_, 2), np.float32); sfx = np.zeros(N_, np.float32)

    def place(buf, x, src0, src1, at, g=1.0, fi=0.02, fo=0.02):
        a, b = int(src0 * SR), int(src1 * SR); seg = x[a:b].copy(); n = len(seg)
        ramp = np.ones(n, np.float32); fi_n, fo_n = int(fi * SR), int(fo * SR)
        if fi_n: ramp[:fi_n] *= np.linspace(0, 1, fi_n)
        if fo_n: ramp[-fo_n:] *= np.linspace(1, 0, fo_n)
        seg *= (ramp * g)[:, None]; i0 = int(at * SR); n = min(n, len(buf) - i0); buf[i0:i0 + n] += seg[:n]

    def sx(t0, clip, g=1.0):
        i0 = int(t0 * SR); n = min(len(clip), N_ - i0)
        if n > 0: sfx[i0:i0 + n] += clip[:n].astype(np.float32) * g

    myst = load("myst"); myst_lp = load("myst", "lowpass=f=900")
    corp = load("corp")
    void = load("void", "rubberband=tempo=0.923:pitch=1.2599:pitchq=quality,lowpass=f=260")
    tens = load("tens")

    # A: Futuristic Mystery (D minor) - muffled under the cold open, opens up on the title
    place(mus, myst_lp, 1.0, 1.0 + tTITLE + 0.05, 0.0, 0.55, fi=1.0, fo=0.06)
    place(mus, myst, 1.0 + tTITLE - 0.05, 1.0 + 6.0, tTITLE - 0.05, 0.55, fi=0.06, fo=1.0)
    # B: Corporate Power's build, in sync with the episode clock (src = ep)
    place(mus, corp, 4.8, tOPEN + 0.06, 4.8, 0.9, fi=1.2, fo=0.05)
    # C: jump to its densest section on a strong hit at the pod opening; stop dead after "leave my planet"
    off = 117.66 - tOPEN; tSTOP = T("kneel")["end"] + 0.02
    place(mus, corp, tOPEN + off - 0.02, tSTOP + off, tOPEN - 0.02, 0.95, fi=0.02, fo=0.04)
    i0, i1 = int(tSIL0 * SR), int((tDROP - 0.1) * SR)       # the breath before the last line: dip, then swell back
    env = np.ones(N_, np.float32); env[i0:i1] = 0.42; env[i1:i1 + int(0.5 * SR)] = np.linspace(0.42, 1.0, int(0.5 * SR)); mus *= env[:, None]
    i0, i1 = int((T('open')['start'] - 0.1) * SR), int((T('open')['end'] + 0.1) * SR); mus[i0:i1] *= 0.6
    i0, i1 = int((T('kneel')['start'] - 0.1) * SR), int((T('kneel')['end'] + 0.05) * SR); mus[i0:i1] *= 0.55
    # D: Void Protocol's bass pulse (retuned to D, time-matched to 99.4 BPM) under the confrontation
    TD0 = T("dark")["start"] - 0.1; tb = tOPEN + math.ceil((TD0 - tOPEN) / 0.6035) * 0.6035   # first score beat in the rifle scene
    place(mus, void, 2.6415, 2.6415 + (tSIL0 + 0.2 - tb), tb, 0.75, fi=0.3, fo=0.5)
    # E: Sci-Fi Tension trailer hits: KNEEL OR LEAVE? and the 400 warships (the biggest moment)
    place(mus, tens, 35.98, 37.45, tCARD - 0.08, 1.0, fi=0.01, fo=0.5)
    place(mus, tens, 38.70, 38.70 + (TOTAL - tTEASE + 0.12), tTEASE - 0.12, 1.6, fi=0.02, fo=0.6)

    # ---- sound design, each on a visual action
    def click(): return M.bp(M.rng.normal(0, 1, int(0.03 * SR)), 2500, 9000) * M.env(int(0.03 * SR), 0.0005, 0.004) * 1.5
    def snap(): return np.concatenate([click(), np.zeros(int(0.04 * SR)), click() * 0.8])
    def crack():
        n = int(0.5 * SR); return M.bp(M.rng.normal(0, 1, n), 1500, 11000) * M.env(n, 0.0005, 0.08) * 1.2 + M.metal(0.5) * 0.4
    def siren(d):
        tt = np.arange(int(d * SR)) / SR; f = 620 + 260 * (np.sin(2 * np.pi * 0.9 * tt) > 0)
        return M.bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 300, 2500) * 0.16 * np.minimum(1, (d - tt) / 0.5)
    def buzz(d):
        tt = np.arange(int(d * SR)) / SR; return M.bp(np.sign(np.sin(2 * np.pi * 100 * tt)) * (M.rng.random(len(tt)) > 0.3), 200, 4000) * 0.3
    def zapsnd():
        n = int(0.35 * SR); return M.bp(M.rng.normal(0, 1, n) * (M.rng.random(n) > 0.6), 1800, 9000) * M.env(n, 0.001, 0.12) * 1.3
    def hydraulic():
        return np.concatenate([M.lock_clunk() * 0.7]) + 0
    def engine(d):
        n = int(d * SR); tt = np.arange(n) / SR
        return M.lp(M.rng.normal(0, 1, n), 500) * np.minimum(1, tt / 0.4) * 1.4 + np.sin(2 * np.pi * 55 * tt) * 0.3 * np.minimum(1, tt / 0.3)
    T0 = tOPEN - 0.15; TD = T("dark")["start"] - 0.1
    sx(0.0, M.hiss(1.0), 0.45); sx(tE0, crack(), 0.9); sx(tE0, M.boom(2.0), 0.8); sx(tE0, M.braam(1.6, 26), 0.3)
    sx(2.0, M.whoosh(), 0.3)
    sx(tTITLE, M.boom(2.2), 0.9); sx(tTITLE, M.braam(2.0, 26), 0.35); sx(tTITLE, snap(), 0.5)
    sx(tSHIP - 0.35, M.whoosh(), 0.4); sx(tSHIP, engine(T("crew")["start"] - tSHIP), 0.35)
    tc = T("crew")["start"] - 0.1
    sx(tc - 0.05, M.metal(0.8), 0.6); sx(tc + 0.4, M.metal(0.6), 0.4)
    for tt in np.arange(tc, tc + 2.2, 0.45): sx(tt, click(), 0.3); sx(tt, M.kick808(0.25, 90, 50), 0.25)
    sx(T("captain")["start"] - 0.15, M.whoosh(), 0.25)
    # pod opening
    sx(T0, buzz(0.3), 0.35); sx(T0 + 0.3, M.boom(1.6), 0.6); sx(T0 + 0.3, siren(TD + 2.4 - T0 - 0.3), 0.26)
    sx(T0 + 0.40, M.lock_clunk(), 0.6); sx(T0 + 0.46, M.lock_clunk(), 0.5); sx(T0 + 0.42, M.hiss(1.0), 0.45)
    for s0 in OPEN_STEPS: sx(T0 + s0, snap(), 0.55); sx(T0 + s0, M.lock_clunk(), 0.35)
    sx(T0 + 1.9, M.hiss(0.8), 0.25); sx(T("open")["end"] - 0.05, M.hiss(2.0), 1.0); sx(T0 + 2.1, M.boom(2.0), 0.7)
    # Kade's steps
    tw = T("wake")["start"] - 0.1
    for k in range(3): sx(tw + 0.15 + k * 0.52, click(), 0.6); sx(tw + 0.15 + k * 0.52, M.kick808(0.35, 60, 38), 0.6)
    # rifles up, flicker, the pulse, four short-outs, the captain's visor fizz
    sx(TD + 0.1, snap(), 0.6); sx(TD + 0.25, snap(), 0.5); sx(TD + 0.5, buzz(0.4), 0.15)
    sx(TD + tSHOCK - 0.4, M.riser(0.4, 300, 6000), 0.4); sx(TD + tSHOCK, M.braam(2.0, 26), 0.6); sx(TD + tSHOCK, M.boom(2.0), 0.9)
    for i in range(4): sx(TD + tSHOCK + 0.08 + i * 0.12, zapsnd(), 0.7); sx(TD + tSHOCK + 0.1 + i * 0.12, M.powerdown(0.6), 0.45)
    sx(TD + 1.75, buzz(0.8), 0.25); sx(tR0, buzz(0.5), 0.12)
    sx(tTROOP, snap(), 0.5); sx(tTROOP + 0.02, M.kick808(0.3, 90, 45), 0.35); sx(tTROOP, buzz(0.25), 0.12)   # trooper flinch, rifle snaps up
    sx(tOPENIT - 0.02, M.whoosh(), 0.18)                                                                     # cut down his pointing arm
    sx(T("crew")["start"] - 0.45, M.riser(0.4, 200, 3000), 0.15)
    # confrontation impacts and the build
    sx(T("grave")["start"] - 0.1, M.boom(1.8), 0.55)
    sx(tDROP - 0.3, M.boom(1.5), 0.35); sx(tDROP, M.riser(T("kneel")["end"] - tDROP, 150, 7000), 0.12)
    # musical pause, then the card
    sx(T("kneel")["end"] + 0.02, M.hum(tCARD - T("kneel")["end"], 48), 0.12)
    sx(tCARD, M.boom(2.2), 0.9); sx(tCARD, M.braam(2.4, 26), 0.6); sx(tCARD, snap(), 0.6)
    # 400 warships: whoosh in, engines ignite, the biggest impact
    sx(tTEASE - 0.45, M.riser(0.45, 200, 8000), 0.5); sx(tTEASE, M.boom(2.8), 1.0); sx(tTEASE, M.braam(3.0, 26), 0.8)
    sx(tTEASE + 0.05, engine(TOTAL - tTEASE), 0.85)
    for i in range(8): sx(tTEASE + 0.15 + i * 0.09, click(), 0.25)
    sx(TOTAL - 1.4, M.bell(M.hz(74), 1.4), 0.25)
    # hard silence of the score during the pause (sfx keep only the faint room tone)
    a_, b_ = int((T("kneel")["end"] + 0.03) * SR), int((tCARD - 0.09) * SR); mus[a_:b_] = 0
    for sc_ in ('open', 'dark', 'captain'):   # keep Crikk lines clear of the hiss / rifle-failure effects
        l_ = T(sc_); i0, i1 = int((l_['start'] - 0.08) * SR), int((l_['end'] + 0.08) * SR); sfx[i0:i1] *= 0.35
        mus[i0:i1] *= 0.75
    mus /= np.abs(mus).max() + 1e-9; sfx = np.clip(sfx, -1, 1)
    # intimidating final line: a quiet sub-octave double under "Kneel... or leave my planet."
    vo, vsr = sf.read(f"{D}/voice.wav", dtype="float32")
    if vo.ndim > 1: vo = vo.mean(1)
    kl = T("kneel"); a0, a1 = int((kl["start"] - 0.05) * vsr), int((kl["end"] + 0.1) * vsr)
    sf.write("/tmp/_kl.wav", vo[a0:a1], vsr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_kl.wav", "-af", "rubberband=pitch=0.5:formant=preserved,lowpass=f=900", "/tmp/_kl2.wav"], check=True)
    dub, _ = sf.read("/tmp/_kl2.wav", dtype="float32"); dub = dub if dub.ndim == 1 else dub.mean(1)
    vfx = vo.copy(); n = min(len(dub), len(vfx) - a0); vfx[a0:a0 + n] += dub[:n] * 0.0
    sf.write(f"{D}/_voicefx.wav", vfx, vsr)
    sf.write(f"{D}/_music.wav", (mus[: int(TOTAL * SR)] * 0.9), SR)
    sf.write(f"{D}/_sfx.wav", sfx[: int(TOTAL * SR)], SR)
    fc = ("[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[v];[2:a]volume=0.62[m];[3:a]aformat=channel_layouts=stereo,volume=0.75[s];"
          "[v]asplit=3[v1][v2][v3];[m][v2]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=350[md];"
          "[s][v3]sidechaincompress=threshold=0.05:ratio=2.5:attack=8:release=200[sd];"
          "[v1]volume=1.5[vv];[vv][md][sd]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/_video.mp4", "-i", f"{D}/_voicefx.wav", "-i", f"{D}/_music.wav", "-i", f"{D}/_sfx.wav",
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
                           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-tune", "film", "-pix_fmt", "yuv420p", f"{D}/_tmp_video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(f"{D}/_tmp_video.mp4", f"{D}/_video.mp4")
    print("video done", TOTAL)


if __name__ == "__main__":
    main()
