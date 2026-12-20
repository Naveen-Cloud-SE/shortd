"""Never Wake the Humans, Part 1: Pod 001. Lego-style v2 (re-edit after Naveen's directive, 20 Dec 2026).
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
TEAL = (0.20, 0.95, 1.0); EBLUE = (0.25, 0.55, 1.0); ICE = (0.80, 0.95, 1.0); RED = (1.0, 0.12, 0.10); RUST = (0.60, 0.32, 0.16); ORANGE = (1.0, 0.55, 0.15)
CAPT_PLATE = (0.75, 0.12, 0.10); CAPT_SEAM = (0.30, 0.95, 1.0)

L_ = {l["scene"]: l for l in K.L}
tE0 = 0.30                                    # the eye snaps open
tTITLE = T("title")["start"]
tOPEN = T("open")["start"]
tSIL0 = T("grave")["end"] + 0.05               # silence before the final line
tDROP = T("kneel")["start"]
tCARD = T("kneel")["end"] + 0.35               # KNEEL OR LEAVE? slam
tTEASE = tCARD + 1.55                          # Part 2 teaser


def vl(a, b, k): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * k
def step(t, fps=12): return math.floor(t * fps) / fps


# ------------------------------------------------------------------ sets
def floor(S, x0, x1, z0, z1, col=DGREY, step_=4):
    for x in range(x0, x1, step_):
        for z in range(z0, z1, step_): S.plate((x + step_ / 2 - 0.5, 0, z + step_ / 2 - 0.5), step_, step_, col)


def pod(S, pos, open_k=0.0, eye=0.0, sleeper=True, frost=1.0, alarm=0.0, t=0.0, blink=1.0, label=True, kade_kw=None):
    p = np.asarray(pos, float); rng = random.Random(int(p[0] * 7 + p[2] * 3))
    S.brick(p, 4, 4, GREY, h=0.8)
    for dx, dz in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6)):
        S.boxp(p + (dx, 4.4, dz), (0.8, 7.2, 0.8), GREY)
        S.boxp(p + (dx, 4.4, dz + 0.41), (0.12, 6.0, 0.02), TEAL, emit=1.2)          # light strips on the columns
    S.brick(p + (0, 8.0, 0), 4, 4, MID, h=1.2)
    S.boxp(p + (0, 4.4, -1.6), (2.4, 7.2, 0.3), (0.10, 0.16, 0.20))
    S.boxp(p + (0, 4.4, -1.42), (1.8, 6.4, 0.05), (0.15, 0.55, 0.65), emit=0.35)    # glowing back wall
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
    if frost > 0:
        for k in range(26):
            fx = rng.uniform(-1.5, 1.5); fy = rng.choice((rng.uniform(0.9, 2.2), rng.uniform(6.6, 8.0), rng.uniform(1, 8)))
            if abs(fx) < 1.0 and 2.2 < fy < 6.6: fx = math.copysign(rng.uniform(1.1, 1.5), fx)
            S.cylp(door + (fx, fy, 0.25), (0.42, 0.1, 0.42), (0.78, 0.88, 0.94), Rx(1.5708))
    if label:
        for i in range(3): S.boxp(door + (-0.5 + 0.5 * i, 1.3, 0.2), (0.3, 0.5, 0.05), TEAL, emit=1.6)
    S.glow(p + (0, 4.4, 2.2), 4.0, TEAL, 0.2)


def hall(S, z0=-90, z1=16, lights=1.0, alarm=0.0, t=0.0, rows_x=(-7, 7)):
    floor(S, -13, 13, z0, z1, DGREY)
    for z in range(z0, z1, 2):  # glowing guide lines in the floor
        for x in (-3.2, 3.2): S.boxp((x, 0.42, z), (0.25, 0.06, 1.6), EBLUE, emit=0.9 * lights)
    for x in rows_x:
        for z in range(z0 + 6, z1, 6):
            pod(S, (x, 0.4, z), sleeper=True, frost=0.8, alarm=alarm, t=t + z * 0.1, label=False)
        S.boxp((x * 1.62, 7, (z0 + z1) / 2), (0.8, 14, z1 - z0), (0.12, 0.14, 0.18))          # side walls
        for z in range(z0, z1, 3): S.boxp((x * 1.62 - math.copysign(0.42, x), 10.5, z), (0.05, 0.3, 2.2), TEAL, emit=1.0 * lights)
    for z in range(z0, z1, 12):
        S.boxp((0, 13, z), (8, 0.3, 0.6), TEAL, emit=1.3 * lights); S.glow((0, 12.8, z), 3, TEAL, 0.25 * lights)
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
    p = np.asarray(pos, float)
    S.boxp(p, (6 * sc, 1.2 * sc, 2.2 * sc), (0.05, 0.06, 0.08)); S.boxp(p + (2.8 * sc, 0, 0), (1.6 * sc, 0.6 * sc, 1.2 * sc), (0.05, 0.06, 0.08))
    for i in range(4): S.boxp(p + ((-2 + i * 1.2) * sc, 0, 1.12 * sc), (0.4 * sc, 0.3 * sc, 0.05), EBLUE, emit=2.0 * lit)
    S.boxp(p + (-3.05 * sc, 0, 0), (0.1, 0.8 * sc, 1.6 * sc), EBLUE, emit=2.5 * lit); S.glow(p + (-3.3 * sc, 0, 0), 2.5 * sc, EBLUE, 0.6 * lit)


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


def walkp(t, sp=8.0, amp=0.5):
    a = math.sin(t * sp) * amp; return dict(legL=a, legR=-a, armL=-a * 0.8, armR=a * 0.8)


EYE_POD = np.array([0, 0.4, 6.0])               # pod 001
KADE_EYE = EYE_POD + (0.24, 0.8 + 3.72 + 0.66, 0.62)


# ------------------------------------------------------------------ shots: fn(t, lt, d) -> dict
def sh_eye(t, lt, d):
    """Cold open: extreme macro on the sleeping face behind frost; the left eye snaps open, glowing."""
    S = B.Scene(); hall(S, z0=-30, z1=10, lights=0.9)
    k = 0.0 if t < tE0 else sm((t - tE0) / 0.12)
    look = (0.0, 0.0) if t < tE0 + 0.9 else (sm((t - tE0 - 0.9) / 0.2) * -1.0, 0.0)
    pod(S, EYE_POD, eye=k, blink=1 - k, frost=1.0, kade_kw=dict(emotion="sleep" if k < 0.5 else "determined", gaze=look))
    push = sm(lt / d); jolt = 0.04 * math.exp(-max(0, t - tE0) * 6) * math.sin(t * 60) if t > tE0 else 0
    cam = dict(HALL_CAM, eye=KADE_EYE + (0.10 + jolt, 0.05, 3.6), tgt=KADE_EYE + (lerp(-0.24, -0.05, push), lerp(-0.12, -0.02, push), 0),
               fov=lerp(24, 15, push), shadow_c=EYE_POD, shadow_r=10, near=0.05, amb=(0.26, 0.28, 0.32))
    return dict(S=S, cam=cam, focus=0.45, grade=G_ICE, tilt=0.3, frost=0.3, crack=(t - tE0) if t > tE0 else None, glow=0.3)


def sh_pullback(t, lt, d):
    S = B.Scene(); hall(S, z0=-60, z1=14, lights=1.0)
    pod(S, EYE_POD, eye=1.0, blink=0.0, frost=1.0, kade_kw=dict(emotion="determined", gaze=(-0.6, 0)))
    k = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0.4, 5.6, 10.5), (2.5, 7.5, 19.5), k), tgt=vl((0.1, 5.4, 6), (0, 5.0, 2), k), fov=36,
               shadow_c=(0, 0, 4), shadow_r=16)
    return dict(S=S, cam=cam, focus=0.42, grade=G_HALL, tilt=0.5)


def sh_title(t, lt, d):
    S = B.Scene(); hall(S, z0=-110, z1=20, lights=1.0)
    k = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0, 6, 22), (0, 15, 16), k), tgt=(0, 3, -40), fov=46, shadow_c=(0, 0, -10), shadow_r=40, fogd=0.006)
    return dict(S=S, cam=cam, focus=0.55, grade=G_HALL, tilt=0.45)


def sh_space(t, lt, d):
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    k = sm(lt / d)
    ship(S, vl((-30, 2, 30), (-14, 4, 20), k), yaw=2.3, sc=1.2)
    cam = dict(SPACE_CAM, eye=vl((-30, 0, 62), (-16, 10, 66), k), tgt=vl((-4, 2, 0), (0, 6, 0), k), fov=42, shadow_r=40)
    return dict(S=S, cam=cam, focus=0.5, grade=G_SPACE, tilt=0.25)


def sh_ship(t, lt, d):
    """Tracking shot alongside the salvage ship as it closes on the vault."""
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    k = sm(lt / d); sp = vl((-12, 5, 22), (-6, 7, 12), k)
    ship(S, sp, yaw=2.6, sc=1.0)
    cam = dict(SPACE_CAM, eye=sp + vl((-7, 2.0, 7), (-5, 2.5, 6), k), tgt=sp + (4, 1, -6), fov=44, shadow_c=sp, shadow_r=14)
    return dict(S=S, cam=cam, focus=0.5, grade=G_SPACE, tilt=0.45)


def sh_crew(t, lt, d):
    """The crew breaks in and advances down the aisle toward us, flashlights sweeping the pods."""
    S = B.Scene(); hall(S, z0=-70, z1=40, lights=0.95)
    sweep = math.sin(t * 2.2) * 0.35
    for i, (x, z0_) in enumerate(((-2.6, 14), (0.2, 12), (2.8, 15))):
        z = z0_ - lt * 1.6
        B.alien(S, (x, 0.4, z), yaw=math.pi + sweep * (0.5 if i != 1 else -0.4), light=1.0, **dict(walkp(t + i, 7, 0.35), armR=-1.45))
    k = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((0.6, 5.2, -6.0), (0.4, 5.6, -4.5), k), tgt=(0, 5.6, 12), fov=42, shadow_c=(0, 0, 8), shadow_r=24,
               amb=(0.28, 0.31, 0.36), bright=1.12)
    return dict(S=S, cam=cam, focus=0.45, grade=G_HALL, tilt=0.4, sparks=lt < 1.0)


def sh_captain(t, lt, d):
    """The captain laughs (head back, shoulders bobbing), then points: open it."""
    S = B.Scene(); hall(S, z0=-50, z1=20, lights=1.0)
    pod(S, (5.0, 0.4, 1.0), frost=1.0, label=True)
    split = T("captain")["start"] + 1.35
    laugh = t < split
    bob = 0.07 * abs(math.sin(t * 14)) if laugh else 0
    B.alien(S, (-1.0, 0.4, 5.0), yaw=0.9 if not laugh else 0.35, rifle=False, armR=-1.55 * sm((t - split) / 0.25) if not laugh else -0.3,
            armL=-0.3, headX=-0.35 if laugh else 0.0, tilt=0.1 if laugh else 0, shoulder=(0, bob, 0), seam=CAPT_SEAM, plate=CAPT_PLATE,
            visor=1.3, visor_h=0.6 if laugh else 1.0)
    k = sm(lt / d)
    cam = dict(HALL_CAM, eye=vl((3.0, 6.4, 17.5), (2.4, 6.6, 16.0), k), tgt=(-0.4, 5.4, 4.5), fov=40, shadow_c=(0, 0, 4), shadow_r=14,
               amb=(0.26, 0.28, 0.33))
    return dict(S=S, cam=cam, focus=0.38, grade=G_HALL, tilt=0.45)


def sh_open(t, lt, d):
    """Slow-motion: red alarms, the pod door climbs in steps, steam bursts out."""
    S = B.Scene(); hall(S, z0=-40, z1=16, alarm=1.0, t=t, lights=0.7)
    k = sm((t - tOPEN - 0.15) / 2.2)
    pod(S, EYE_POD, open_k=k, eye=1.0, blink=0.0, frost=1 - k, alarm=1.0, t=t, kade_kw=dict(emotion="determined"))
    B.alien(S, (-4.2, 0.4, 11.5), yaw=2.5, armR=-1.45, light=1.0)
    sub = lt / d
    if sub < 0.45:   cam = dict(ALARM_CAM, eye=(-2.0, 3.2, 17.5), tgt=(0, 5.2, 6), fov=40)
    elif sub < 0.72: cam = dict(ALARM_CAM, eye=(1.9, 2.0, 10.8), tgt=(0.5, 2.5, 7.6), fov=34)        # door seal, steam
    else:            cam = dict(ALARM_CAM, eye=(0.3, 4.6, 14.0 - (sub - 0.72) * 3), tgt=(0, 5.0, 6), fov=34)
    cam.update(shadow_c=(0, 0, 6), shadow_r=14)
    return dict(S=S, cam=cam, focus=0.45, grade=G_RED, tilt=0.45, steam=0.45 * sm((t - tOPEN - 0.3) / 1.2), fps=24, glow=0.35)


def sh_wake(t, lt, d):
    """Something stepped out: a boot hits the baseplate, then Kade emerges, blinks and turns his head."""
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.6, t=t, lights=0.8)
    pod(S, EYE_POD, open_k=1.0, sleeper=False, frost=0, alarm=0.6, t=t)
    k = sm(lt / 1.4); pos = vl((0, 0.4, 6.0), (0, 0.4, 9.2), k)
    bl = 1.0 if 0.9 < lt < 1.0 else 0.0
    B.fig(S, pos, eye=1.0, emotion="determined" if lt > 1.0 else "stern", blink=bl, headY=-0.45 * sm((lt - 1.1) / 0.3), gaze=(-1.0 * sm((lt - 1.05) / 0.2), 0),
          **({k_: v for k_, v in walkp(t, 6, 0.45).items() if k_ in ('legL', 'legR', 'armL')} if k < 1 else {}))
    B.alien(S, (-4.6, 0.4, 13), yaw=2.6, armR=-1.45, light=1.0)
    cam = dict(ALARM_CAM, eye=vl((1.6, 2.4, 17.5), (0.9, 3.2, 15.8), sm(lt / d)), tgt=(0, 4.4, 8.5), fov=36)  # low angle on Kade
    cam.update(shadow_c=(0, 0, 8), shadow_r=16, amb=(0.24, 0.24, 0.28))
    return dict(S=S, cam=cam, focus=0.45, grade=G_RED, tilt=0.45, steam=max(0, 1 - lt / 1.2) * 0.3, glow=0.4)


def sh_dark(t, lt, d):
    """Rifles up, then every flashlight dies in sequence; the captain's visor flickers and he backs away."""
    S = B.Scene(); hall(S, z0=-40, z1=30, alarm=0.4, t=t, lights=0.6)
    pod(S, EYE_POD, open_k=1.0, sleeper=False, frost=0, alarm=0.4, t=t)
    off_t = lt - 1.0
    troopers = ((-5.5, 14.5, 2.5), (-2.5, 17, 2.9), (2.5, 17, -2.9), (5.5, 14.5, -2.5))
    if lt < 1.75:  # over Kade's shoulder at the troopers
        B.fig(S, (0, 0.4, 9.2), eye=1.0, emotion="determined")
        for i, (x, z, yaw) in enumerate(troopers):
            off = sm((off_t - i * 0.16) / 0.06) if off_t > 0 else 0
            B.alien(S, (x, 0.4, z), yaw=yaw, armR=lerp(-1.45, -0.5, off), light=1 - off, visor=1 - 0.6 * off)
        cam = dict(HALL_CAM, eye=(0.8, 8.0, 26.0), tgt=(0, 4.2, 9.2), fov=38, shadow_c=(0, 0, 10), shadow_r=20, amb=(0.2, 0.22, 0.28))
        return dict(S=S, cam=cam, focus=0.5, grade=G_HALL, tilt=0.45)
    # captain close-up: visor flickers, narrows, he steps back
    q = sm((lt - 1.75) / (d - 1.75))
    fl = 0.3 + 0.7 * (1 if math.sin(t * 40) > 0.3 else 0)
    B.alien(S, (0.0, 0.4, lerp(14, 15.5, q)), yaw=math.pi + 0.05, rifle=False, armR=-0.9, armL=-0.9, seam=CAPT_SEAM, plate=CAPT_PLATE,
            visor=fl, visor_h=lerp(1.0, 0.45, q), headX=0.12, tilt=-0.08, legL=0.25 * q, legR=-0.2 * q)
    cam = dict(HALL_CAM, eye=(0.5, 7.6, 8.5), tgt=(0, 7.0, 15), fov=36, shadow_c=(0, 0, 14), shadow_r=14, amb=(0.24, 0.26, 0.32))
    return dict(S=S, cam=cam, focus=0.38, grade=G_HALL, tilt=0.4)


