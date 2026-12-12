"""The Phone from 2090 - Ep 1. 2D cartoon: Riya, the phone, the beach, the ship."""
import math, sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/tools")
from shortkit import *

FOLDER = sys.argv[1]
TM = json.load(open(f"{FOLDER}/timing.json"))
_v, _sr = sf.read(f"{FOLDER}/voice.wav", dtype="float32")
_hop = _sr // FPS
ENV = np.array([np.sqrt(np.mean(_v[i:i + _hop] ** 2)) for i in range(0, len(_v), _hop)])
ENV = np.clip(ENV / (np.percentile(ENV, 97) + 1e-6), 0, 1)


def mouth(t, who="riya"):
    for ln in TM["lines"]:
        if ln["speaker"] == who and ln["start"] <= t < ln["end"]:
            i = int(t * FPS)
            return float(ENV[i]) if i < len(ENV) else 0
    return 0.0


T_ABS = [0.0]  # absolute time, set by wrapper

SKIN, HAIR, HOODIE, PANTS = (0.87, 0.64, 0.48), (0.10, 0.08, 0.12), (1.0, 0.55, 0.20), (0.20, 0.28, 0.45)


def sky(c, top, bot):
    g = cairo.LinearGradient(0, 0, 0, 1150)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.rectangle(0, 0, W, 1150); c.fill()


def sea_and_sand(c, t, night=False):
    sea = (0.10, 0.20, 0.42) if night else (0.16, 0.38, 0.62)
    c.set_source_rgb(*sea); c.rectangle(0, 880, W, 300); c.fill()
    for k in range(5):  # wave lines
        y = 910 + k * 45
        c.set_source_rgba(1, 1, 1, 0.25 - k * 0.03); c.set_line_width(5)
        c.move_to(0, y)
        for x in range(0, W + 40, 40):
            c.line_to(x, y + 8 * math.sin(x / 60 + t * 2 + k))
        c.stroke()
    sand = (0.55, 0.47, 0.36) if night else (0.96, 0.82, 0.58)
    c.set_source_rgb(*sand)
    c.move_to(0, 1150); c.curve_to(300, 1100 + 10 * math.sin(t), 700, 1120, W, 1095); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    # foam edge
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(10)
    c.move_to(0, 1150); c.curve_to(300, 1100 + 10 * math.sin(t), 700, 1120, W, 1095); c.stroke()


def sun(c, x, y, r):
    for k in range(4, 0, -1):
        c.set_source_rgba(1, 0.75, 0.4, 0.08 * k); c.arc(x, y, r + 40 * k, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 0.82, 0.45); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def stars(c, t, n=70, move=0.0):
    for i in range(n):
        x0, y0 = (i * 263.7) % W, (i * 151.3) % 820
        # when move>0, stars slide toward a ring formation
        ang = i / n * 2 * math.pi + t * 0.4
        tx, ty = W / 2 + 260 * math.cos(ang), 420 + 120 * math.sin(ang)
        x, y = x0 + (tx - x0) * move, y0 + (ty - y0) * move
        a = 0.5 + 0.5 * math.sin(t * 3 + i)
        c.set_source_rgba(1, 1, 0.9 if move < 0.5 else 1, a); c.arc(x, y, 2.5 + (i % 3), 0, 2 * math.pi); c.fill()


