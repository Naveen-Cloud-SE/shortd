"""Never Wake the Humans, Part 1: Pod 001 (brick-toy / Lego-style version, 12 fps stop-motion)."""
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

T = K.T; TOTAL = K.TOTAL; FPS = 30; STEP = 12
t_drop = T("kneel")["start"] - 0.25
GREY = (0.32, 0.35, 0.40); DGREY = (0.16, 0.18, 0.21); BLK = (0.05, 0.055, 0.07); TEAL = (0.25, 0.95, 1.0); ICE = (0.80, 0.95, 1.0)
RUST = (0.55, 0.30, 0.16); ORANGE = (1.0, 0.55, 0.15)
KADE = dict()  # default look in brick3d.fig is Kade


def vl(a, b, k): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * k


# ------------------------------------------------------------------ sets
def floor(S, x0, x1, z0, z1, col=DGREY, step=2):
    for x in range(x0, x1, step):
        for z in range(z0, z1, step): S.plate((x + step / 2 - 0.5, 0, z + step / 2 - 0.5), step, step, col)


def pod(S, pos, open_k=0.0, eye=0.0, label=True, sleeper=True, frost=1.0, rng=None):
    p = np.asarray(pos, float); rng = rng or random.Random(int(p[0] * 7 + p[2] * 3))
    S.brick(p, 4, 4, GREY, h=0.8)                                   # base
    for dx, dz in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6)):
        S.boxp(p + (dx, 4.4, dz), (0.8, 7.2, 0.8), GREY)             # columns
    S.brick(p + (0, 8.0, 0), 4, 4, DGREY, h=1.2)                     # roof
    S.boxp(p + (0, 4.4, -1.6), (2.4, 7.2, 0.3), (0.05, 0.08, 0.10))  # back panel
    for i in range(4): S.boxp(p + (-1.2 + 0.8 * i, 1.0, 2.02), (0.5, 0.2, 0.05), TEAL, emit=1.0 + 0.5 * (i % 2))  # status lights
    if sleeper: B.fig(S, p + (0, 0.8, 0), look=dict(frost=False), eye=eye, scale=1.0, emotion="sleep")
    dy = 7.0 * sm(open_k)
    door = p + (0, dy, 1.75)                                         # door frame with a window
    for (ox, oy, sx, sy) in ((0, 1.3, 3.2, 1.0), (0, 7.6, 3.2, 0.8), (-1.35, 4.4, 0.5, 5.6), (1.35, 4.4, 0.5, 5.6)):
        S.boxp(door + (ox, oy, 0), (sx, sy, 0.35), (0.55, 0.62, 0.68))
    if frost > 0:
        for k in range(26):
            fx = rng.uniform(-1.5, 1.5); fy = rng.choice((rng.uniform(0.9, 2.2), rng.uniform(6.6, 8.0), rng.uniform(1, 8)))
            if abs(fx) < 1.0 and 2.2 < fy < 6.6: fx = math.copysign(rng.uniform(1.1, 1.5), fx)
            S.cylp(door + (fx, fy, 0.25), (0.42, 0.1, 0.42), (0.70, 0.80, 0.86), Rx(1.5708))
    if label:
        for i in range(3): S.boxp(door + (-0.5 + 0.5 * i, 1.3, 0.2), (0.3, 0.5, 0.05), TEAL, emit=1.4)  # "001" light tiles
    S.glow(p + (0, 4.4, 2.2), 4.0, TEAL, 0.25)


def hall(S, z0=-90, z1=14, rows_x=(-7, 7), lights=1.0):
    floor(S, -13, 13, z0, z1, DGREY, step=4)
    for x in rows_x:
        for z in range(z0 + 6, z1, 6):
            pod(S, (x, 0.4, z), label=False, sleeper=True, frost=0.8)
    for z in range(z0, z1, 12):  # ceiling lights
        S.boxp((0, 13, z), (8, 0.3, 0.6), TEAL, emit=1.2 * lights); S.glow((0, 12.8, z), 3, TEAL, 0.25 * lights)