def sh_grave(t, lt, d):
    """Low-angle push-in on Kade, red alarm rim behind him."""
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.6, t=t, lights=0.7)
    B.fig(S, (0, 0.4, 9.2), eye=1.0, emotion="determined", talk=K.talk("kade", t), headY=-0.15, gaze=(-0.4, 0))
    k = sm(lt / d)
    cam = dict(ALARM_CAM, eye=vl((0.9, 2.6, 16.5), (0.6, 3.4, 14.4), k), tgt=(0.1, 4.6, 9.2), fov=34, shadow_c=(0, 0, 8), shadow_r=12,
               amb=(0.22, 0.22, 0.26), keyc=(1.0, 0.97, 0.97))
    return dict(S=S, cam=cam, focus=0.42, grade=G_KADE, tilt=0.45, glow=0.5)


def sh_silence(t, lt, d):
    """Dead silence: a slow creep onto his face. He blinks once."""
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.3, t=t, lights=0.5)
    bl = 1.0 if 0.35 < lt < 0.47 else 0.0
    B.fig(S, (0, 0.4, 9.2), eye=1.0, emotion="determined", blink=bl, gaze=(0, 0))
    k = sm(lt / d); e = np.array([0.24, 5.58, 9.0])
    cam = dict(HALL_CAM, eye=vl((0.4, 5.3, 15.0), (0.3, 5.3, 13.8), k), tgt=(0.05, 5.0, 9.2), fov=26, shadow_c=(0, 0, 8), shadow_r=10,
               amb=(0.20, 0.22, 0.27), keyc=(0.95, 0.93, 0.95), rimc=(1.0, 0.25, 0.15))
    return dict(S=S, cam=cam, focus=0.4, grade=G_KADE, tilt=0.4, glow=0.35)


