"""v3kit: the channel's "v3" Shorts look (first used on 2090 Ep 2 v3, approved by Naveen 16 Dec 2026).

Bright storybook 2D, keyframed cameras, audio-driven lip-sync, expressions, hard cuts with white flash or
crossfades, 2-3-word pop-in subtitles (Lilita One, gold key words), Luckiest Guy titles, cliffhanger end card,
full sound design. An episode file does:

    import v3kit as K
    K.init("/path/to/folder")            # needs timing.json + voice.wav (from tts_cast.py)
    def shot_x(c, t, p): ...            # one per script line "scene"; p = 0..1 across the shot
    K.SHOTS.update(x=shot_x, ...); K.KEY |= {...}; K.HARD_CUTS |= {...}; K.HOOK = ("LINE 1", "LINE 2", t0, t1)
    K.main()                              # `python3 ep.py stills [t...]` or `python3 ep.py` (renders _video.mp4)

and audio with K.mix(cues) (see mix()). Needs fonts Lilita One + Luckiest Guy in ~/.fonts.
"""
import sys, json, math, subprocess, os
import numpy as np, soundfile as sf, cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d
from hd2d import person
from shortkit import rrect
import cartoon

W, H, FPS = 1080, 1920, 30
CYAN = (0.40, 0.92, 1.0); RED = (1.0, 0.22, 0.30); GOLD = (1, 0.84, 0.12)
D = None; L = []; TOTAL = 0.0; ENV = np.zeros(1)
SHOTS = {}; HARD_CUTS = set(); KEY = set(); CUT_WORDS = {}; NO_SUBS = set(); SUBS_UNTIL = {}
HOOK = None            # (line1, line2, t0, t1, col2)
SUB_Y = 1470
hd2d.PEOPLE["riya2090"] = dict(hd2d.PEOPLE["riya"], shirt=(1.0, 0.55, 0.20), pants=(0.20, 0.28, 0.45))


def init(folder):
    global D, L, TOTAL, ENV
    D = folder
    tm = json.load(open(f"{D}/timing.json")); L = tm["lines"]; TOTAL = tm["total"]
    v, sr = sf.read(f"{D}/voice.wav", dtype="float32")
    if v.ndim > 1: v = v.mean(axis=1)
    hop = sr // FPS
    e = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(len(v) // hop + 2)])
    ENV = e / (np.percentile(e[e > 1e-4], 95) + 1e-6)


def T(scene): return next(l for l in L if l["scene"] == scene)
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k


def talk(who, t):
    for l in L:
        if l["speaker"] == who and l["start"] <= t <= l["end"]:
            return float(np.clip(ENV[min(len(ENV) - 1, int(t * FPS))] * 1.25, 0, 1))
    return 0.0


# ---------------- camera / grading
def cam(c, z, fx, fy, slack=300, clamp_y=False):
    half = W / (2 * z); fx = min(max(fx, half - slack), W - half + slack)
    if clamp_y: hv = H / (2 * z); fy = min(max(fy, hv), H - hv)
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy)


def keys(p, ks):
    """Camera keyframes [(p, z, fx, fy), ...] -> (z, fx, fy) smooth between keys."""
    p = min(max(p, 0.0), 1.0)
    for (a0, *v0), (a1, *v1) in zip(ks, ks[1:]):
        if a0 <= p <= a1:
            k = sm((p - a0) / max(1e-6, a1 - a0)); return tuple(lerp(x, y, k) for x, y in zip(v0, v1))
    return tuple(ks[-1][1:])


def shake(c, t, t0, amp=14):
    if t > t0: c.translate(amp * math.exp(-(t - t0) * 4) * math.sin(t * 55), amp * 0.6 * math.exp(-(t - t0) * 4) * math.cos(t * 47))


def vignette(c, a=0.5, col=(0.04, 0.02, 0.10)):
    g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, *col, a)
    c.set_source(g); c.paint()


def tint(c, col, a): c.set_source_rgba(*col, a); c.paint()


