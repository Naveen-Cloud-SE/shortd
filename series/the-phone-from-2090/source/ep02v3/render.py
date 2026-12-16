"""The Phone from 2090, Ep 2 (Bolt) rebuilt in the v3 style: colourful twilight beach, keyframed cameras,
lip-sync, expressions, beam / buzz / alert effects, short-phrase gold subtitles, cliffhanger end card."""
import sys, json, math, subprocess
import numpy as np, soundfile as sf, cairocffi as cairo
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import hd2d
from hd2d import person
from shortkit import rrect
import cartoon

W, H, FPS = 1080, 1920, 30
D = "/home/claude/cine/ep2v3"
tm = json.load(open(f"{D}/timing.json")); L = tm["lines"]; TOTAL = tm["total"]
hd2d.PEOPLE["riya2090"] = dict(hd2d.PEOPLE["riya"], shirt=(1.0, 0.55, 0.20), pants=(0.20, 0.28, 0.45))
CYAN = (0.40, 0.92, 1.0); RED = (1.0, 0.22, 0.30)


def T(scene): return next(l for l in L if l["scene"] == scene)
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k


v, sr = sf.read(f"{D}/voice.wav", dtype="float32")
if v.ndim > 1: v = v.mean(axis=1)
hop = sr // FPS
env = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(len(v) // hop + 2)])
env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6)


def talk(who, t):
    for l in L:
        if l["speaker"] == who and l["start"] <= t <= l["end"]:
            return float(np.clip(env[min(len(env) - 1, int(t * FPS))] * 1.25, 0, 1))
    return 0.0


# ---------------- the beach set (bright twilight)
STARS = [((i * 263.7) % W, (i * 151.3) % 900, 2 + i % 3) for i in range(90)]


def beach(c, t, scroll=0.0, beam=0.0):
    g = cairo.LinearGradient(0, 0, 0, 1120)
    g.add_color_stop_rgb(0, 0.09, 0.06, 0.30); g.add_color_stop_rgb(0.45, 0.30, 0.13, 0.52)
    g.add_color_stop_rgb(0.80, 0.80, 0.32, 0.55); g.add_color_stop_rgb(1, 1.0, 0.62, 0.45)
    c.set_source(g); c.rectangle(-600, -600, W + 1200, 1720); c.fill()
    for i, (x, y, r) in enumerate(STARS):
        a = 0.45 + 0.45 * math.sin(t * 2.5 + i * 1.7)
        c.set_source_rgba(1, 1, 0.92, a * (1 - y / 1100)); c.arc((x - scroll * 0.03) % W, y, r, 0, 7); c.fill()
    mx, my = 830 - scroll * 0.05, 330
    g = cairo.RadialGradient(mx, my, 80, mx, my, 330); g.add_color_stop_rgba(0, 1, 0.95, 0.85, 0.35); g.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
    c.set_source(g); c.arc(mx, my, 330, 0, 7); c.fill()
    c.set_source_rgb(1, 0.97, 0.88); c.arc(mx, my, 90, 0, 7); c.fill()
    c.set_source_rgba(0.85, 0.80, 0.78, 0.5); c.arc(mx - 25, my - 20, 18, 0, 7); c.fill(); c.arc(mx + 30, my + 25, 12, 0, 7); c.fill()
    # far islands
    c.set_source_rgb(0.42, 0.20, 0.50)
    ox = -scroll * 0.15
    c.move_to(-600, 1110); c.curve_to(ox + 100, 1010, ox + 260, 1020, ox + 420, 1110); c.fill()
    c.move_to(ox + 650, 1110); c.curve_to(ox + 760, 1040, ox + 980, 1030, ox + 1700, 1110); c.line_to(ox + 1700, 1120); c.line_to(-600, 1120); c.fill()
    # sea
    g = cairo.LinearGradient(0, 1100, 0, 1330); g.add_color_stop_rgb(0, 0.20, 0.32, 0.68); g.add_color_stop_rgb(1, 0.10, 0.62, 0.80)
    c.set_source(g); c.rectangle(-600, 1100, W + 1200, 240); c.fill()
    for k in range(14):  # moon path shimmer
        yy = 1115 + k * 15; w_ = 30 + k * 9
        c.set_source_rgba(1, 0.95, 0.80, 0.55 - k * 0.03); rrect(c, mx - w_ / 2 + 12 * math.sin(t * 2 + k), yy, w_, 5, 2); c.fill()
    for k in range(4):
        y = 1150 + k * 45; c.set_source_rgba(1, 1, 1, 0.28 - k * 0.05); c.set_line_width(5); c.move_to(-600, y)
        for x in range(-600, W + 640, 40): c.line_to(x, y + 8 * math.sin((x + scroll * 0.4) / 60 + t * 2 + k))
        c.stroke()
    # sand
    g = cairo.LinearGradient(0, 1300, 0, H); g.add_color_stop_rgb(0, 1.0, 0.80, 0.66); g.add_color_stop_rgb(1, 0.94, 0.58, 0.52)
    c.set_source(g)
    c.move_to(-600, 1330); c.curve_to(300, 1290 + 10 * math.sin(t), 700, 1310, W + 600, 1295); c.line_to(W + 600, H + 1200); c.line_to(-600, H + 1200); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(12)
    c.move_to(-600, 1330); c.curve_to(300, 1290 + 10 * math.sin(t), 700, 1310, W + 600, 1295); c.stroke()
    # ground props, repeating every 1800 px while scrolling
    for base in (0, 1800, -1800):
        ox = base - scroll
        if -900 < ox < W + 900:
            palm(c, ox + 70, 1420, 1.0, t); palm(c, ox + 1010, 1390, 0.85, t + 1)
            umbrella(c, ox + 860, 1560, t); castle(c, ox + 200, 1700); shells(c, ox)
    if beam > 0:  # cyan light pool on the sand
        g = cairo.RadialGradient(W / 2, 1640, 10, W / 2, 1640, 420); g.add_color_stop_rgba(0, *CYAN, 0.45 * beam); g.add_color_stop_rgba(1, *CYAN, 0)
        c.set_source(g); c.save(); c.translate(W / 2, 1640); c.scale(1, 0.3); c.translate(-W / 2, -1640); c.arc(W / 2, 1640, 420, 0, 7); c.restore(); c.fill()