def sh_kneel(t, lt, d):
    """The drop: crash zoom and orbit onto Kade's face, eye flaring; then hold for KNEEL OR LEAVE?"""
    S = B.Scene(); hall(S, z0=-40, z1=24, alarm=0.8, t=t, lights=0.6)
    B.fig(S, (0, 0.4, 9.2), eye=1.0 + 0.6 * math.exp(-max(0, t - tDROP) * 3), emotion="determined", talk=K.talk("kade", t), gaze=(0, 0))
    k = sm((t - tDROP) / 0.35); orbit = sm((t - tDROP) / 3.0) * 0.5
    sh = 0.08 * math.exp(-max(0, t - tDROP) * 4)
    r = lerp(8.0, 5.0, k); ang = 0.25 - orbit
    eye = np.array([math.sin(ang) * r, 5.2 + sh * math.sin(t * 50), 9.2 + math.cos(ang) * r])
    cam = dict(ALARM_CAM, eye=eye, tgt=(0.05, 5.15 + sh * math.cos(t * 43), 9.2), fov=30, shadow_c=(0, 0, 8), shadow_r=10,
               amb=(0.20, 0.21, 0.25), keyc=(1.0, 0.96, 0.96))
    return dict(S=S, cam=cam, focus=0.4, grade=G_KADE, tilt=0.4, fps=24 if t < tDROP + 0.6 else 12, glow=0.35)