def flash(c, t, t0, col=(1, 1, 1), dur=0.15, a=0.85):
    if t0 <= t < t0 + dur: c.set_source_rgba(*col, a * (1 - (t - t0) / dur)); c.paint()


def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()


# ---------------- sets
STARS = [((i * 263.7) % W, (i * 151.3) % 900, 2 + i % 3) for i in range(90)]


def night_sky(c, t, scroll=0.0, top=(0.09, 0.06, 0.30), mid=(0.30, 0.13, 0.52), low=(0.80, 0.32, 0.55), hor=(1.0, 0.62, 0.45), moon=True, h=1120):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(0.45, *mid); g.add_color_stop_rgb(0.80, *low); g.add_color_stop_rgb(1, *hor)
    c.set_source(g); c.rectangle(-600, -600, W + 1200, h + 600); c.fill()
    for i, (x, y, r) in enumerate(STARS):
        a = 0.45 + 0.45 * math.sin(t * 2.5 + i * 1.7)
        c.set_source_rgba(1, 1, 0.92, a * (1 - y / 1100)); c.arc((x - scroll * 0.03) % W, y, r, 0, 7); c.fill()
    if moon:
        mx, my = 830 - scroll * 0.05, 330
        glow(c, mx, my, 330, (1, 0.95, 0.85), 0.35)
        c.set_source_rgb(1, 0.97, 0.88); c.arc(mx, my, 90, 0, 7); c.fill()
        c.set_source_rgba(0.85, 0.80, 0.78, 0.5); c.arc(mx - 25, my - 20, 18, 0, 7); c.fill(); c.arc(mx + 30, my + 25, 12, 0, 7); c.fill()
        return mx
    return W / 2


def beach(c, t, scroll=0.0, beam=0.0, props=True, **sky):
    mx = night_sky(c, t, scroll, **sky)
    c.set_source_rgb(0.42, 0.20, 0.50)
    ox = -scroll * 0.15
    c.move_to(-600, 1110); c.curve_to(ox + 100, 1010, ox + 260, 1020, ox + 420, 1110); c.fill()
    c.move_to(ox + 650, 1110); c.curve_to(ox + 760, 1040, ox + 980, 1030, ox + 1700, 1110); c.line_to(ox + 1700, 1120); c.line_to(-600, 1120); c.fill()
    g = cairo.LinearGradient(0, 1100, 0, 1330); g.add_color_stop_rgb(0, 0.20, 0.32, 0.68); g.add_color_stop_rgb(1, 0.10, 0.62, 0.80)
    c.set_source(g); c.rectangle(-600, 1100, W + 1200, 240); c.fill()
    for k in range(14):
        yy = 1115 + k * 15; w_ = 30 + k * 9
        c.set_source_rgba(1, 0.95, 0.80, 0.55 - k * 0.03); rrect(c, mx - w_ / 2 + 12 * math.sin(t * 2 + k), yy, w_, 5, 2); c.fill()
    for k in range(4):
        y = 1150 + k * 45; c.set_source_rgba(1, 1, 1, 0.28 - k * 0.05); c.set_line_width(5); c.move_to(-600, y)
        for x in range(-600, W + 640, 40): c.line_to(x, y + 8 * math.sin((x + scroll * 0.4) / 60 + t * 2 + k))
        c.stroke()
    g = cairo.LinearGradient(0, 1300, 0, H); g.add_color_stop_rgb(0, 1.0, 0.80, 0.66); g.add_color_stop_rgb(1, 0.94, 0.58, 0.52)
    c.set_source(g)
    c.move_to(-600, 1330); c.curve_to(300, 1290 + 10 * math.sin(t), 700, 1310, W + 600, 1295); c.line_to(W + 600, H + 1200); c.line_to(-600, H + 1200); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(12)
    c.move_to(-600, 1330); c.curve_to(300, 1290 + 10 * math.sin(t), 700, 1310, W + 600, 1295); c.stroke()
    if props:
        for base in (0, 1800, -1800):
            ox = base - scroll
            if -900 < ox < W + 900:
                palm(c, ox + 70, 1420, 1.0, t); palm(c, ox + 1010, 1390, 0.85, t + 1)
                umbrella(c, ox + 860, 1560); castle(c, ox + 200, 1700); shells(c, ox)
    if beam > 0:
        g = cairo.RadialGradient(W / 2, 1640, 10, W / 2, 1640, 420); g.add_color_stop_rgba(0, *CYAN, 0.45 * beam); g.add_color_stop_rgba(1, *CYAN, 0)
        c.set_source(g); c.save(); c.translate(W / 2, 1640); c.scale(1, 0.3); c.translate(-W / 2, -1640); c.arc(W / 2, 1640, 420, 0, 7); c.restore(); c.fill()