def palm(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.55, 0.32, 0.25); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 0); c.curve_to(10, -200, 60, -380, 40, -520); c.stroke()
    c.set_source_rgba(0.35, 0.20, 0.18, 0.5); c.set_line_width(4)
    for k in range(8): yy = -60 * k - 20; c.move_to(-14 + 5 * k / 2, yy); c.line_to(18 + 5 * k / 2, yy - 8); c.stroke()
    sw = 0.06 * math.sin(t * 1.4)
    for i, a in enumerate([-2.6, -2.0, -1.4, -0.9, -0.3, 0.3]):
        a += sw
        c.save(); c.translate(40, -520); c.rotate(a + math.pi / 2)
        c.set_source_rgb(0.10, 0.62 + 0.04 * (i % 2), 0.48)
        c.move_to(0, 0); c.curve_to(60, -40, 180, -30, 240, 40); c.curve_to(170, 10, 70, 20, 0, 0); c.fill(); c.restore()
    c.set_source_rgb(0.45, 0.28, 0.18); c.arc(30, -505, 16, 0, 7); c.fill(); c.arc(56, -500, 15, 0, 7); c.fill()
    c.restore()


def umbrella(c, x, y, t):
    c.set_source_rgb(0.95, 0.95, 0.95); c.set_line_width(8); c.move_to(x, y); c.line_to(x - 20, y - 260); c.stroke()
    for i in range(6):
        a0 = math.pi + i * math.pi / 6; a1 = a0 + math.pi / 6
        c.set_source_rgb(*((1.0, 0.30, 0.40) if i % 2 == 0 else (1, 0.95, 0.85)))
        c.move_to(x - 20, y - 300); c.arc(x - 20, y - 260, 170, a0, a1); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.15); c.save(); c.translate(x - 10, y + 10); c.scale(1, 0.18); c.arc(0, 0, 150, 0, 7); c.restore(); c.fill()