def vault(S, pos, s=1.0, runes=1.0, t=0.0):
    p = np.asarray(pos, float)
    for a in (0, 1.0472, 2.0944):
        S.boxp(p, (12 * s, 34 * s, 6.93 * s), BLK, Ry(a))
    rng = random.Random(3)
    for k in range(70):  # glowing rune tiles on the front faces
        a = rng.choice((0, 1.0472, -1.0472)); R = Ry(a)
        y = rng.uniform(-15, 15) * s; x = rng.uniform(-2.5, 2.5) * s
        S.boxp(p + R @ np.array([x, y, 6.0 * s]), (0.5 * s, 0.9 * s, 0.1), TEAL, R, emit=runes * (0.8 + 0.8 * math.sin(t * 2 + k) ** 2))
    for k in range(6):  # studs on the top
        a = k * 1.0472; S.stud(p + (math.cos(a) * 3.5 * s, 17 * s, math.sin(a) * 3.5 * s), BLK, r=1.6 * s)
    S.glow(p, 22 * s, TEAL, 0.15)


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
                        g = rng.choice(((0.42, 0.45, 0.48), (0.30, 0.32, 0.35), (0.22, 0.24, 0.26), (0.36, 0.38, 0.40)))
                        EARTH.append(((x, y, z), g, y > 0 and y * y > 0.4 * d * d))
    c = np.asarray(c, float)
    for (x, y, z), g, top in EARTH:
        S.boxp(c + (x, y, z), (1.0, 1.0, 1.0), g)
        if top: S.stud(c + (x, y + 0.5, z), g)


def ship(S, pos, yaw=0.0, eng=1.0):
    p = np.asarray(pos, float); R = Ry(yaw)
    def b(off, size, col, emit=0.0): S.boxp(p + R @ np.array(off), size, col, R, emit)
    b((0, 0, 0), (2.4, 1.6, 7), RUST); b((0, 0.9, -0.5), (1.6, 0.6, 3), (0.45, 0.25, 0.14)); b((0, 0.6, 3.2), (1.4, 0.8, 1.2), (0.7, 0.85, 0.9), 0.3)
    b((-2.0, -0.2, -1), (2.0, 0.4, 3.2), (0.40, 0.22, 0.12)); b((2.0, -0.2, -1), (2.0, 0.4, 3.2), (0.40, 0.22, 0.12))
    b((0, 0, -3.7), (1.6, 1.0, 0.4), ORANGE, 2.2 * eng); S.glow(p + R @ np.array([0, 0, -4.2]), 2.6, ORANGE, 0.9 * eng)
    for i in range(3): S.stud(p + R @ np.array([0, 0.8, -1.5 + 1.0 * i]), RUST)


# ------------------------------------------------------------------ shots: build(t) -> (scene, camera kwargs, focus_y, shake)
def walkp(t, sp=8.0, amp=0.5):
    a = math.sin(t * sp) * amp; return dict(legL=a, legR=-a, armL=-a * 0.8, armR=a * 0.8)


def s_hook(t, lt):
    S = B.Scene(); hall(S, z0=-40, z1=14, lights=0.8)
    pod(S, (0, 0.4, 6), eye=1.0 if lt > 0.12 else 0.5, label=True)
    z = lerp(17.0, 15.6, sm(lt / 2))
    return S, dict(eye=(0.5, 5.6, z), tgt=(0.1, 5.4, 6), fov=30, shadow_c=(0, 0, 6), shadow_r=14), 0.42