def palm(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.55, 0.32, 0.25); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 0); c.curve_to(10, -200, 60, -380, 40, -520); c.stroke()
    c.set_source_rgba(0.35, 0.20, 0.18, 0.5); c.set_line_width(4)
    for k in range(8): yy = -60 * k - 20; c.move_to(-14 + 2.5 * k, yy); c.line_to(18 + 2.5 * k, yy - 8); c.stroke()
    sw = 0.06 * math.sin(t * 1.4)
    for i, a in enumerate([-2.6, -2.0, -1.4, -0.9, -0.3, 0.3]):
        c.save(); c.translate(40, -520); c.rotate(a + sw + math.pi / 2)
        c.set_source_rgb(0.10, 0.62 + 0.04 * (i % 2), 0.48)
        c.move_to(0, 0); c.curve_to(60, -40, 180, -30, 240, 40); c.curve_to(170, 10, 70, 20, 0, 0); c.fill(); c.restore()
    c.set_source_rgb(0.45, 0.28, 0.18); c.arc(30, -505, 16, 0, 7); c.fill(); c.arc(56, -500, 15, 0, 7); c.fill()
    c.restore()


def umbrella(c, x, y):
    c.set_source_rgb(0.95, 0.95, 0.95); c.set_line_width(8); c.move_to(x, y); c.line_to(x - 20, y - 260); c.stroke()
    for i in range(6):
        a0 = math.pi + i * math.pi / 6
        c.set_source_rgb(*((1.0, 0.30, 0.40) if i % 2 == 0 else (1, 0.95, 0.85)))
        c.move_to(x - 20, y - 300); c.arc(x - 20, y - 260, 170, a0, a0 + math.pi / 6); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.15); c.save(); c.translate(x - 10, y + 10); c.scale(1, 0.18); c.arc(0, 0, 150, 0, 7); c.restore(); c.fill()


def castle(c, x, y):
    c.set_source_rgb(0.92, 0.66, 0.45)
    c.rectangle(x - 70, y - 60, 140, 60); c.fill(); c.rectangle(x - 90, y - 110, 50, 110); c.fill(); c.rectangle(x + 40, y - 110, 50, 110); c.fill()
    for xx in (x - 90, x + 40):
        for k in range(3): c.rectangle(xx + k * 18, y - 124, 12, 14); c.fill()
    c.set_source_rgb(0.80, 0.50, 0.34); rrect(c, x - 18, y - 40, 36, 40, 16); c.fill()
    c.set_source_rgb(1, 0.3, 0.4); c.set_line_width(4); c.move_to(x + 65, y - 110); c.line_to(x + 65, y - 170); c.stroke()
    c.move_to(x + 65, y - 170); c.line_to(x + 100, y - 158); c.line_to(x + 65, y - 146); c.fill()