def castle(c, x, y):
    c.set_source_rgb(0.92, 0.66, 0.45)
    c.rectangle(x - 70, y - 60, 140, 60); c.fill(); c.rectangle(x - 90, y - 110, 50, 110); c.fill(); c.rectangle(x + 40, y - 110, 50, 110); c.fill()
    for xx in (x - 90, x + 40):
        for k in range(3): c.rectangle(xx + k * 18, y - 124, 12, 14); c.fill()
    c.set_source_rgb(0.80, 0.50, 0.34); rrect(c, x - 18, y - 40, 36, 40, 16); c.fill()
    c.set_source_rgb(1, 0.3, 0.4); c.move_to(x + 65, y - 110); c.line_to(x + 65, y - 170); c.stroke()
    c.move_to(x + 65, y - 170); c.line_to(x + 100, y - 158); c.line_to(x + 65, y - 146); c.fill()


def shells(c, ox):
    for i, (x, y, col) in enumerate([(480, 1850, (1, 0.5, 0.4)), (640, 1760, (1, 0.85, 0.5)), (980, 1830, (0.95, 0.6, 0.8))]):
        c.save(); c.translate(ox + x, y); c.set_source_rgb(*col)
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            c.move_to(0, 0); c.line_to(math.cos(a - 0.3) * 12, math.sin(a - 0.3) * 12); c.line_to(math.cos(a) * 34, math.sin(a) * 34); c.line_to(math.cos(a + 0.3) * 12, math.sin(a + 0.3) * 12)
        c.close_path(); c.fill(); c.restore()


# ---------------- props
def phone(c, x, y, s, t, glow=1.0, alert=False, rot=0.0, buzz=0.0):
    col = RED if alert else CYAN
    x += buzz * 6 * math.sin(t * 70)
    g = cairo.RadialGradient(x, y, 5, x, y, 200 * s); g.add_color_stop_rgba(0, *col, 0.55 * glow); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, 200 * s, 0, 7); c.fill()
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.set_source_rgb(0.08, 0.08, 0.12); rrect(c, -40, -70, 80, 140, 16); c.fill()
    g = cairo.LinearGradient(0, -60, 0, 60); g.add_color_stop_rgb(0, *col); g.add_color_stop_rgb(1, 0.15, 0.30, 0.65)
    c.set_source(g); rrect(c, -33, -61, 66, 122, 10); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8); rrect(c, -22, -30, 44, 12, 5); c.fill(); rrect(c, -22, -10, 32, 12, 5); c.fill()
    c.restore()
    if buzz > 0:
        for k in range(3):
            c.set_source_rgba(*col, 0.7 * buzz); c.set_line_width(6)
            r = 70 * s + 26 * k + 10 * math.sin(t * 20)
            c.arc(x, y, r, -0.7, 0.7); c.stroke(); c.arc(x, y, r, math.pi - 0.7, math.pi + 0.7); c.stroke()


def beam_light(c, x, top, bot, w0, w1, k, t):
    if k <= 0: return
    g = cairo.LinearGradient(0, top, 0, bot); g.add_color_stop_rgba(0, *CYAN, 0.65 * k); g.add_color_stop_rgba(1, *CYAN, 0.12 * k)
    c.set_source(g); c.move_to(x - w0, top); c.line_to(x + w0, top); c.line_to(x + w1, bot); c.line_to(x - w1, bot); c.close_path(); c.fill()
    for i in range(24):  # rising sparkles in the beam
        ph = (t * 0.5 + i / 24) % 1; yy = lerp(bot, top, ph); half = lerp(w1, w0, ph) * 0.85
        xx = x + half * math.sin(i * 2.3 + t)
        c.set_source_rgba(0.85, 1, 1, k * math.sin(ph * math.pi)); c.arc(xx, yy, 4 + i % 3, 0, 7); c.fill()


def ship(c, x, y, s, t, beam=0.0): cartoon.T_ABS[0] = t; cartoon.ship(c, x, y, s, t, beam=0.0)