def riya(c, x, y, s=1.0, t=0.0, walk=0.0, talk=0.0, shock=0.0, look_up=0.0, holding=False, blink_seed=0):
    """Riya standing at feet position (x,y). s=scale."""
    c.save(); c.translate(x, y); c.scale(s, s)
    sw = math.sin(t * 7) * walk
    # legs
    c.set_source_rgb(*PANTS); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-25, -250); c.line_to(-25 + 40 * sw, -20); c.stroke()
    c.move_to(25, -250); c.line_to(25 - 40 * sw, -20); c.stroke()
    c.set_source_rgb(0.95, 0.95, 0.95)
    for fx in (-25 + 40 * sw, 25 - 40 * sw):
        rrect(c, fx - 30, -30, 64, 32, 14); c.fill()
    # body (hoodie)
    c.set_source_rgb(*HOODIE); rrect(c, -85, -470, 170, 240, 60); c.fill()
    c.set_source_rgba(0, 0, 0, 0.12); rrect(c, -50, -330, 100, 50, 20); c.fill()  # pocket
    # arms
    c.set_source_rgb(*HOODIE); c.set_line_width(36)
    if holding:
        c.move_to(-70, -430); c.curve_to(-110, -350, -60, -300, -10, -330); c.stroke()
        c.move_to(70, -430); c.curve_to(110, -350, 60, -300, 10, -330); c.stroke()
        c.set_source_rgb(*SKIN); c.arc(-10, -330, 20, 0, 2 * math.pi); c.fill(); c.arc(10, -330, 20, 0, 2 * math.pi); c.fill()
        # phone in hands
        c.set_source_rgb(0.12, 0.12, 0.16); rrect(c, -30, -400, 60, 100, 12); c.fill()
        c.set_source_rgba(0.4, 0.9, 1, 0.9 + 0.1 * math.sin(t * 6)); rrect(c, -24, -393, 48, 86, 8); c.fill()
    else:
        c.move_to(-75, -430); c.line_to(-110 - 30 * sw, -280); c.stroke()
        c.move_to(75, -430); c.line_to(110 + 30 * sw, -280); c.stroke()
        c.set_source_rgb(*SKIN); c.arc(-110 - 30 * sw, -275, 20, 0, 2 * math.pi); c.fill(); c.arc(110 + 30 * sw, -275, 20, 0, 2 * math.pi); c.fill()
    # head
    hy = -580 - 25 * look_up + 6 * math.sin(t * 2)
    c.save(); c.translate(0, hy); c.rotate(-0.12 * look_up)
    if shock > 0: c.translate(4 * math.sin(t * 60) * shock, 0)
    c.set_source_rgb(*HAIR); c.arc(0, -10, 118, math.pi, 2 * math.pi); c.fill()  # hair back
    rrect(c, -118, -10, 236, 120, 40); c.fill()
    c.set_source_rgb(*SKIN); c.arc(0, 10, 100, 0, 2 * math.pi); c.fill()  # face
    c.set_source_rgb(*HAIR)  # bangs
    c.move_to(-105, -10); c.curve_to(-80, -110, 80, -120, 105, -10); c.curve_to(60, -50, 0, -40, -105, -10); c.fill()
    # eyes
    blink = 1.0 if (t + blink_seed) % 3.1 > 0.12 else 0.1
    ey = 15 - 12 * look_up
    er = 26 + 10 * shock
    for ex in (-38, 38):
        c.save(); c.translate(ex, ey); c.scale(1, blink)
        c.set_source_rgb(1, 1, 1); c.arc(0, 0, er, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.15, 0.1, 0.1); c.arc(0, -10 * look_up, er * (0.5 - 0.15 * shock), 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(6, -8 - 10 * look_up, 5, 0, 2 * math.pi); c.fill()
        c.restore()
        # brows
        c.set_source_rgb(*HAIR); c.set_line_width(7)
        by = ey - er - 14 - 14 * shock
        c.move_to(ex - 22, by + (4 if ex < 0 else -4) * (1 - shock)); c.line_to(ex + 22, by + (-4 if ex < 0 else 4) * (1 - shock)); c.stroke()
    # cheeks
    c.set_source_rgba(1, 0.45, 0.45, 0.35); c.arc(-62, 50, 16, 0, 2 * math.pi); c.fill(); c.arc(62, 50, 16, 0, 2 * math.pi); c.fill()
    # mouth
    mo = max(talk, 0.6 * shock)
    c.set_source_rgb(0.45, 0.12, 0.15)
    c.save(); c.translate(0, 62); c.scale(1, 0.15 + mo); c.arc(0, 0, 18 + 6 * mo, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    c.restore()


def phone_screen(c, t, lines, typed, alert=False):
    """Big phone filling the frame with a chat bubble that types in."""
    cx, cy = W / 2, 760
    glow = RED if alert else (0.4, 0.9, 1.0)
    for k in range(5, 0, -1):
        c.set_source_rgba(*glow, 0.05 * k * (0.8 + 0.2 * math.sin(t * 5))); rrect(c, cx - 300 - 18 * k, cy - 520 - 18 * k, 600 + 36 * k, 1040 + 36 * k, 80 + 18 * k); c.fill()
    c.set_source_rgb(0.08, 0.08, 0.11); rrect(c, cx - 300, cy - 520, 600, 1040, 80); c.fill()
    g = cairo.LinearGradient(0, cy - 490, 0, cy + 490)
    g.add_color_stop_rgb(0, 0.05, 0.10, 0.22); g.add_color_stop_rgb(1, 0.02, 0.04, 0.10)
    c.set_source(g); rrect(c, cx - 275, cy - 495, 550, 990, 60); c.fill()
    text(c, "12:00", cx, cy - 430, 40, (0.8, 0.9, 1), 0.9)
    text(c, "FROM: RIYA", cx, cy - 330, 44, ACCENT, 1)
    text(c, "SENT: 2090", cx, cy - 270, 44, RED if alert else SKY, 1)
    # bubble
    y = cy - 170
    n = int(typed)
    for i, ln in enumerate(lines):
        if i > n: break
        seg_txt = ln if i < n else ln[:int(len(ln) * (typed - n))]
        c.set_source_rgba(0.2, 0.55, 1.0, 0.95); rrect(c, cx - 240, y - 45, 480, 90, 30); c.fill()
        text(c, seg_txt, cx - 215, y, 38, WHITE, 1, anchor="l")
        y += 110


def ship(c, x, y, s, t, beam=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    if beam > 0:
        g = cairo.LinearGradient(0, 0, 0, 900)
        g.add_color_stop_rgba(0, 0.6, 1, 0.9, 0.55 * beam); g.add_color_stop_rgba(1, 0.6, 1, 0.9, 0)
        c.set_source(g); c.move_to(-60, 20); c.line_to(60, 20); c.line_to(260, 900); c.line_to(-260, 900); c.close_path(); c.fill()
    c.set_source_rgb(0.55, 0.6, 0.72); c.save(); c.scale(1, 0.32); c.arc(0, 0, 230, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(0.6, 1, 0.95, 0.85); c.save(); c.translate(0, -40); c.scale(1, 0.7); c.arc(0, 0, 95, math.pi, 2 * math.pi); c.restore(); c.fill()
    for i in range(8):
        a = i / 8 * 2 * math.pi + t * 3
        on = 0.5 + 0.5 * math.sin(t * 8 + i)
        c.set_source_rgba(1, 0.9, 0.3, on); c.arc(200 * math.cos(a), 50 * math.sin(a), 12, 0, 2 * math.pi); c.fill()
    c.restore()


def ep_label(c, a=1):
    c.set_source_rgba(0, 0, 0, 0.45 * a); rrect(c, 60, 180, 470, 70, 35); c.fill()
    text(c, "THE PHONE FROM 2090 · EP 1", 295, 215, 30, ACCENT, a)


# ---------- scenes ----------
def beach(c, p, t, d):
    sky(c, (0.42, 0.30, 0.62), (1.0, 0.62, 0.42)); sun(c, 760, 760, 90); sea_and_sand(c, t)
    x = 120 + 520 * seg(p, 0, 0.9)
    riya(c, x, 1330, 0.75, t, walk=1.0 - seg(p, 0.85, 1), blink_seed=0.4)
    ep_label(c, seg(p, 0, 0.1))


def glow(c, p, t, d):
    sky(c, (0.30, 0.22, 0.50), (0.95, 0.52, 0.40)); sun(c, 760, 800, 80); sea_and_sand(c, t)
    px, py = W / 2 + 120, 1230
    pulse = 0.6 + 0.4 * math.sin(t * 5)
    for k in range(6, 0, -1):
        c.set_source_rgba(0.4, 0.9, 1, 0.06 * k * pulse); c.arc(px, py, 40 + 30 * k, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(px, py); c.rotate(-0.4)
    c.set_source_rgb(0.1, 0.1, 0.14); rrect(c, -45, -80, 90, 160, 16); c.fill()
    c.set_source_rgba(0.4, 0.9, 1, 0.95); rrect(c, -36, -70, 72, 140, 10); c.fill(); c.restore()
    riya(c, 250, 1330, 0.75, t, walk=0, look_up=-0.0, blink_seed=1.1)
    ep_label(c)


def pickup(c, p, t, d):
    sky(c, (0.26, 0.20, 0.46), (0.85, 0.45, 0.42)); sea_and_sand(c, t)
    riya(c, W / 2, 1500, 1.25, T_ABS[0], holding=True, talk=mouth(T_ABS[0]), blink_seed=0.7)


def msg1(c, p, t, d):
    phone_screen(c, t, ["New message!", "It's me. You.", "From the future."], 0.3 + 3.2 * seg(p, 0.05, 0.85))


def shock(c, p, t, d):
    sky(c, (0.20, 0.16, 0.38), (0.70, 0.38, 0.45)); sea_and_sand(c, t)
    riya(c, W / 2, 1650, 1.55, T_ABS[0], holding=True, talk=mouth(T_ABS[0]), shock=seg(p, 0, 0.15), blink_seed=0.2)
    for i in range(10):  # shock lines
        a = i / 10 * 2 * math.pi
        c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(6)
        c.move_to(W / 2 + 330 * math.cos(a), 640 + 330 * math.sin(a)); c.line_to(W / 2 + 400 * math.cos(a), 640 + 400 * math.sin(a)); c.stroke()


def msg2(c, p, t, d):
    phone_screen(c, t, ["Don't go home", "tonight.", "THEY are coming."], 0.3 + 3.2 * seg(p, 0.05, 0.8), alert=True)


def stars_scene(c, p, t, d):
    sky(c, (0.03, 0.03, 0.10), (0.10, 0.10, 0.28)); stars(c, t, move=seg(p, 0.25, 1.0)); sea_and_sand(c, t, night=True)
    # Riya silhouette from behind, small
    riya(c, W / 2, 1330, 0.6, t, look_up=1.0, blink_seed=2)


def ship_scene(c, p, t, d):
    sky(c, (0.03, 0.03, 0.10), (0.10, 0.10, 0.28)); stars(c, t, move=1.0)
    sy = 120 + 260 * seg(p, 0, 0.6)
    ship(c, W / 2, sy, 0.9 + 0.3 * seg(p, 0, 0.6), t, beam=seg(p, 0.45, 0.8))
    sea_and_sand(c, t, night=True)
    riya(c, W / 2, 1500, 1.05, T_ABS[0], look_up=1.0, holding=True, talk=mouth(T_ABS[0]), shock=0.4, blink_seed=0.9)


def end(c, p, t, d):
    sky(c, (0.03, 0.03, 0.10), (0.10, 0.10, 0.28)); stars(c, t, move=1.0); ship(c, W / 2, 380, 1.2, t, beam=1.0)
    k = seg(p, 0.05, 0.25)
    c.set_source_rgba(0, 0, 0, 0.55 * k); c.rectangle(0, 0, W, H); c.fill()
    text(c, "TO BE CONTINUED...", W / 2, 700, 86, ACCENT, k, stroke=12)
    text(c, "EPISODE 2 TOMORROW", W / 2, 820, 50, WHITE, k)
    k2 = seg(p, 0.35, 0.5)
    rrect(c, W / 2 - 230, 1000, 460, 100, 50); c.set_source_rgba(*RED, k2); c.fill()
    text(c, "FOLLOW  +", W / 2, 1050, 50, WHITE, k2)


RAW = dict(beach=beach, glow=glow, pickup=pickup, msg1=msg1, shock=shock, msg2=msg2, stars=stars_scene, ship=ship_scene, end=end)


def wrap(fn, idx):
    starts = [ln["start"] for ln in TM["lines"]]
    def f(c, p, t, d):
        a = 0 if idx == 0 else starts[idx] - 0.15
        T_ABS[0] = a + t
        fn(c, p, t, d)
    return f


SCENES = {ln["scene"]: wrap(RAW[ln["scene"]], i) for i, ln in enumerate(TM["lines"])}

if __name__ == "__main__":
    if sys.argv[2] == "snap":
        snapshot(FOLDER, SCENES, [float(x) for x in sys.argv[3:]], f"{FOLDER}/snap")
    else:
        tmp, total = render(FOLDER, SCENES)
        print(finish(FOLDER, tmp, total))
