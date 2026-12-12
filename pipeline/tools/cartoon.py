"""Shared 2D cartoon kit for 'The Phone from 2090' (and future cartoon series).
Characters: riya(), bolt(), holo (riya with hologram=True). Sets: sky, sea_and_sand, stars, hut, phone_screen,
ship, red_ship, portal, drones. Episode files import this, define scene functions and call run()."""
import math, sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/tools")
from shortkit import *

SKIN, HAIR, HOODIE, PANTS = (0.87, 0.64, 0.48), (0.10, 0.08, 0.12), (1.0, 0.55, 0.20), (0.20, 0.28, 0.45)
CYAN = (0.4, 0.9, 1.0)
T_ABS = [0.0]
_ENV = {"env": None, "tm": None}


def load_audio(folder):
    tm = json.load(open(f"{folder}/timing.json"))
    v, sr = sf.read(f"{folder}/voice.wav", dtype="float32")
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    _ENV["env"] = np.clip(env / (np.percentile(env, 97) + 1e-6), 0, 1)
    _ENV["tm"] = tm
    return tm


def mouth(who):
    t = T_ABS[0]
    for ln in _ENV["tm"]["lines"]:
        if ln["speaker"] == who and ln["start"] <= t < ln["end"]:
            i = int(t * FPS)
            return float(_ENV["env"][i]) if i < len(_ENV["env"]) else 0
    return 0.0


# ---------------- sets ----------------
def sky(c, top, bot, h=1150):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.rectangle(0, 0, W, h); c.fill()


NIGHT = ((0.03, 0.03, 0.10), (0.10, 0.10, 0.28))


def sea_and_sand(c, t, night=False):
    sea = (0.10, 0.20, 0.42) if night else (0.16, 0.38, 0.62)
    c.set_source_rgb(*sea); c.rectangle(0, 880, W, 300); c.fill()
    for k in range(5):
        y = 910 + k * 45
        c.set_source_rgba(1, 1, 1, 0.25 - k * 0.03); c.set_line_width(5)
        c.move_to(0, y)
        for x in range(0, W + 40, 40):
            c.line_to(x, y + 8 * math.sin(x / 60 + t * 2 + k))
        c.stroke()
    sand = (0.55, 0.47, 0.36) if night else (0.96, 0.82, 0.58)
    c.set_source_rgb(*sand)
    c.move_to(0, 1150); c.curve_to(300, 1100 + 10 * math.sin(t), 700, 1120, W, 1095); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(10)
    c.move_to(0, 1150); c.curve_to(300, 1100 + 10 * math.sin(t), 700, 1120, W, 1095); c.stroke()


def sun(c, x, y, r):
    for k in range(4, 0, -1):
        c.set_source_rgba(1, 0.75, 0.4, 0.08 * k); c.arc(x, y, r + 40 * k, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 0.82, 0.45); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def stars(c, t, n=70, move=0.0):
    for i in range(n):
        x0, y0 = (i * 263.7) % W, (i * 151.3) % 820
        ang = i / n * 2 * math.pi + t * 0.4
        tx, ty = W / 2 + 260 * math.cos(ang), 420 + 120 * math.sin(ang)
        x, y = x0 + (tx - x0) * move, y0 + (ty - y0) * move
        a = 0.5 + 0.5 * math.sin(t * 3 + i)
        c.set_source_rgba(1, 1, 0.9, a); c.arc(x, y, 2.5 + (i % 3), 0, 2 * math.pi); c.fill()


def night_beach(c, t, star_ring=1.0):
    sky(c, *NIGHT); stars(c, t, move=star_ring); sea_and_sand(c, t, night=True)