def bolt(c, x, y, s, t, mood="happy", wave=0.0, tilt=0.0):
    cartoon.T_ABS[0] = t; cartoon.bolt(c, x, y, s, t, talk=talk("bolt", t), mood=mood, wave=wave, tilt=tilt)


def riya(c, x, y, s, t, emotion="neutral", look=0.0, arm_out=0.0, arm_l=0.0, walk=0.0, sweat=0.0):
    c.save(); c.translate(x, y); c.rotate(0.012 * math.sin(t * 1.3)); c.translate(-x, -y)
    person(c, x, y, s=s, kind="riya2090", t=t, emotion=emotion, talk=talk("riya", t), look=look, arm_out=arm_out, arm_l=arm_l, walk=walk, sweat=sweat)
    c.restore()


def hand_r(x, y, s, out=1.0): return (x + lerp(118, 172, out) * s, y + lerp(-357, -534, out) * s)


def cam(c, z, fx, fy):
    half = W / (2 * z); fx = min(max(fx, half - 300), W - half + 300)
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy)


def shake(c, t, t0, amp=14):
    if t > t0: c.translate(amp * math.exp(-(t - t0) * 4) * math.sin(t * 55), amp * 0.6 * math.exp(-(t - t0) * 4) * math.cos(t * 47))


def vignette(c, a=0.5):
    g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.04, 0.02, 0.10, a)
    c.set_source(g); c.paint()


# ---------------- shots
HOOK_SLAM = 1.6


def shot_hook(c, t, p):
    # the ship roars overhead, the beam slams down on Riya, Bolt's silhouette drops inside it
    c.save(); shake(c, t, HOOK_SLAM, 18); cam(c, lerp(1.35, 1.05, sm(t / 3.6)), 540, lerp(700, 1000, sm(t / 3.6)))
    k = sm((t - HOOK_SLAM) / 0.25)
    beach(c, t, beam=k)
    sx = lerp(-400, 540, sm(t / 1.5))
    beam_light(c, sx, 420, 1640, 60, 330, k, t)
    if t > HOOK_SLAM: bolt(c, 540, lerp(480, 900, sm((t - HOOK_SLAM) / 2.0)), 0.55, t, mood="serious")
    ship(c, sx, 380, 1.3, t)
    riya(c, 540, 1720, 0.95, t, emotion="shock" if t > HOOK_SLAM else "neutral", look=-0.2, arm_out=0.0, sweat=k * 0.6)
    phone(c, *hand_r(540, 1720, 0.95, 0.0), 0.55, t, glow=1.0)
    c.restore(); vignette(c, 0.45)
    if HOOK_SLAM <= t < HOOK_SLAM + 0.12: c.set_source_rgba(0.85, 1, 1, 0.8 * (1 - (t - HOOK_SLAM) / 0.12)); c.paint()


def shot_recap(c, t, p):
    # memory: Riya finds the glowing phone in the sand; dreamy purple frame
    c.save(); cam(c, lerp(1.05, 1.2, sm(p)), 540, 1150)
    beach(c, t - 3)
    kneel = 1700
    riya(c, 430, kneel, 1.0, t, emotion="shock" if p < 0.5 else "smile", look=0.5, arm_out=lerp(0, 1, sm(p * 3)))
    hx, hy = hand_r(430, kneel, 1.0, sm(p * 3))
    phone(c, lerp(560, hx, sm(p * 3)), lerp(1760, hy, sm(p * 3)), 0.6, t, glow=1.2)
    if p > 0.45:  # message bubble
        a = sm((p - 0.45) * 5)
        c.set_source_rgba(0.12, 0.45, 1.0, 0.92 * a); rrect(c, 560, 900, 420, 170, 40); c.fill()
        c.move_to(620, 1060); c.line_to(660, 1120); c.line_to(700, 1060); c.fill()
        ftext(c, "FROM: RIYA", 770, 950, 50, fill=(1, 0.86, 0.15), a=a, sw=8)
        ftext(c, "SENT: 2090", 770, 1020, 50, fill=(1, 1, 1), a=a, sw=8)
    c.restore()
    c.set_source_rgba(0.45, 0.20, 0.70, 0.18); c.paint()
    g = cairo.RadialGradient(W / 2, H / 2, 380, W / 2, H / 2, 1100); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.25, 0.08, 0.40, 0.8)
    c.set_source(g); c.paint()
    ftext(c, "YESTERDAY...", W / 2, 260, 80, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.45, 0.08, 0.50), sw=14, a=sm(p * 6))