def sh_tease(t, lt, d):
    """Part 2 teaser: 400 warship lights snapping into the dark above Earth."""
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    rng = random.Random(9); n = int(sm(lt / 0.8) * 70)
    for i in range(70):
        p = (rng.uniform(-60, 60), rng.uniform(15, 55), rng.uniform(-80, -20))
        if i < n: warship(S, p, sc=rng.uniform(0.8, 1.6))
    cam = dict(SPACE_CAM, eye=(-6, 4, 70), tgt=(0, 18, 0), fov=50, shadow_r=60)
    return dict(S=S, cam=cam, focus=0.5, grade=G_SPACE, tilt=0.2)


# shot timeline
SHOTS = [(0.0, sh_eye), (2.05, sh_pullback), (tTITLE, sh_title), (T("vault")["start"] - 0.1, sh_space), (7.55, sh_ship),
         (T("crew")["start"] - 0.1, sh_crew), (T("captain")["start"] - 0.1, sh_captain), (tOPEN - 0.15, sh_open),
         (T("wake")["start"] - 0.1, sh_wake), (T("dark")["start"] - 0.1, sh_dark), (T("grave")["start"] - 0.1, sh_grave),
         (tSIL0, sh_silence), (tDROP - 0.05, sh_kneel), (tTEASE, sh_tease)]