def shells(c, ox):
    for x, y, col in [(480, 1850, (1, 0.5, 0.4)), (640, 1760, (1, 0.85, 0.5)), (980, 1830, (0.95, 0.6, 0.8))]:
        c.save(); c.translate(ox + x, y); c.set_source_rgb(*col)
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            c.move_to(0, 0); c.line_to(math.cos(a - 0.3) * 12, math.sin(a - 0.3) * 12); c.line_to(math.cos(a) * 34, math.sin(a) * 34); c.line_to(math.cos(a + 0.3) * 12, math.sin(a + 0.3) * 12)
        c.close_path(); c.fill(); c.restore()


def hut_inside(c, t, glow_k=0.0, glow_col=CYAN):
    """Inside a colourful lifeguard hut at night: warm plank walls, window onto the twilight sea, lantern."""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.55, 0.30, 0.25); g.add_color_stop_rgb(1, 0.38, 0.18, 0.20)
    c.set_source(g); c.rectangle(-600, -600, W + 1200, H + 1200); c.fill()
    for i in range(-600, W + 600, 90):
        c.set_source_rgba(0.2, 0.05, 0.08, 0.35); c.set_line_width(5); c.move_to(i, -600); c.line_to(i, H + 600); c.stroke()
    wx, wy, ww, wh = 260, 330, 560, 420
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    c.translate(wx, wy); c.scale(ww / W, wh / 1300); c.translate(0, -100); beach(c, t, props=False); c.restore()
    c.set_source_rgb(0.95, 0.80, 0.45); c.set_line_width(26); c.rectangle(wx, wy, ww, wh); c.stroke()
    c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke()
    # floor
    g = cairo.LinearGradient(0, 1300, 0, H); g.add_color_stop_rgb(0, 0.62, 0.38, 0.26); g.add_color_stop_rgb(1, 0.45, 0.25, 0.20)
    c.set_source(g); c.rectangle(-600, 1300, W + 1200, H + 600); c.fill()
    for k in range(6): c.set_source_rgba(0.25, 0.1, 0.05, 0.3); c.set_line_width(4); c.move_to(-600, 1340 + k * 110); c.line_to(W + 600, 1340 + k * 110); c.stroke()
    # lifebuoy
    c.set_source_rgb(1.0, 0.30, 0.38); c.set_line_width(34); c.arc(920, 900, 70, 0, 7); c.stroke()
    c.set_source_rgb(1, 1, 1)
    for k in range(4): c.set_line_width(36); c.arc(920, 900, 70, k * math.pi / 2, k * math.pi / 2 + 0.4); c.stroke()
    # lantern
    lx, ly = 140, 950; glow(c, lx, ly, 320, (1, 0.75, 0.35), 0.45 + 0.05 * math.sin(t * 7))
    c.set_source_rgb(0.25, 0.2, 0.2); rrect(c, lx - 35, ly - 60, 70, 110, 14); c.fill()
    c.set_source_rgb(1, 0.85, 0.45); rrect(c, lx - 24, ly - 45, 48, 80, 10); c.fill()
    # a bench and a striped towel
    c.set_source_rgb(0.80, 0.55, 0.30); c.rectangle(620, 1380, 420, 40); c.fill(); c.rectangle(650, 1420, 30, 140); c.fill(); c.rectangle(980, 1420, 30, 140); c.fill()
    for k in range(5): c.set_source_rgb(*((0.2, 0.7, 0.9) if k % 2 else (1, 0.95, 0.85))); c.rectangle(700 + k * 50, 1340, 50, 40); c.fill()
    if glow_k > 0: tint(c, glow_col, 0.18 * glow_k)