def shot_beamdown(c, t, p):
    # low angle from behind Riya: tilt up the beam as Bolt sinks toward her
    c.save(); cam(c, lerp(1.25, 1.0, sm(p)), 540, lerp(650, 1000, sm(p)))
    beach(c, t, beam=1)
    beam_light(c, 540, 420, 1640, 60, 330, 1.0, t)
    bolt(c, 540, lerp(520, 980, sm(p)), 0.62, t, mood="happy")
    ship(c, 540, 380, 1.3, t)
    riya(c, 300, 2050, 1.35, t, emotion="shock", look=0.6, arm_out=0.0, sweat=0.4)
    phone(c, *hand_r(300, 2050, 1.35, 0.0), 0.7, t, glow=0.9)
    c.restore(); vignette(c, 0.35)


def shot_hello(c, t, p):
    # two-shot, then push in on Bolt as he waves
    c.save(); cam(c, lerp(1.0, 1.35, sm((p - 0.35) / 0.5)), lerp(540, 720, sm((p - 0.35) / 0.5)), lerp(1050, 1000, sm(p)))
    beach(c, t, beam=0.5)
    beam_light(c, 760, 420, 1640, 50, 260, 0.35, t)
    ship(c, 760, 360, 1.0, t)
    bolt(c, 760, 1060, 0.85, t, mood="happy", wave=1.0 if p < 0.6 else 0.3)
    lean = -0.4 if p < 0.3 else 0.0
    riya(c, 290, 1880, 1.1, t, emotion="shock" if p < 0.5 else "neutral", look=0.8, arm_out=0.0, sweat=0.3)
    phone(c, *hand_r(290, 1880, 1.1, 0.0), 0.62, t, glow=0.8)
    c.restore(); vignette(c, 0.35)


def shot_hide(c, t, p):
    # close-up: she whips the phone behind her back, eyes darting
    c.save(); cam(c, 1.0, 540, 900)
    beach(c, t, beam=0.3)
    c.set_source_rgba(0.10, 0.05, 0.25, 0.22); c.paint()
    hide = sm(p * 5)
    hx, hy = hand_r(540, 2600, 2.1, 0.0)
    if hide < 1: phone(c, lerp(hx, 300, hide), lerp(hy, 1900, hide), 1.1, t, glow=1 - hide)
    look = -0.6 if (t % 1.4) < 0.7 else 0.6
    riya(c, 540, 2600, 2.1, t, emotion="smile" if p > 0.3 else "shock", look=look, arm_out=0.0, sweat=sm(p))
    c.restore(); vignette(c, 0.45)


def shot_buzz(c, t, p):
    # behind her back: the phone glows through her fingers and buzzes; then her eyes go wide
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 900)
    beach(c, t, beam=0.3)
    c.set_source_rgba(0.08, 0.04, 0.22, 0.45); c.paint()
    riya(c, 540, 2600, 2.1, t, emotion="neutral" if p < 0.45 else "shock", look=0.0, sweat=1.0)
    b = 1.0 if p > 0.35 else 0.0
    phone(c, 215, 1690, 1.0, t, glow=0.6 + 0.6 * b, buzz=b, rot=0.25)
    c.restore(); vignette(c, 0.65)