CUT_FLASH = {sh_title, sh_open, sh_kneel, sh_tease}


def shot_at(t):
    i = max(j for j, (s0, _) in enumerate(SHOTS) if s0 <= t + 1e-6)
    s0, fn = SHOTS[i]; s1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    return fn, s0, s1


CACHE = {}


def gl_frame(t):
    fn, s0, s1 = shot_at(t)
    fps = 12
    r = fn(t, t - s0, s1 - s0)
    fps = r.get("fps", 12)
    ta = step(t, fps)
    key = (fn.__name__, ta)
    if key in CACHE: return CACHE[key]
    r = fn(ta, ta - s0, s1 - s0)
    img, glows, VP = B.render(r["S"], **r["cam"])
    out = (B.post(img, r["focus"], tilt=r.get("tilt", 0.5), grade=r.get("grade")), glows, r, fn)
    CACHE.clear(); CACHE[key] = out
    return out


# ------------------------------------------------------------------ overlays
def frost_overlay(c, t, a):
    rng = random.Random(4)
    for i in range(60):
        x = rng.uniform(0, W); y = rng.uniform(0, H)
        if 260 < x < 820 and 500 < y < 1300: continue
        K.glow(c, x, y, rng.uniform(80, 220), (0.85, 0.95, 1.0), a * rng.uniform(0.12, 0.3))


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
        K.glow(c, x, y, rng.uniform(180, 380), (0.92, 0.96, 1.0), a * rng.uniform(0.12, 0.28))


def sparks(c, t):
    rng = random.Random(int(t * 30))
    for i in range(40):
        x = 330 + rng.uniform(-160, 160); y = 760 + rng.uniform(-200, 220)
        c.set_source_rgba(1, rng.uniform(0.55, 0.9), 0.3, rng.uniform(0.5, 1)); c.arc(x, y, rng.uniform(2, 6), 0, 6.3); c.fill()
    K.glow(c, 330, 760, 260, (1, 0.6, 0.2), 0.5)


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
    N.cinzel(c, "THE HUMANS", W / 2, 880, 136, a=a, fill=ICE, glow_a=1.0)
    ornament(c, 935, a)
    c.restore()