def city_skyline(c, t, y0=1100, scroll=0.0):
    """Little seaside town behind the beach, windows lit."""
    rng = [(i * 137) % 97 for i in range(40)]
    for i in range(14):
        x = -200 + i * 100 - scroll * 0.2; h = 160 + rng[i] * 2.2; w = 90
        col = [(0.55, 0.30, 0.65), (0.40, 0.25, 0.60), (0.65, 0.35, 0.55)][i % 3]
        c.set_source_rgb(*col); c.rectangle(x, y0 - h, w, h); c.fill()
        for r in range(int(h // 45)):
            for k in range(2):
                on = (i * 7 + r * 3 + k) % 4 != 0
                c.set_source_rgba(1, 0.85, 0.45, 0.85 if on else 0.15); c.rectangle(x + 15 + k * 38, y0 - h + 18 + r * 45, 22, 24); c.fill()


# ---------------- props & characters
def phone(c, x, y, s, t, glow_k=1.0, alert=False, rot=0.0, buzz=0.0, col=None):
    col = col or (RED if alert else CYAN)
    x += buzz * 6 * math.sin(t * 70)
    glow(c, x, y, 200 * s, col, 0.55 * glow_k)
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


def beam_light(c, x, top, bot, w0, w1, k, t, col=CYAN):
    if k <= 0: return
    g = cairo.LinearGradient(0, top, 0, bot); g.add_color_stop_rgba(0, *col, 0.65 * k); g.add_color_stop_rgba(1, *col, 0.12 * k)
    c.set_source(g); c.move_to(x - w0, top); c.line_to(x + w0, top); c.line_to(x + w1, bot); c.line_to(x - w1, bot); c.close_path(); c.fill()
    for i in range(24):
        ph = (t * 0.5 + i / 24) % 1; yy = lerp(bot, top, ph); half = lerp(w1, w0, ph) * 0.85
        c.set_source_rgba(0.85, 1, 1, k * math.sin(ph * math.pi)); c.arc(x + half * math.sin(i * 2.3 + t), yy, 4 + i % 3, 0, 7); c.fill()


def sparkles(c, x, y, t, n=36, rad=300, col=(1, 0.92, 0.5), a=1.0, inward=False):
    for i in range(n):
        ph = (t * 0.45 + i / n) % 1; ang = i * 2.399 + t * 0.4
        rr_ = rad * (1 - ph) if inward else rad * ph
        px = x + math.cos(ang) * rr_; py = y + math.sin(ang) * rr_ - (0 if inward else 80 * ph)
        al = a * math.sin(ph * math.pi)
        glow(c, px, py, 14, col, al)
        if i % 5 == 0:
            c.set_source_rgba(1, 1, 1, al); c.set_line_width(2)
            c.move_to(px - 9, py); c.line_to(px + 9, py); c.move_to(px, py - 9); c.line_to(px, py + 9); c.stroke()


def ship(c, x, y, s, t): cartoon.T_ABS[0] = t; cartoon.ship(c, x, y, s, t, beam=0.0)


def red_ship(c, x, y, s, t, beam=0.0, eye=0.0):
    cartoon.T_ABS[0] = t
    if beam > 0: beam_light(c, x, y + 40 * s, y + 1300 * s, 50 * s, 300 * s, beam, t, col=RED)
    cartoon.red_ship(c, x, y, s, t)
    if eye > 0: glow(c, x, y - 60 * s, 160 * s, RED, 0.5 * eye)


def drone(c, x, y, s, t): cartoon.drone(c, x, y, s, t)
def portal(c, x, y, r, t, k=1.0): cartoon.portal(c, x, y, r, t, k)


def bolt(c, x, y, s, t, mood="happy", wave=0.0, tilt=0.0, who="bolt"):
    cartoon.T_ABS[0] = t; cartoon.bolt(c, x, y, s, t, talk=talk(who, t), mood=mood, wave=wave, tilt=tilt)


def char(c, x, y, s, t, kind="riya2090", who="riya", emotion="neutral", look=0.0, arm_out=0.0, arm_l=0.0, walk=0.0, sweat=0.0, light=1.0):
    c.save(); c.translate(x, y); c.rotate(0.012 * math.sin(t * 1.3 + hash(who) % 7)); c.translate(-x, -y)
    person(c, x, y, s=s, kind=kind, t=t, emotion=emotion, talk=talk(who, t), look=look, arm_out=arm_out, arm_l=arm_l, walk=walk, sweat=sweat, light=light)
    c.restore()


def riya(c, x, y, s, t, **kw): char(c, x, y, s, t, kind="riya2090", who="riya", **kw)


def light_figure(c, x, y, s, t, kind, who, k=1.0, col=(1, 0.80, 0.45), add=(0.30, 0.22, 0.08), **kw):
    """A character made of warm light (memories, a loved one's farewell)."""
    c.push_group(); char(c, x, y, s, t, kind=kind, who=who, **kw); pat = c.pop_group()
    glow(c, x, y - 450 * s, 520 * s, col, 0.35 * k)
    c.push_group(); c.set_source(pat); c.paint()
    c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(*col, 0.35); c.paint()
    c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(*add, 1.0); c.mask(pat); c.set_operator(cairo.OPERATOR_OVER)
    hp = c.pop_group(); c.set_source(hp); c.paint_with_alpha(k * (0.93 + 0.07 * math.sin(t * 5)))


def hologram(c, x, y, s, t, kind="riya2090", who="future", k=1.0, **kw):
    """A glowing cyan light-version of a character (e.g. Future Riya)."""
    c.push_group(); char(c, x, y, s, t, kind=kind, who=who, **kw); pat = c.pop_group()
    glow(c, x, y - 450 * s, 420 * s, CYAN, 0.30 * k)
    c.push_group()
    c.set_source(pat); c.paint()
    c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(0.10, 0.75, 1.0, 0.55); c.paint()
    c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(0.05, 0.25, 0.35, 1.0); c.mask(pat); c.set_operator(cairo.OPERATOR_ATOP)
    for yy in range(int(y - 950 * s), int(y), 9):  # scanlines
        c.set_source_rgba(1, 1, 1, 0.12 + 0.08 * math.sin(yy * 0.3 + t * 8)); c.rectangle(x - 400 * s, yy, 800 * s, 3); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    hp = c.pop_group(); c.set_source(hp); c.paint_with_alpha(0.9 * k * (0.92 + 0.08 * math.sin(t * 13)))
    c.save(); c.set_source_rgba(0.6, 1, 1, 0.9 * k); c.set_line_width(5); c.restore()


def hand_r(x, y, s, out=1.0): return (x + lerp(118, 172, out) * s, y + lerp(-357, -534, out) * s)
def hand_l(x, y, s, out=0.0): return (x + lerp(-120, -160, out) * s, y + lerp(-409, -534, out) * s)


def screen(c, t, header, lines, typed, alert=False, sender="FROM: RIYA", sent="SENT: 2090"):
    cartoon.T_ABS[0] = t; cartoon.phone_screen(c, t, header, lines, typed, alert=alert, sender=sender, sent=sent)


def countdown(c, t, secs, label="UNTIL MIDNIGHT"): cartoon.T_ABS[0] = t; cartoon.countdown(c, t, secs, label)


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


def title(c, t, line1, line2, t0, t1, y=300, col2=CYAN, stroke=(0.10, 0.20, 0.50), size=(92, 110)):
    if t0 < t < t1:
        k = sm((t - t0) / 0.25) * (1 - sm((t - t1 + 0.25) / 0.25))
        c.save(); c.translate(W / 2, y); sc = 0.8 + 0.2 * sm((t - t0) / 0.25); c.scale(sc, sc)
        ftext(c, line1, 0, -62, size[0], font="Luckiest Guy", fill=(1, 1, 1), stroke=stroke, sw=16, a=k)
        ftext(c, line2, 0, 58, size[1], font="Luckiest Guy", fill=col2, stroke=stroke, sw=16, a=k); c.restore()


def end_card(c, t, p, big="EPISODE 3", small="TOMORROW!", follow="Follow so you don't miss it", art=None):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.10, 0.06, 0.32); g.add_color_stop_rgb(0.6, 0.45, 0.15, 0.55); g.add_color_stop_rgb(1, 1.0, 0.50, 0.45)
    c.set_source(g); c.paint()
    for i, (x, y, r) in enumerate(STARS): c.set_source_rgba(1, 1, 0.9, 0.4 + 0.4 * math.sin(t * 3 + i)); c.arc(x, y + 300, r, 0, 7); c.fill()
    if art:
        c.save(); c.translate(W / 2, 720); z = 0.6 + 0.4 * sm(p * 4); c.scale(z, z); art(c, t); c.restore()
    k = sm((p - 0.1) * 5)
    c.save(); c.translate(W / 2, 1300); sc = 0.6 + 0.4 * k + 0.03 * math.sin(t * 5); c.scale(sc, sc); c.rotate(-0.04)
    ftext(c, big, 0, -70, 140 if len(big) < 11 else 112, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.80, 0.08, 0.35), sw=20, a=k)
    ftext(c, small, 0, 80, 120 if len(small) < 11 else 92, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.80, 0.08, 0.35), sw=18, a=k); c.restore()
    if follow: ftext(c, follow, W / 2, 1560, 56, a=sm((p - 0.4) * 5))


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
        if l["scene"] in NO_SUBS or t > SUBS_UNTIL.get(l["scene"], 1e9): continue
        ph = phrases(l)
        for j, (g, a, b) in enumerate(ph):
            nxt = ph[j + 1][1] if j + 1 < len(ph) else b + 0.12
            if a <= t < nxt:
                size = 84; c.select_font_face("Lilita One", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
                sp = c.text_extents(" ")[4] + 6
                widths = [c.text_extents(w)[4] for w in g]; tw = sum(widths) + sp * (len(g) - 1)
                sc = min(1.0, 980 / tw) if tw > 0 else 1
                pop = (1 + 0.10 * (1 - sm((t - a) / 0.12))) * sc
                c.save(); c.translate(W / 2, SUB_Y); c.scale(pop, pop); x = -tw / 2
                for w, ww in zip(g, widths):
                    lw = w.lower().strip(",?.!…")
                    col = CUT_WORDS.get(lw, GOLD if lw in KEY else (1, 1, 1))
                    ftext(c, w, x + ww / 2, 0, size, fill=col, sw=14); x += ww + sp
                c.restore()


# ---------------- frames
BOUNDS = []
SURF_B = None


def bounds(overrides=None):
    """Each shot starts 0.3 s before its line; overrides {scene: start_time}."""
    BOUNDS.clear()
    for i, l in enumerate(L): BOUNDS.append([l["scene"], 0.0 if i == 0 else (overrides or {}).get(l["scene"], l["start"] - 0.3), None])
    for i in range(len(BOUNDS)): BOUNDS[i][2] = BOUNDS[i + 1][1] if i + 1 < len(BOUNDS) else TOTAL


def draw_shot(surf, idx, t):
    name, st, en = BOUNDS[idx]
    c = cairo.Context(surf); c.set_source_rgb(0, 0, 0); c.paint()
    hd2d.T_ABS[0] = t
    SHOTS[name](c, t, (t - st) / max(0.1, en - st))


def frame(t, out):
    global SURF_B
    if SURF_B is None: SURF_B = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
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
    subtitles(c, t)
    if HOOK: title(c, t, *HOOK)
    f = min(1.0, (TOTAL - t) / 0.6)  # no fade-in: frame 1 must hit instantly (swipe-away fix, 18 Dec)
    if f < 1: c.set_source_rgba(0, 0, 0, 1 - max(0, f)); c.paint()


def main(argv=None):
    import cv2
    argv = sys.argv if argv is None else argv
    if not BOUNDS: bounds()
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if len(argv) > 1 and argv[1] == "stills":
        times = [float(x) for x in argv[2:]] or [b[1] + (b[2] - b[1]) * k for b in BOUNDS for k in (0.3, 0.75)]
        tiles = []
        for t in times:
            frame(t, out); out.flush()
            img = np.ndarray((H, W, 4), np.uint8, buffer=out.get_data())[..., :3]
            tiles.append(cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA))
        while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]
        cv2.imwrite(f"{D}/stills.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", f"{D}/_tmp_video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        frame(i / FPS, out); out.flush(); ff.stdin.write(bytes(out.get_data()))
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(f"{D}/_tmp_video.mp4", f"{D}/_video.mp4")
    print("video done", TOTAL)


# ---------------- audio
SR = 48000


def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo * 0.7) / (lo * 0.3 + 1e-9), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(X * m, len(x))