def shot_msg(c, t, p):
    # the phone screen fills the frame; RUN! hits with a shake and red flash
    c.set_source_rgb(0.04, 0.02, 0.10); c.paint()
    run_t = T("msg")["end"] - 0.55
    c.save(); shake(c, t, run_t, 22); c.translate(W / 2, 960); z = lerp(0.85, 1.0, sm(p * 2)) + (0.06 if t > run_t else 0); c.scale(z, z); c.translate(-W / 2, -960)
    cartoon.T_ABS[0] = t
    cartoon.phone_screen(c, t, "12:00", ["New message!", "Don't trust", "the robot. RUN!"], 0.3 + 3.2 * sm(p / 0.75), alert=True)
    c.restore()
    if t > run_t: c.set_source_rgba(1, 0.1, 0.2, 0.35 * math.exp(-(t - run_t) * 3)); c.paint()
    vignette(c, 0.6)


def shot_run(c, t, p):
    # tracking shot: the beach scrolls past as she sprints, footprints and speed lines behind her
    scroll = 900 * p
    c.save(); cam(c, 1.1, 540, 1150)
    beach(c, t, scroll=scroll, beam=0.0)
    ship(c, 540 - 200 * p, 330, 0.8, t)
    for k in range(6):
        fx = 470 - k * 70 - (scroll % 70)
        c.set_source_rgba(0.75, 0.45, 0.40, 0.5 - k * 0.07); c.save(); c.translate(fx, 1855 + (12 if k % 2 else -12)); c.scale(1, 0.4); c.arc(0, 0, 16, 0, 7); c.restore(); c.fill()
    bob = abs(math.sin(t * 13)) * 22
    riya(c, 560, 1850 - bob, 1.0, t, emotion="shock", look=0.9, walk=1.8, sweat=0.8)
    c.restore()
    for i in range(7):
        y = 900 + 110 * i; ln = 160 + 80 * ((i * 37) % 3); x0 = 380 - ((t * 1400 + i * 300) % 600)
        c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(7); c.move_to(x0, y); c.line_to(x0 + ln, y); c.stroke()
    vignette(c, 0.35)


def shot_chase(c, t, p):
    # Bolt zooms after her, arm out, pleading; camera pans with him
    c.save(); cam(c, 1.0, lerp(450, 640, sm(p)), 1000)
    beach(c, t, scroll=900 + 500 * p)
    ship(c, 400, 330, 0.75, t)
    bolt(c, lerp(100, 520, sm(p)), 1060, 0.9, t, mood="worried", wave=0.8, tilt=0.18)
    for i in range(5):
        c.set_source_rgba(*CYAN, 0.35); c.set_line_width(8); x = lerp(100, 520, sm(p)) - 220 - 40 * i
        c.move_to(x, 1000 + 40 * i); c.line_to(x - 150, 1000 + 40 * i); c.stroke()
    riya(c, lerp(800, 930, p), 1800, 0.8, t, emotion="shock", look=-0.9, walk=1.8, sweat=0.8)
    c.restore(); vignette(c, 0.35)


def shot_end(c, t, p):
    # face-off: robot (cyan) vs phone (red), question hangs between them
    c.save(); cam(c, lerp(1.08, 1.0, sm(p)), 540, 960)
    beach(c, t, scroll=1400)
    c.set_source_rgba(0.06, 0.03, 0.18, 0.55); c.paint()
    g = cairo.RadialGradient(250, 1000, 20, 250, 1000, 600); g.add_color_stop_rgba(0, *CYAN, 0.35); g.add_color_stop_rgba(1, *CYAN, 0); c.set_source(g); c.paint()
    g = cairo.RadialGradient(830, 1000, 20, 830, 1000, 600); g.add_color_stop_rgba(0, *RED, 0.35); g.add_color_stop_rgba(1, *RED, 0); c.set_source(g); c.paint()
    bolt(c, 260, 1050, 0.8, t, mood="worried", tilt=0.05)
    phone(c, 830, 1050, 2.0, t, glow=1.3, alert=True, rot=-0.1, buzz=0.3)
    c.restore()
    k = sm((p - 0.15) * 4)
    c.save(); c.translate(W / 2, 520); sc = 0.7 + 0.3 * k + 0.04 * math.sin(t * 4); c.scale(sc, sc)
    ftext(c, "ROBOT", -270, 0, 100, font="Luckiest Guy", fill=CYAN, stroke=(0.05, 0.15, 0.35), sw=16, a=k)
    ftext(c, "OR", -20, 0, 70, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.2, 0.05, 0.3), sw=14, a=k)
    ftext(c, "PHONE?", 240, 0, 100, font="Luckiest Guy", fill=(1, 0.40, 0.45), stroke=(0.35, 0.02, 0.10), sw=16, a=k)
    c.restore()
    vignette(c, 0.5)