# sentence captions: the whole line, max 2 lines, current word lit, key words in colour
KEYW = {"RULE.", "NEVER", "WAKE", "HUMANS.", "ELEVEN", "THOUSAND", "VAULT.", "SALVAGE", "PRIMATES", "ICE.", "001", "OPEN.", "SOMETHING",
        "RIFLE", "DIED", "GRAVE.", "KNEEL...", "LEAVE", "PLANET."}
CAP_HIDE = [(tTITLE - 0.05, T("title")["end"] + 0.3), (tCARD - 0.1, TOTAL + 1)]


def wrap(words, maxc=17):
    lines = [[]]
    for w in words:
        if lines[-1] and len(" ".join(lines[-1] + [w])) > maxc: lines.append([])
        lines[-1].append(w)
    return lines


def captions(c, t):
    if any(a <= t < b for a, b in CAP_HIDE): return
    for l in K.L:
        if not (l["start"] - 0.05 <= t < l["end"] + 0.25): continue
        lt = t - l["start"]; a = sm((lt + 0.05) / 0.12) * (1 - sm((t - l["end"] - 0.1) / 0.15))
        txt = l["text"].upper().replace("001", "001")
        if l["scene"] == "open": txt = "POD 001 HISSED OPEN."
        words = txt.split(); lines = wrap(words)
        # word timing
        wts = [len(w) + 2 for w in words]; tot = sum(wts); acc = 0; wt = []
        for w_ in wts: wt.append(l["start"] + (l["end"] - l["start"]) * acc / tot); acc += w_
        quote = l["speaker"] != "narrator"
        size = 84 if quote else 80
        y0 = 1395 - (len(lines) - 1) * 50 + (1 - a) * 18
        idx = 0
        for li, lw in enumerate(lines):
            c.select_font_face("Cinzel", 0, 1); c.set_font_size(size)
            line = " ".join(lw); full_w = c.text_extents(line)[4]; x = W / 2 - 20 - full_w / 2; y = y0 + li * 104
            c.set_source_rgba(0, 0, 0, 0.42 * a); c.rectangle(x - 30, y - size * 0.95, full_w + 60, size * 1.3); c.fill()
            for w in lw:
                on = t >= wt[idx]; key = w.strip(",") in KEYW
                if quote: col = ICE if l["speaker"] == "kade" else (1.0, 0.75, 0.45)
                else: col = (1, 1, 1)
                if key: col = TEAL if l["speaker"] != "kade" else (1.0, 1.0, 1.0)
                aw = a * (1.0 if on else 0.78)
                c.move_to(x, y); c.text_path(w); c.set_source_rgba(0.01, 0.02, 0.04, aw); c.set_line_width(size * 0.13); c.set_line_join(1); c.stroke_preserve()
                c.set_source_rgba(*col, aw); c.fill()
                if key and on: N.add_glow(c, x + c.text_extents(w)[4] / 2, y - size * 0.35, size * 1.1, col, 0.25 * a)
                x += c.text_extents(w + " ")[4]; idx += 1


def end_card(c, t):
    lt = t - tCARD
    if lt < 0: return
    if t < tTEASE:
        a = sm(lt / 0.06); s = lerp(1.5, 1.0, sm(lt / 0.16))
        c.set_source_rgba(0, 0, 0, 0.35 * a); c.paint()
        c.save(); c.translate(W / 2, 700); c.scale(s, s); c.translate(-W / 2, -700)
        N.cinzel(c, "KNEEL", W / 2, 640, 170, a=a, fill=(1, 1, 1), glow_a=0.6)
        N.cinzel(c, "OR LEAVE?", W / 2, 800, 150, a=a, fill=ICE, glow_a=1.0)
        ornament(c, 860, a, 260)
        c.restore()
        b = sm((lt - 0.5) / 0.25)
        N.cinzel(c, "COMMENT YOUR CHOICE", W / 2, 1420, 54, a=b, fill=(1, 1, 1), glow_a=0)
        return
    lt2 = t - tTEASE; a = sm(lt2 / 0.15)
    N.cinzel(c, "PART 2", W / 2, 360, 70, a=a, fill=TEAL, glow_a=0.6)
    N.cinzel(c, "400 WARSHIPS", W / 2, 1360, 104, a=a, fill=(1, 1, 1), glow_a=0.4)
    N.cinzel(c, "ARE COMING.", W / 2, 1480, 92, a=sm((lt2 - 0.25) / 0.15), fill=ICE, glow_a=0.8)
    N.cinzel(c, "TOMORROW \u00b7 6 PM", W / 2, 1610, 52, a=sm((lt2 - 0.5) / 0.2), fill=TEAL, glow_a=0)