def s_vault(t, lt, d):
    S = B.Scene(); earth(S, (0, -25, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    k = sm(lt / d); ship(S, vl((-16, -4, 38), (-5, 0, 24), k), yaw=2.4)
    eye = vl((-4, 2, 74), (-10, 5, 62), k)
    return S, dict(eye=eye, tgt=(0, 6, 0), fov=40, stars=1.0, fogd=0.002, shadow_r=40), 0.5


def s_crew(t, lt, d):
    S = B.Scene(); hall(S)
    for i, x in enumerate((-2.8, 0, 2.8)):
        z = 4 - lt * 2.2 - (i == 1) * 2
        B.alien(S, (x, 0.4, z), yaw=math.pi, **walkp(t + i, 7, 0.4), light=1.0)
    return S, dict(eye=(0, 9.5, 20), tgt=(0, 3.5, -12), fov=42, shadow_c=(0, 0, -6), shadow_r=30), 0.58


def s_captain(t, lt, d):
    S = B.Scene(); hall(S, z0=-50, z1=20)
    pod(S, (4.2, 0.4, 2), label=True, eye=0.0)
    B.alien(S, (-1.8, 0.4, 5.5), yaw=1.25, armR=-1.5 * sm(lt / 0.6), armL=-0.2, rifle=False, light=0)
    S.boxp((-6, 9, -2), (3, 10, 0.4), (0.2, 0.7, 0.8), emit=1.2)   # backlight panel behind the captain
    return S, dict(eye=vl((3.5, 6.2, 20), (3.0, 6.6, 18.5), sm(lt / d)), tgt=(-0.8, 5.6, 4.0), fov=40, shadow_c=(0, 0, 3), shadow_r=14,
                   amb=(0.16, 0.19, 0.24)), 0.45


def s_open(t, lt, d):
    S = B.Scene(); hall(S, z0=-40, z1=14)
    k = sm((lt - 0.4) / 1.6)
    pod(S, (0, 0.4, 6), open_k=k, eye=1.0, label=True, frost=1 - k)
    sh = 0.25 * math.exp(-max(0, lt - 0.4) * 4) if lt > 0.4 else 0
    return S, dict(eye=(0.0 + sh, 4.8, 17.5), tgt=(0, 4.8, 6), fov=36, shadow_c=(0, 0, 6), shadow_r=14), 0.45, dict(fog=k)


def s_grave(t, lt, d):
    S = B.Scene(); hall(S, z0=-40, z1=24)
    pod(S, (0, 0.4, 2), open_k=1.0, label=True, sleeper=False, frost=0)
    k = sm(lt / 1.2)
    B.fig(S, vl((0, 0.4, 2.5), (0, 0.4, 6.5), k), eye=0.6, talk=K.talk("kade", t) if hasattr(K, "talk") else 0, **(walkp(t, 6, 0.35) if k < 1 else {}))
    B.alien(S, (-5.5, 0.4, 13), yaw=2.6, armR=-1.45, light=1.0); B.alien(S, (5.5, 0.4, 13), yaw=-2.6, armR=-1.45, light=1.0)
    return S, dict(eye=(0, 1.6, 20), tgt=(0, 4.2, 5), fov=40, shadow_c=(0, 0, 8), shadow_r=18), 0.42


def s_kneel(t, lt, d):
    S = B.Scene(); hall(S, z0=-40, z1=24, lights=0.5)
    B.fig(S, (0, 0.4, 6.5), eye=1.0, talk=K.talk("kade", t))
    sh = 0.0
    if t > t_drop + 0.25: sh = 0.12 * math.exp(-(t - t_drop - 0.25) * 3)
    z = lerp(12.0, 10.6, sm(lt / d))
    return S, dict(eye=(0.3 + sh * math.sin(t * 50), 4.9 + sh * math.cos(t * 43), z), tgt=(0.1, 4.75, 6.5), fov=34, shadow_c=(0, 0, 6), shadow_r=12), 0.4


def s_dark(t, lt, d):
    S = B.Scene(); hall(S, z0=-40, z1=30, lights=0.4)
    B.fig(S, (0, 0.4, 6.5), eye=1.0)
    for i, (x, z, yaw) in enumerate(((-6, 12, 2.4), (-3.5, 15, 2.8), (3.5, 15, -2.8), (6, 12, -2.4))):
        off = sm((lt - 0.25 - i * 0.18) / 0.08)
        B.alien(S, (x, 0.4, z), yaw=yaw, armR=lerp(-1.45, -0.4, off), light=1 - off)
    return S, dict(eye=(0, 9, 30), tgt=(0, 3, 8), fov=42, shadow_c=(0, 0, 10), shadow_r=20), 0.5


def s_run(t, lt, d):
    if lt < 1.4:
        S = B.Scene(); hall(S, z0=-60, z1=24, lights=0.4)
        B.alien(S, (0.5, 0.4, 6 - lt * 9), yaw=math.pi, rifle=False, **walkp(t, 13, 0.8))
        return S, dict(eye=(0, 5, 18), tgt=(0, 4, -10), fov=44, shadow_c=(0, 0, -2), shadow_r=24), 0.45
    k = sm((lt - 1.4) / 2.6)
    S = B.Scene(); earth(S, (0, -30, 0)); vault(S, (0, 12, 0), 0.9, t=t)
    ship(S, vl((-6, 6, 22), (30, 14, 40), k), yaw=-0.8 + 1.6 * k)
    return S, dict(eye=vl((-4, 10, 34), (-14, 10, 78), k), tgt=(0, 6, 0), fov=42, stars=1.0, fogd=0.002, shadow_r=40), 0.5


SHOTS = dict(hook=s_hook, vault=s_vault, crew=s_crew, captain=s_captain, open=s_open, grave=s_grave, kneel=s_kneel, dark=s_dark, run=s_run)
HARD = {"vault", "open", "grave", "kneel", "dark"}
K.HARD_CUTS |= HARD
K.bounds({"kneel": t_drop})


def shot_at(t):
    idx = max(i for i, b in enumerate(K.BOUNDS) if b[1] <= t + 1e-6); return K.BOUNDS[idx]


def gl_frame(ta):
    name, st, en = shot_at(ta)
    fn = SHOTS[name]
    try: res = fn(ta, ta - st, en - st)
    except TypeError: res = fn(ta, ta - st)
    S, cam, fy = res[:3]; extra = res[3] if len(res) > 3 else {}
    img, glows, VP = B.render(S, **cam)
    return B.post(img, fy), glows, extra, name


KEYW = {"NEVER", "WAKE", "HUMANS.", "HUMANS", "ELEVEN", "THOUSAND", "001", "GRAVE.", "KNEEL", "KNEEL...", "LEAVE", "PLANET.", "DARK.", "RULE.", "RAN."}
cap = N.make_captions(KEYW)
CACHE = {}


def frame(t):
    ta = math.floor(t * STEP) / STEP  # 12 fps stop-motion
    if ta not in CACHE:
        CACHE.clear(); CACHE[ta] = gl_frame(ta)
    img, glows, extra, name = CACHE[ta]
    bgra = cv2.cvtColor(img, cv2.COLOR_RGB2BGRA)
    bgra = np.ascontiguousarray(bgra); surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_operator(cairo.OPERATOR_ADD)
    for (x, y, r, col, a) in glows:
        if -300 < x < W + 300 and -300 < y < H + 300: K.glow(c, x, y, max(10, r), col, 0.55 * a)
    c.set_operator(cairo.OPERATOR_OVER)
    if extra.get("fog"): N.fog(c, t * 3, 500, 1700, 0.9 * extra["fog"], seed=9, n=30)
    if name == "kneel": K.flash(c, t, t_drop + 0.25, col=(0.85, 0.97, 1), dur=0.25, a=0.85)
    if name == "open": K.flash(c, t, T("open")["start"] + 0.4, col=ICE, dur=0.2, a=0.6)
    nxt = [b for b in K.BOUNDS if b[1] > t]
    if nxt and nxt[0][0] in HARD and nxt[0][1] - t < 0.06: c.set_source_rgba(1, 1, 1, 0.8); c.paint()
    K.vignette(c, 0.5)
    if t > 2.1 and t <= T("run")["end"] + 0.2: cap(c, t)
    N.hook_text(c, t, "NEVER WAKE", "THE HUMANS", t1=2.1)
    N.end_card(c, t, T("run")["end"] + 0.15, "KNEEL / OR LEAVE?", "PART 2 \u00b7 TOMORROW 6 PM")
    f = min(1.0, (TOTAL - t) / 0.6)
    if f < 1: c.set_source_rgba(0, 0, 0, 1 - max(0, f)); c.paint()
    surf.flush()
    return bgra


def main():
    if sys.argv[1:2] == ["stills"]:
        times = [float(x) for x in sys.argv[2:]]
        tiles = [cv2.resize(frame(t)[..., :3], (270, 480), interpolation=cv2.INTER_AREA) for t in times]
        while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(f"{D}/stills.jpg", np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); return
    if sys.argv[1:2] == ["audio"]:
        import nwmusic as M
        o = T("open")["start"]; d = T("dark")["start"]
        M.SFX["click"] = lambda: M.bp(M.rng.normal(0, 1, int(0.03 * M.SR)), 2500, 9000) * M.env(int(0.03 * M.SR), 0.0005, 0.004) * 1.5
        M.SFX["snap"] = lambda: np.concatenate([M.SFX["click"](), np.zeros(int(0.04 * M.SR)), M.SFX["click"]() * 0.8])
        ex = [(T("crew")["start"] - 0.2, "metal", 0.6), (o + 0.4, "hiss", 0.9), (o + 0.5, "lock", 0.6),
              (d + 0.25, "powerdown", 0.5), (d + 0.43, "powerdown", 0.45), (d + 0.61, "powerdown", 0.45), (d + 0.79, "powerdown", 0.4),
              (T("run")["start"] + 0.1, "alarm", 0.35)]
        for b in K.BOUNDS[1:]: ex.append((b[1], "snap", 0.5))          # brick snap on every cut
        for tt in np.arange(T("crew")["start"], T("crew")["end"], 0.42): ex.append((tt, "click", 0.25))   # plastic footsteps
        for tt in np.arange(T("run")["start"], T("run")["start"] + 1.4, 0.24): ex.append((tt, "click", 0.3))
        M.build(D, drop=t_drop + 0.25, hard_cuts=tuple(HARD), extra=ex, hum_until=T("run")["start"] + 1.4)
        return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", f"{D}/_tmp_video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(f"{D}/_tmp_video.mp4", f"{D}/_video.mp4")
    print("video done", TOTAL)


if __name__ == "__main__":
    main()