def shot_end2(c, t, p):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.10, 0.06, 0.32); g.add_color_stop_rgb(0.6, 0.45, 0.15, 0.55); g.add_color_stop_rgb(1, 1.0, 0.50, 0.45)
    c.set_source(g); c.paint()
    for i, (x, y, r) in enumerate(STARS): c.set_source_rgba(1, 1, 0.9, 0.4 + 0.4 * math.sin(t * 3 + i)); c.arc(x, y + 300, r, 0, 7); c.fill()
    c.save(); c.translate(W / 2, 720); z = 0.6 + 0.4 * sm(p * 4); c.scale(z, z)
    beam_light(c, 0, 40, 520, 50, 230, 0.8, t); ship(c, 0, 0, 1.2, t); bolt(c, 0, 380, 0.5, t, mood="worried"); c.restore()
    k = sm((p - 0.1) * 5)
    c.save(); c.translate(W / 2, 1300); sc = 0.6 + 0.4 * k + 0.03 * math.sin(t * 5); c.scale(sc, sc); c.rotate(-0.04)
    ftext(c, "EPISODE 3", 0, -70, 140, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.80, 0.08, 0.35), sw=20, a=k)
    ftext(c, "TOMORROW!", 0, 80, 120, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.80, 0.08, 0.35), sw=18, a=k); c.restore()
    ftext(c, "Follow so you don't miss it", W / 2, 1560, 56, a=sm((p - 0.4) * 5))


SHOTS = dict(hook=shot_hook, recap=shot_recap, beamdown=shot_beamdown, hello=shot_hello, hide=shot_hide, buzz=shot_buzz,
             msg=shot_msg, run=shot_run, chase=shot_chase, end=shot_end, end2=shot_end2)
BOUNDS = []
for i, l in enumerate(L): BOUNDS.append([l["scene"], 0.0 if i == 0 else l["start"] - 0.3, None])
for i in range(len(BOUNDS)): BOUNDS[i][2] = BOUNDS[i + 1][1] if i + 1 < len(BOUNDS) else TOTAL
HARD_CUTS = {"msg", "run", "buzz"}