def frame(t):
    img, glows, r, fn = gl_frame(t)
    bgra = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_RGB2BGRA))
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_operator(cairo.OPERATOR_ADD)
    for (x, y, rr, col, a) in glows:
        if -300 < x < W + 300 and -300 < y < H + 300: K.glow(c, x, y, max(10, min(rr, 420)), col, 0.5 * a * r.get('glow', 1.0))
    if r.get("frost"): frost_overlay(c, t, r["frost"])
    if r.get("steam"): steam(c, t, r["steam"])
    if r.get("sparks"): sparks(c, t)
    c.set_operator(cairo.OPERATOR_OVER)
    cracks(c, t, r.get("crack"))
    # flashes on the big beats
    K.flash(c, t, tE0, col=(0.85, 0.97, 1), dur=0.18, a=0.9)
    K.flash(c, t, tTITLE, col=(1, 1, 1), dur=0.12, a=0.6)
    K.flash(c, t, tDROP, col=(0.85, 0.97, 1), dur=0.22, a=0.85)
    K.flash(c, t, tCARD, col=(1, 1, 1), dur=0.1, a=0.5)
    K.flash(c, t, tTEASE, col=(0.5, 0.7, 1), dur=0.15, a=0.6)
    K.vignette(c, 0.45)
    title_card(c, t); captions(c, t); end_card(c, t)
    f = min(1.0, (TOTAL - t) / 0.35)
    if f < 1: c.set_source_rgba(0, 0, 0, 1 - max(0, f)); c.paint()
    surf.flush()
    return bgra