def tone(f, d, a=1.0, sweep=0.0):
    tt = np.arange(int(d * SR)) / SR; e = np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f + sweep * tt / d) / SR) * e * a


def noise(d, lo, hi, seed=1):
    n = int(d * SR); return band(np.random.default_rng(seed).normal(0, 1, n), lo, hi) * np.hanning(n)


def buzz(reps=3):
    bz = np.sign(np.sin(2 * np.pi * 150 * np.arange(int(0.35 * SR)) / SR)) * 0.5
    return band(np.concatenate([bz, np.zeros(int(0.15 * SR))] * reps), 80, 900)


def mix(music, cues, amb="beach", amb_quiet=(), out_name="final.mp4"):
    """music: [(mood, seed, t0, t1, gain)], moods magic/bouncy/sad/suspense.
    cues: [(t, clip_array, gain)] with clips from bluedoor fx_* or tone/noise/buzz above.
    amb: 'beach' (waves + crickets), 'room' (quiet hum), 'town' (murmur + birds) or None. amb_quiet: scenes with ambience lowered."""
    from shortkit import make_music
    n = int(TOTAL * SR); t = np.arange(n) / SR; rng = np.random.default_rng(5)
    if amb == "beach":
        a = band(rng.normal(0, 1, n), 200, 2500) * (0.55 + 0.45 * np.sin(2 * np.pi * t / 5.5) ** 2) * 0.012
        a += np.sin(2 * np.pi * 4400 * t) * (np.sin(2 * np.pi * 28 * t) > 0.6) * (np.sin(2 * np.pi * 0.9 * t) > 0) * 0.004
    elif amb == "room":
        a = band(rng.normal(0, 1, n), 60, 400) * 0.006
    elif amb == "town":
        a = band(rng.normal(0, 1, n), 150, 900) * 0.010
    else:
        a = np.zeros(n)
    lvl = np.ones(n)
    for sc in amb_quiet:
        l = T(sc); i0 = int(max(0, l["start"] - 0.3) * SR); i1 = int(min(TOTAL, l["end"] + 0.3) * SR); lvl[i0:i1] = 0.25
    a *= np.convolve(lvl, np.ones(4800) / 4800, mode="same")
    mus = np.zeros(n)
    for mood, seed, t0, t1, g in music:
        m = make_music(t1 - t0 + 0.5, SR, seed=seed, mood=mood)[: int((t1 - t0) * SR)]
        f = int(0.4 * SR); m[:f] *= np.linspace(0, 1, f); m[-f:] *= np.linspace(1, 0, f)
        i = int(t0 * SR); mus[i:i + len(m)] += m[: n - i] * g
    sfx = np.zeros(n)
    for t0, clip, g in cues:
        i = int(t0 * SR); j = min(n, i + len(clip))
        if 0 <= i < n: sfx[i:j] += g * clip[: j - i]
    for name, arr in (("_amb", a), ("_music", mus), ("_sfx", sfx)): sf.write(f"{D}/{name}.wav", arr.astype(np.float32), SR)
    fc = ("[1:a]aresample=48000,apad[v];[2:a]volume=0.24[m];[3:a]volume=0.8[s];[4:a]volume=1.0[am];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=350[md];"
          "[v1][md][s][am]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/_video.mp4", "-i", f"{D}/voice.wav", "-i", f"{D}/_music.wav", "-i", f"{D}/_sfx.wav", "-i", f"{D}/_amb.wav",
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{TOTAL:.2f}",
                    "-movflags", "+faststart", f"{D}/{out_name}"], check=True)
    print("mixed", out_name)