# ---------------- text
def ftext(c, s_, x, y, size, font="Lilita One", fill=(1, 1, 1), stroke=(0.18, 0.05, 0.30), sw=12, shadow=True, a=1.0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e = c.text_extents(s_); x0 = x - e[4] / 2; y0 = y + size * 0.36
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        c.move_to(x0 + 5, y0 + 7); c.text_path(s_); c.set_source_rgba(0, 0, 0, 0.35 * a); c.set_line_width(sw); c.stroke_preserve(); c.fill()
    c.move_to(x0, y0); c.text_path(s_); c.set_source_rgba(*stroke, a); c.set_line_width(sw); c.stroke_preserve()
    c.set_source_rgba(*fill, a); c.fill()
    return e[4]


KEY = {"robot", "sky", "phone", "phone.", "riya's", "herself", "2090", "ninety.", "ship", "bolt.", "trust", "run!", "ran.", "buzzed.", "lying...", "everything!", "wants", "light."}
CUT_WORDS = {"run!": RED}


def phrases(line):
    words = line["text"].split(); groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 3 or w[-1] in ".,?!" or w.endswith("..."): groups.append(cur); cur = []
    if cur: groups.append(cur)
    lens = [sum(len(w) + 1 for w in g) for g in groups]; tot = sum(lens); acc = 0; out = []
    for g, n in zip(groups, lens):
        a = line["start"] + (line["end"] - line["start"]) * acc / tot; acc += n
        b = line["start"] + (line["end"] - line["start"]) * acc / tot; out.append((g, a, b))
    return out


def subtitles(c, t):
    for l in L:
        if l["scene"] in ("end2",): continue
        ph = phrases(l)
        for j, (g, a, b) in enumerate(ph):
            nxt = ph[j + 1][1] if j + 1 < len(ph) else b + 0.12
            if a <= t < nxt:
                size = 84; c.select_font_face("Lilita One", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
                sp = c.text_extents(" ")[4] + 6
                widths = [c.text_extents(w)[4] for w in g]; tw = sum(widths) + sp * (len(g) - 1)
                pop = 1 + 0.10 * (1 - sm((t - a) / 0.12))
                c.save(); c.translate(W / 2, 1470); c.scale(pop, pop); x = -tw / 2
                for w, ww in zip(g, widths):
                    lw = w.lower().strip(",?")
                    col = CUT_WORDS.get(lw, (1, 0.84, 0.12) if (lw in KEY or lw.strip(".!") in KEY) else (1, 1, 1))
                    ftext(c, w, x + ww / 2, 0, size, fill=col, sw=14); x += ww + sp
                c.restore()


def hook_title(c, t):
    t0, t1 = 2.0, 3.7
    if t0 < t < t1:
        k = sm((t - t0) / 0.25) * (1 - sm((t - t1 + 0.25) / 0.25))
        c.save(); c.translate(W / 2, 300); sc = 0.8 + 0.2 * sm((t - t0) / 0.25); c.scale(sc, sc)
        ftext(c, "THE PHONE FROM", 0, -62, 92, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.10, 0.20, 0.50), sw=16, a=k)
        ftext(c, "2090 · EP 2", 0, 58, 110, font="Luckiest Guy", fill=CYAN, stroke=(0.10, 0.20, 0.50), sw=16, a=k); c.restore()


SURF_B = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)


def draw_shot(surf, idx, t):
    name, st, en = BOUNDS[idx]
    c = cairo.Context(surf); c.set_source_rgb(0, 0, 0); c.paint()
    hd2d.T_ABS[0] = t
    SHOTS[name](c, t, (t - st) / max(0.1, en - st))


def frame(t, out):
    idx = max(i for i, b in enumerate(BOUNDS) if b[1] <= t + 1e-6)
    draw_shot(out, idx, t)
    XF = 0.28
    if idx + 1 < len(BOUNDS) and BOUNDS[idx + 1][0] not in HARD_CUTS:
        nxt = BOUNDS[idx + 1][1]
        if nxt - t < XF:
            draw_shot(SURF_B, idx + 1, t)
            c = cairo.Context(out); c.set_source_surface(SURF_B, 0, 0); c.paint_with_alpha(1 - (nxt - t) / XF)
    c = cairo.Context(out)
    if idx + 1 < len(BOUNDS) and BOUNDS[idx + 1][0] in HARD_CUTS and 0 < BOUNDS[idx + 1][1] - t < 0.06:
        c.set_source_rgba(1, 1, 1, 0.8); c.paint()
    subtitles(c, t); hook_title(c, t)
    f = min(1.0, t / 0.12, (TOTAL - t) / 0.6)
    if f < 1: c.set_source_rgba(0, 0, 0, 1 - max(0, f)); c.paint()


if __name__ == "__main__":
    import cv2
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        times = [float(x) for x in sys.argv[2:]] or [b[1] + (b[2] - b[1]) * k for b in BOUNDS for k in (0.3, 0.75)]
        tiles = []
        for t in times:
            frame(t, out); out.flush()
            img = np.ndarray((H, W, 4), np.uint8, buffer=out.get_data())[..., :3]
            tiles.append(cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA))
        while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]
        cv2.imwrite(f"{D}/stills.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", f"{D}/_tmp_video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        frame(i / FPS, out); out.flush(); ff.stdin.write(bytes(out.get_data()))
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0:
        import os; os.replace(f"{D}/_tmp_video.mp4", f"{D}/_video.mp4")
    print("video done", TOTAL)