def hut(c, t, window_glow=0.0):
    """Inside a wooden lifeguard hut at night: plank walls, a window showing the night sea."""
    c.set_source_rgb(0.36, 0.22, 0.14); c.paint()
    for i in range(0, W, 90):
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); c.move_to(i, 0); c.line_to(i, H); c.stroke()
    wx, wy, ww, wh = 300, 330, 480, 360
    c.set_source_rgb(0.05, 0.06, 0.16); c.rectangle(wx, wy, ww, wh); c.fill()
    for i in range(18):
        c.set_source_rgba(1, 1, 0.9, 0.5 + 0.5 * math.sin(t * 3 + i)); c.arc(wx + (i * 97) % ww, wy + (i * 53) % 200, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.10, 0.20, 0.42); c.rectangle(wx, wy + 230, ww, wh - 230); c.fill()
    if window_glow > 0:
        c.set_source_rgba(*CYAN, 0.35 * window_glow); c.rectangle(wx, wy, ww, wh); c.fill()
    c.set_source_rgb(0.55, 0.36, 0.22); c.set_line_width(26); c.rectangle(wx, wy, ww, wh); c.stroke()
    c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke()
    c.set_source_rgb(0.28, 0.17, 0.10); c.rectangle(0, 1250, W, H - 1250); c.fill()  # floor
    # a lifebuoy on the wall
    c.set_source_rgb(0.95, 0.3, 0.3); c.set_line_width(34); c.arc(900, 860, 70, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(1, 1, 1)
    for k in range(4):
        c.set_line_width(36); c.arc(900, 860, 70, k * math.pi / 2, k * math.pi / 2 + 0.4); c.stroke()


def phone_screen(c, t, header, lines, typed, alert=False, sender="FROM: RIYA", sent="SENT: 2090"):
    cx, cy = W / 2, 760
    glow = RED if alert else CYAN
    for k in range(5, 0, -1):
        c.set_source_rgba(*glow, 0.05 * k * (0.8 + 0.2 * math.sin(t * 5))); rrect(c, cx - 300 - 18 * k, cy - 520 - 18 * k, 600 + 36 * k, 1040 + 36 * k, 80 + 18 * k); c.fill()
    c.set_source_rgb(0.08, 0.08, 0.11); rrect(c, cx - 300, cy - 520, 600, 1040, 80); c.fill()
    g = cairo.LinearGradient(0, cy - 490, 0, cy + 490)
    g.add_color_stop_rgb(0, 0.05, 0.10, 0.22); g.add_color_stop_rgb(1, 0.02, 0.04, 0.10)
    c.set_source(g); rrect(c, cx - 275, cy - 495, 550, 990, 60); c.fill()
    text(c, header, cx, cy - 430, 40, (0.8, 0.9, 1), 0.9)
    text(c, sender, cx, cy - 330, 44, ACCENT, 1)
    text(c, sent, cx, cy - 270, 44, RED if alert else SKY, 1)
    y, n = cy - 170, int(typed)
    for i, ln in enumerate(lines):
        if i > n: break
        s = ln if i < n else ln[:int(len(ln) * (typed - n))]
        c.set_source_rgba(*(RED if alert and i == len(lines) - 1 else (0.2, 0.55, 1.0)), 0.95); rrect(c, cx - 240, y - 45, 480, 90, 30); c.fill()
        text(c, s, cx - 215, y, 38, WHITE, 1, anchor="l")
        y += 110


def countdown(c, t, secs_left, label="UNTIL MIDNIGHT"):
    cx, cy = W / 2, 760
    c.set_source_rgb(0.08, 0.08, 0.11); rrect(c, cx - 300, cy - 520, 600, 1040, 80); c.fill()
    c.set_source_rgb(0.12, 0.02, 0.04); rrect(c, cx - 275, cy - 495, 550, 990, 60); c.fill()
    pulse = 0.6 + 0.4 * math.sin(t * 8)
    for k in range(4, 0, -1):
        c.set_source_rgba(*RED, 0.06 * k * pulse); c.arc(cx, cy - 40, 170 + 25 * k, 0, 2 * math.pi); c.fill()
    m, s = divmod(max(0, int(secs_left)), 60)
    text(c, f"{m:02d}:{s:02d}", cx, cy - 40, 150, RED, 1)
    text(c, label, cx, cy + 120, 40, WHITE, 0.9)
    text(c, "TIME-KEY ACTIVE", cx, cy - 330, 44, ACCENT, 1)


def ship(c, x, y, s, t, beam=0.0, color=(0.55, 0.6, 0.72), dome=(0.6, 1, 0.95), lights=(1, 0.9, 0.3)):
    c.save(); c.translate(x, y); c.scale(s, s)
    if beam > 0:
        g = cairo.LinearGradient(0, 0, 0, 900)
        g.add_color_stop_rgba(0, *dome, 0.55 * beam); g.add_color_stop_rgba(1, *dome, 0)
        c.set_source(g); c.move_to(-60, 20); c.line_to(60, 20); c.line_to(260, 900); c.line_to(-260, 900); c.close_path(); c.fill()
    c.set_source_rgb(*color); c.save(); c.scale(1, 0.32); c.arc(0, 0, 230, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(*dome, 0.85); c.save(); c.translate(0, -40); c.scale(1, 0.7); c.arc(0, 0, 95, math.pi, 2 * math.pi); c.restore(); c.fill()
    for i in range(8):
        a = i / 8 * 2 * math.pi + t * 3
        c.set_source_rgba(*lights, 0.5 + 0.5 * math.sin(t * 8 + i)); c.arc(200 * math.cos(a), 50 * math.sin(a), 12, 0, 2 * math.pi); c.fill()
    c.restore()


def red_ship(c, x, y, s, t, beam=0.0):
    """The villains' ship: dark, spiky, red lights."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if beam > 0:
        g = cairo.LinearGradient(0, 0, 0, 900)
        g.add_color_stop_rgba(0, 1, 0.2, 0.2, 0.5 * beam); g.add_color_stop_rgba(1, 1, 0.2, 0.2, 0)
        c.set_source(g); c.move_to(-50, 30); c.line_to(50, 30); c.line_to(300, 900); c.line_to(-300, 900); c.close_path(); c.fill()
    c.set_source_rgb(0.18, 0.12, 0.16)
    c.move_to(-300, 0); c.line_to(-120, -70); c.line_to(0, -110); c.line_to(120, -70); c.line_to(300, 0); c.line_to(120, 60); c.line_to(-120, 60); c.close_path(); c.fill()
    for sx in (-1, 1):
        c.move_to(sx * 160, -40); c.line_to(sx * 260, -150); c.line_to(sx * 220, -30); c.close_path(); c.fill()
    for i in range(6):
        c.set_source_rgba(1, 0.2, 0.2, 0.5 + 0.5 * math.sin(t * 9 + i)); c.arc(-200 + i * 80, 20, 13, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 0.3, 0.3, 0.9); c.save(); c.scale(1, 0.5); c.arc(0, -120, 50, 0, 2 * math.pi); c.restore(); c.fill()  # red eye
    c.restore()


def portal(c, x, y, r, t, k=1.0):
    for i in range(10, 0, -1):
        c.set_source_rgba(0.5 + 0.05 * i, 0.4, 1.0, 0.09 * k); c.arc(x, y, r * (0.4 + 0.06 * i), 0, 2 * math.pi); c.fill()
    c.set_line_width(10)
    for i in range(6):
        a0 = t * 4 + i * math.pi / 3
        c.set_source_rgba(1, 1, 1, 0.7 * k); c.arc(x, y, r * (0.5 + 0.08 * i), a0, a0 + 1.2); c.stroke()
    c.set_source_rgba(0.05, 0, 0.15, k); c.arc(x, y, r * 0.35, 0, 2 * math.pi); c.fill()


def drone(c, x, y, s, t):
    c.save(); c.translate(x, y + 10 * math.sin(t * 4 + x)); c.scale(s, s)
    c.set_source_rgb(0.2, 0.15, 0.18); rrect(c, -60, -25, 120, 50, 20); c.fill()
    c.set_source_rgba(1, 0.2, 0.2, 0.9); c.arc(0, 0, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.7, 0.7, 0.75, 0.6); c.set_line_width(6)
    for sx in (-1, 1):
        c.move_to(sx * 60, -10); c.line_to(sx * 100, -35); c.stroke()
        c.save(); c.translate(sx * 100, -38); c.scale(1, 0.2); c.arc(0, 0, 45 + 8 * math.sin(t * 40), 0, 2 * math.pi); c.restore(); c.stroke()
    c.restore()


# ---------------- characters ----------------
def riya(c, x, y, s=1.0, t=None, walk=0.0, talk=0.0, shock=0.0, look_up=0.0, holding=False, hide_phone=False,
         arm_up=0.0, smile=0.0, blink_seed=0, hologram=False, streak=False, alpha=1.0):
    """Riya at feet position (x,y). hologram=True draws a glowing cyan version (Future Riya)."""
    if t is None: t = T_ABS[0]
    if hologram:
        c.push_group()
    c.save(); c.translate(x, y); c.scale(s, s)
    sw = math.sin(t * 7) * walk
    pants, hoodie, skin, hair = (PANTS, HOODIE, SKIN, HAIR) if not hologram else ((0.2, 0.6, 0.8), (0.3, 0.8, 0.95), (0.6, 0.95, 1.0), (0.1, 0.4, 0.6))
    c.set_source_rgb(*pants); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-25, -250); c.line_to(-25 + 40 * sw, -20); c.stroke()
    c.move_to(25, -250); c.line_to(25 - 40 * sw, -20); c.stroke()
    c.set_source_rgb(0.95, 0.95, 0.95) if not hologram else c.set_source_rgb(0.7, 1, 1)
    for fx in (-25 + 40 * sw, 25 - 40 * sw):
        rrect(c, fx - 30, -30, 64, 32, 14); c.fill()
    c.set_source_rgb(*hoodie); rrect(c, -85, -470, 170, 240, 60); c.fill()
    c.set_source_rgba(0, 0, 0, 0.12); rrect(c, -50, -330, 100, 50, 20); c.fill()
    c.set_source_rgb(*hoodie); c.set_line_width(36)
    if holding:
        c.move_to(-70, -430); c.curve_to(-110, -350, -60, -300, -10, -330); c.stroke()
        c.move_to(70, -430); c.curve_to(110, -350, 60, -300, 10, -330); c.stroke()
        c.set_source_rgb(*skin); c.arc(-10, -330, 20, 0, 2 * math.pi); c.fill(); c.arc(10, -330, 20, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.12, 0.12, 0.16); rrect(c, -30, -400, 60, 100, 12); c.fill()
        c.set_source_rgba(*CYAN, 0.9 + 0.1 * math.sin(t * 6)); rrect(c, -24, -393, 48, 86, 8); c.fill()
    elif hide_phone:
        c.move_to(-75, -430); c.line_to(-60, -300); c.stroke(); c.move_to(75, -430); c.line_to(60, -300); c.stroke()
    else:
        ax = 110 + 30 * sw
        c.move_to(-75, -430); c.line_to(-ax, -280); c.stroke()
        ex, ey = (ax + 40 * arm_up, -280 - 330 * arm_up)
        c.move_to(75, -430); c.line_to(ex, ey); c.stroke()
        c.set_source_rgb(*skin); c.arc(-ax, -275, 20, 0, 2 * math.pi); c.fill(); c.arc(ex, ey + 5, 20, 0, 2 * math.pi); c.fill()
    hy = -580 - 25 * look_up + 6 * math.sin(t * 2)
    c.save(); c.translate(0, hy); c.rotate(-0.12 * look_up)
    if shock > 0: c.translate(4 * math.sin(t * 60) * shock, 0)
    c.set_source_rgb(*hair); c.arc(0, -10, 118, math.pi, 2 * math.pi); c.fill()
    rrect(c, -118, -10, 236, 120, 40); c.fill()
    c.set_source_rgb(*skin); c.arc(0, 10, 100, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hair)
    c.move_to(-105, -10); c.curve_to(-80, -110, 80, -120, 105, -10); c.curve_to(60, -50, 0, -40, -105, -10); c.fill()
    if streak:  # grey streak: older Riya
        c.set_source_rgb(0.85, 0.95, 1.0); c.set_line_width(16); c.move_to(40, -95); c.curve_to(70, -70, 90, -40, 100, -5); c.stroke()
    blink = 1.0 if (t + blink_seed) % 3.1 > 0.12 else 0.1
    ey, er = 15 - 12 * look_up, 26 + 10 * shock
    for ex_ in (-38, 38):
        c.save(); c.translate(ex_, ey); c.scale(1, blink)
        c.set_source_rgb(1, 1, 1); c.arc(0, 0, er, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.15, 0.1, 0.1) if not hologram else c.set_source_rgb(0.05, 0.3, 0.45)
        c.arc(0, -10 * look_up, er * (0.5 - 0.15 * shock), 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(6, -8 - 10 * look_up, 5, 0, 2 * math.pi); c.fill()
        c.restore()
        c.set_source_rgb(*hair); c.set_line_width(7)
        by = ey - er - 14 - 14 * shock
        c.move_to(ex_ - 22, by + (4 if ex_ < 0 else -4) * (1 - shock)); c.line_to(ex_ + 22, by + (-4 if ex_ < 0 else 4) * (1 - shock)); c.stroke()
    c.set_source_rgba(1, 0.45, 0.45, 0.35); c.arc(-62, 50, 16, 0, 2 * math.pi); c.fill(); c.arc(62, 50, 16, 0, 2 * math.pi); c.fill()
    mo = max(talk, 0.6 * shock)
    c.set_source_rgb(0.45, 0.12, 0.15)
    if smile > 0 and mo < 0.2:
        c.set_line_width(7); c.arc(0, 50, 26, 0.2 * math.pi, 0.8 * math.pi); c.stroke()
    else:
        c.save(); c.translate(0, 62); c.scale(1, 0.15 + mo); c.arc(0, 0, 18 + 6 * mo, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    c.restore()
    if hologram:
        c.pop_group_to_source(); c.paint_with_alpha(0.75 * alpha * (0.85 + 0.15 * math.sin(t * 20)))
        c.set_source_rgba(*CYAN, 0.12 * alpha)  # scan lines
        for yy in range(int(y - 800 * s), int(y), 14):
            c.rectangle(x - 150 * s, yy, 300 * s, 4); c.fill()


def bolt(c, x, y, s=1.0, t=None, talk=0.0, mood="happy", wave=0.0, tilt=0.0):
    """Bolt the robot, floating, centre (x,y). mood: happy / worried / serious."""
    if t is None: t = T_ABS[0]
    c.save(); c.translate(x, y + 14 * math.sin(t * 3)); c.scale(s, s); c.rotate(tilt)
    # thruster glow
    for k in range(4, 0, -1):
        c.set_source_rgba(*CYAN, 0.08 * k * (0.7 + 0.3 * math.sin(t * 20))); c.arc(0, 190, 30 + 18 * k, 0, 2 * math.pi); c.fill()
    # body
    c.set_source_rgb(0.92, 0.94, 0.98); c.arc(0, 60, 130, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.75, 0.80, 0.88); c.arc(0, 60, 130, 0.15 * math.pi, 0.85 * math.pi); c.set_line_width(14); c.stroke()
    c.set_source_rgb(1.0, 0.55, 0.2); c.arc(0, 90, 26, 0, 2 * math.pi); c.fill()  # chest light
    # arms
    c.set_source_rgb(0.75, 0.80, 0.88); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-120, 60); c.line_to(-185, 140); c.stroke()
    wy = 140 - 260 * wave + 30 * wave * math.sin(t * 10)
    c.move_to(120, 60); c.line_to(185, wy); c.stroke()
    c.set_source_rgb(0.92, 0.94, 0.98); c.arc(-185, 140, 24, 0, 2 * math.pi); c.fill(); c.arc(185, wy, 24, 0, 2 * math.pi); c.fill()
    # head
    c.set_source_rgb(0.92, 0.94, 0.98); rrect(c, -150, -230, 300, 210, 80); c.fill()
    c.set_source_rgb(0.10, 0.14, 0.22); rrect(c, -120, -200, 240, 150, 60); c.fill()  # face screen
    # antenna
    c.set_source_rgb(0.75, 0.80, 0.88); c.set_line_width(10); c.move_to(0, -230); c.line_to(0, -300); c.stroke()
    c.set_source_rgba(1, 0.3, 0.3, 0.6 + 0.4 * math.sin(t * 6)); c.arc(0, -305, 18, 0, 2 * math.pi); c.fill()
    # eyes (screen)
    blink = 1.0 if (t * 1.3) % 2.7 > 0.12 else 0.15
    for ex in (-50, 50):
        c.save(); c.translate(ex, -135); c.scale(1, blink)
        c.set_source_rgb(*CYAN)
        if mood == "happy":
            c.set_line_width(12); c.arc(0, 10, 24, math.pi * 1.1, math.pi * 1.9); c.stroke()
        elif mood == "worried":
            c.arc(0, 0, 20, 0, 2 * math.pi); c.fill()
            c.set_line_width(8); c.move_to(-25, -38 + (8 if ex < 0 else -8)); c.line_to(25, -38 + (-8 if ex < 0 else 8)); c.stroke()
        else:
            rrect(c, -26, -10, 52, 20, 8); c.fill()
        c.restore()
    # mouth: equaliser bars
    for i in range(5):
        h = 6 + 34 * talk * (0.5 + 0.5 * math.sin(t * 30 + i * 1.7))
        c.set_source_rgb(*CYAN); rrect(c, -50 + i * 22, -85 - h / 2, 14, h, 6); c.fill()
    c.restore()


def ep_label(c, title, a=1):
    c.set_source_rgba(0, 0, 0, 0.45 * a); rrect(c, 60, 180, 560, 70, 35); c.fill()
    text(c, title, 340, 215, 30, ACCENT, a)


def end_card(c, p, t, big="TO BE CONTINUED...", small="EPISODE 2 TOMORROW", dim=True):
    k = seg(p, 0.05, 0.25)
    if dim:
        c.set_source_rgba(0, 0, 0, 0.55 * k); c.rectangle(0, 0, W, H); c.fill()
    text(c, big, W / 2, 700, 86, ACCENT, k, stroke=12)
    text(c, small, W / 2, 820, 50, WHITE, k)
    k2 = seg(p, 0.35, 0.5)
    rrect(c, W / 2 - 230, 1000, 460, 100, 50); c.set_source_rgba(*RED, k2); c.fill()
    text(c, "FOLLOW  +", W / 2, 1050, 50, WHITE, k2)


def run(folder, raw):
    tm = load_audio(folder)
    starts = [ln["start"] for ln in tm["lines"]]

    def wrap(fn, idx):
        def f(c, p, t, d):
            a = 0 if idx == 0 else starts[idx] - 0.15
            T_ABS[0] = a + t
            fn(c, p, t, d)
        return f
    scenes = {}
    for i, ln in enumerate(tm["lines"]):
        scenes.setdefault(ln["scene"], wrap(raw[ln["scene"]], i))
    # scenes used twice need per-index wrappers: render() looks up by name, so names must be unique per line
    if sys.argv[2] == "snap":
        snapshot(folder, scenes, [float(x) for x in sys.argv[3:]], f"{folder}/snap")
    else:
        tmp, total = render(folder, scenes)
        print(finish(folder, tmp, total))