# ------------------------------------------------------------------ audio: tension that builds, silence, impact
def audio():
    import nwmusic as M, soundfile as sf
    SR = M.SR; N_ = int(TOTAL * SR) + SR
    mus = np.zeros(N_); sfx = np.zeros(N_); M.BUF[0] = mus
    def click(): return M.bp(M.rng.normal(0, 1, int(0.03 * SR)), 2500, 9000) * M.env(int(0.03 * SR), 0.0005, 0.004) * 1.5
    def snap(): return np.concatenate([click(), np.zeros(int(0.04 * SR)), click() * 0.8])
    def crack():
        n = int(0.5 * SR); return M.bp(M.rng.normal(0, 1, n), 1500, 11000) * M.env(n, 0.0005, 0.08) * 1.2 + M.metal(0.5) * 0.4
    def siren(d):
        tt = np.arange(int(d * SR)) / SR; f = 620 + 260 * (np.sin(2 * np.pi * 0.9 * tt) > 0)
        return M.bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 300, 2500) * 0.18
    add = M.add
    # 0.0 frost hiss, 0.3 the eye opens: ice crack + sub hit
    add(sfx, 0.0, M.hiss(1.0), 0.5); add(sfx, tE0, crack(), 0.9); add(mus, tE0, M.boom(2.0), 0.9); add(sfx, tE0, M.braam(1.6, 26), 0.35)
    # stage 1 (0.3 - title): low drone, icy bells
    add(mus, 0.4, M.choir([38, 45, 50], tTITLE - 0.4), 0.45)
    for j, m in enumerate((74, 77, 81)): add(mus, 0.9 + j * 0.8, M.bell(M.hz(m), 1.8), 0.05)
    # title slam
    add(mus, tTITLE, M.boom(2.2), 1.0); add(mus, tTITLE, M.bell(M.hz(74), 3.0), 0.35); add(sfx, tTITLE, M.braam(2.0, 26), 0.5)
    # stage 2 (space): drone + slow heartbeat
    t1 = T("vault")["start"]; t2 = T("crew")["start"]
    add(mus, t1 - 0.2, M.choir([34, 41, 46], t2 - t1 + 0.4), 0.6); add(sfx, 7.55, M.whoosh(), 0.4)
    add(sfx, t1, M.riser(1.8, 120, 800) * 0.4, 0.4)
    for hb in np.arange(t1 + 0.3, t2, 1.0): add(mus, hb, M.heartbeat(), 0.3)
    # stage 3 (break-in): metal, faster heartbeat, ticking
    t3 = tOPEN - 0.15
    add(sfx, t2 - 0.1, M.metal(0.8), 0.7); add(sfx, t2 + 0.35, M.metal(0.8), 0.5)
    add(mus, t2, M.choir([36, 43, 48], t3 - t2), 0.6)
    for hb in np.arange(t2, t3, 0.72): add(mus, hb, M.heartbeat(), 0.35)
    for tt in np.arange(t2, t3, 0.36): add(mus, tt, M.tick(), 0.12)
    for tt in np.arange(t2, t2 + 2.0, 0.42): add(sfx, tt, click(), 0.25)
    add(mus, t3 - 2.0, M.riser(2.0, 150, 5000), 0.3)
    # stage 4 (pod opens): sirens, hydraulic steps, steam, impact when fully open
    t4 = T("dark")["start"]
    add(sfx, t3, siren(t4 - t3 + 1.0), 0.5)
    add(sfx, tOPEN + 0.25, M.hiss(2.2), 1.0)
    for k in range(5): add(sfx, tOPEN + 0.2 + k * 0.42, snap(), 0.6); add(sfx, tOPEN + 0.2 + k * 0.42, M.lock_clunk(), 0.25)
    add(mus, tOPEN + 2.35, M.boom(2.0), 0.8); add(mus, t3, M.choir([33, 40, 45], t4 - t3), 0.7)
    for hb in np.arange(t3, t4, 0.55): add(mus, hb, M.kick808(0.3, 70, 40), 0.35)
    # footsteps of Kade
    tw = T("wake")["start"]
    for k, tt in enumerate((tw - 0.05, tw + 0.55, tw + 1.1)): add(sfx, tt, click(), 0.6); add(sfx, tt, M.kick808(0.35, 60, 38), 0.6)
    # rifles up (clicks), then four power-downs in sequence, captain's visor fizz
    add(sfx, t4 + 0.1, snap(), 0.6); add(sfx, t4 + 0.25, snap(), 0.5)
    for i in range(4): add(sfx, t4 + 1.0 + i * 0.16, M.powerdown(0.7), 0.5)
    add(sfx, t4 + 1.75, M.bp(M.rng.normal(0, 1, int(0.6 * SR)), 2000, 7000) * 0.15, 0.5)
    # stage 5 (Kade speaks): choir swell, low pulse
    add(mus, T("grave")["start"] - 0.2, M.choir([38, 45, 50, 53], tSIL0 - T("grave")["start"] + 0.2), 0.9)
    add(mus, tSIL0 - 2.0, M.riser(2.0, 100, 3000), 0.25)
    # SILENCE (tSIL0 .. tDROP): only a faint hum
    add(sfx, tSIL0, M.hum(tDROP - tSIL0, 50), 0.25)
    # the drop
    add(mus, tDROP, M.braam(3.0, 26), 1.0); add(mus, tDROP, M.boom(2.5), 1.0); add(sfx, tDROP, M.boom(2.0), 0.6)
    M.phonk(tDROP + 0.02, tCARD - 0.3, 0.9, bass_notes=(38, 38, 41, 36))
    # short silence then KNEEL OR LEAVE? impact, phonk resumes
    add(mus, tCARD, M.braam(2.4, 26), 1.0); add(mus, tCARD, M.boom(2.2), 1.0); add(sfx, tCARD, snap(), 0.7)
    M.phonk(tCARD + 0.05, tTEASE, 0.9, bass_notes=(38, 41, 36, 38))
    # teaser: whoosh + fleet hum + final bell
    add(sfx, tTEASE - 0.3, M.whoosh(), 0.6); add(sfx, tTEASE, M.hum(TOTAL - tTEASE, 45), 0.6)
    for i in range(6): add(sfx, tTEASE + 0.1 + i * 0.12, click(), 0.35)
    add(mus, tTEASE + 0.05, M.boom(2.0), 0.7); add(mus, TOTAL - 1.3, M.bell(M.hz(74), 2.0), 0.3)
    # hard mute of music for the silences
    for a_, b_ in ((tSIL0, tDROP - 0.02), (T("kneel")["end"] + 0.05, tCARD - 0.01)):
        i0, i1 = int(a_ * SR), int(b_ * SR); mus[i0:i1] *= 0.0
    mus /= np.abs(mus).max() + 1e-9; sfx = np.clip(sfx, -1, 1)
    sf.write(f"{D}/_music.wav", (mus[: int(TOTAL * SR)] * 0.9).astype(np.float32), SR)
    sf.write(f"{D}/_sfx.wav", sfx[: int(TOTAL * SR)].astype(np.float32), SR)
    fc = ("[1:a]aresample=48000,apad[v];[2:a]volume=0.55[m];[3:a]volume=0.8[s];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=10:release=300[md];"
          "[v1]volume=1.25[vv];[vv][md][s]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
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
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", f"{D}/_tmp_video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(f"{D}/_tmp_video.mp4", f"{D}/_video.mp4")
    print("video done", TOTAL)


if __name__ == "__main__":
    main()
