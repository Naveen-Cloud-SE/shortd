"""What if you lost friction for five seconds? (what-if, v3 style, 23 Dec 2026).
Neon night city, teen look. Cold open on the city already sliding apart, countdown timer, loop ending."""
import sys, math, os
sys.path.insert(0, "/home/claude/tools")
import numpy as np, cairocffi as cairo
import v3kit as K
from v3kit import W, H, CYAN, RED, GOLD, sm, lerp, cam, keys, shake, vignette, tint, glow, ftext
import hd2d
from shortkit import rrect

D = os.path.dirname(os.path.abspath(__file__))
K.init(D)
T = K.T
PINK = (1.0, 0.25, 0.70); NEON_C = (0.2, 0.95, 1.0); PURP = (0.55, 0.25, 1.0); ORANGE = (1.0, 0.55, 0.15); LIME = (0.55, 1.0, 0.35)
hd2d.PEOPLE["maya"] = dict(hd2d.PEOPLE["riya"], shirt=(0.10, 0.78, 0.82), pants=(0.16, 0.14, 0.32))
T0 = T("slip")["start"]; T1 = T("end")["start"]          # the five "real" seconds, shown in slow motion


# ------------------------------------------------------------------ sets
BLD = [(-300, 520, 230, (0.20, 0.10, 0.38), PINK, "HOTEL"), (-60, 760, 200, (0.13, 0.12, 0.34), NEON_C, None),
       (150, 600, 260, (0.26, 0.10, 0.40), ORANGE, "PIZZA"), (420, 820, 220, (0.12, 0.10, 0.30), None, None),
       (650, 560, 250, (0.22, 0.12, 0.42), NEON_C, "CAFE"), (910, 720, 230, (0.16, 0.09, 0.34), PINK, None),
       (1150, 610, 260, (0.24, 0.12, 0.40), LIME, "24/7")]
HZ = 1180   # kerb line


def sky(c, t):
    g = cairo.LinearGradient(0, -400, 0, HZ)
    g.add_color_stop_rgb(0, 0.04, 0.02, 0.14); g.add_color_stop_rgb(0.55, 0.20, 0.06, 0.38); g.add_color_stop_rgb(1, 0.85, 0.22, 0.45)
    c.set_source(g); c.rectangle(-900, -900, W + 1800, HZ + 900); c.fill()
    for i in range(70):
        x = (i * 263.7) % (W + 1200) - 600; y = (i * 151.3) % 620 - 200
        c.set_source_rgba(1, 1, 1, 0.35 + 0.4 * math.sin(t * 2 + i)); c.arc(x, y, 2 + i % 3, 0, 7); c.fill()


def buildings(c, t):
    for i, (x, h, w, col, neon, sign) in enumerate(BLD):
        c.set_source_rgb(*col); c.rectangle(x, HZ - h, w, h); c.fill()
        for r in range(int((h - 40) // 70)):
            for k in range(3):
                on = (i * 5 + r * 3 + k) % 5 != 0
                c.set_source_rgba(1, 0.82, 0.45, 0.85 if on else 0.12); c.rectangle(x + 22 + k * (w - 44) / 3, HZ - h + 30 + r * 70, (w - 44) / 3 - 18, 38); c.fill()
        if neon:
            fl = 0.75 + 0.25 * math.sin(t * 13 + i * 2) * (math.sin(t * 3.1 + i) > 0.6)
            glow(c, x + w / 2, HZ - h * 0.45, w * 0.9, neon, 0.30 * fl)
            if sign:
                c.save(); c.set_source_rgba(*neon, fl); c.set_line_width(7); rrect(c, x + 20, HZ - h * 0.45 - 45, w - 40, 90, 20); c.stroke(); c.restore()
                ftext(c, sign, x + w / 2, HZ - h * 0.45, 60, font="Luckiest Guy", fill=tuple(min(1, v + 0.4) for v in neon), stroke=neon, sw=4, shadow=False, a=fl)


def road(c, t):
    c.set_source_rgb(0.30, 0.22, 0.42); c.rectangle(-900, HZ, W + 1800, 60); c.fill()           # pavement
    c.set_source_rgb(0.85, 0.70, 0.95); c.rectangle(-900, HZ + 60, W + 1800, 10); c.fill()      # kerb
    g = cairo.LinearGradient(0, HZ + 70, 0, H + 600); g.add_color_stop_rgb(0, 0.10, 0.08, 0.22); g.add_color_stop_rgb(1, 0.05, 0.04, 0.12)
    c.set_source(g); c.rectangle(-900, HZ + 70, W + 1800, H + 600); c.fill()
    for (x, h, w, col, neon, sign) in BLD:                                                      # wet-road reflections
        if neon:
            g = cairo.LinearGradient(0, HZ + 70, 0, HZ + 600); g.add_color_stop_rgba(0, *neon, 0.35); g.add_color_stop_rgba(1, *neon, 0)
            c.set_source(g); c.rectangle(x + w * 0.3 + 8 * math.sin(t * 3 + x), HZ + 70, w * 0.4, 530); c.fill()
    for k in range(-6, 12):
        c.set_source_rgba(1, 0.92, 0.6, 0.85); c.rectangle(k * 220 + 20, HZ + 370, 120, 16); c.fill()
    for lx in (-200, 380, 960):
        c.set_source_rgb(0.15, 0.12, 0.22); c.rectangle(lx - 8, HZ - 430, 16, 440); c.fill()
        c.rectangle(lx - 8, HZ - 430, 70, 14); c.fill(); glow(c, lx + 55, HZ - 410, 200, (1, 0.85, 0.5), 0.45)


def street(c, t):
    sky(c, t); buildings(c, t); road(c, t)


def car(c, x, y, s, t, rot=0.0, col=(1.0, 0.25, 0.35), brake=0.0, spin_wheels=False):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.35); c.save(); c.scale(1, 0.18); c.arc(0, 40 / 0.18 * 0.18 + 200, 180, 0, 7); c.restore(); c.fill()
    c.set_source_rgb(*col); rrect(c, -170, -80, 340, 90, 30); c.fill()
    c.move_to(-110, -80); c.line_to(-70, -150); c.line_to(70, -150); c.line_to(120, -80); c.close_path(); c.fill()
    c.set_source_rgb(0.55, 0.90, 1.0); c.move_to(-90, -86); c.line_to(-60, -138); c.line_to(-5, -138); c.line_to(-5, -86); c.close_path(); c.fill()
    c.move_to(5, -86); c.line_to(5, -138); c.line_to(62, -138); c.line_to(100, -86); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.rectangle(-160, -60, 320, 8); c.fill()
    glow(c, 172, -45, 160, (1, 0.95, 0.6), 0.55); c.set_source_rgb(1, 0.97, 0.75); rrect(c, 150, -60, 22, 26, 6); c.fill()
    glow(c, -172, -45, 90 + 110 * brake, RED, 0.35 + 0.6 * brake); c.set_source_rgb(1, 0.15 + 0.2 * (1 - brake), 0.2); rrect(c, -174, -62, 20, 26, 6); c.fill()
    for wx in (-100, 105):
        c.set_source_rgb(0.06, 0.05, 0.08); c.arc(wx, 10, 40, 0, 7); c.fill()
        c.set_source_rgb(0.75, 0.75, 0.82); c.arc(wx, 10, 18, 0, 7); c.fill()
        a = t * 12 if spin_wheels else 0.3
        c.set_source_rgb(0.3, 0.3, 0.35); c.set_line_width(5); c.move_to(wx + 16 * math.cos(a), 10 + 16 * math.sin(a)); c.line_to(wx - 16 * math.cos(a), 10 - 16 * math.sin(a)); c.stroke()
    c.restore()


def speed_lines(c, x, y, t, n=7, length=260, col=(1, 1, 1), a=0.6, dirx=-1):
    for i in range(n):
        yy = y + (i - n / 2) * 26; ph = (t * 3 + i * 0.37) % 1
        c.set_source_rgba(*col, a * math.sin(ph * math.pi)); c.set_line_width(6)
        xx = x + dirx * (60 + ph * 120); c.move_to(xx, yy); c.line_to(xx + dirx * length * (0.5 + 0.5 * (i % 2)), yy); c.stroke()


def person_tilt(c, x, y, s, t, ang, **kw):
    c.save(); c.translate(x, y); c.rotate(ang); c.translate(-x, -y); K.char(c, x, y, s, t, **kw); c.restore()


def sneaker(c, x, y, s, t, lace=0.0, col=(1.0, 0.25, 0.45)):
    """Side view sneaker, toe to the right. lace 0 = tied bow, 1 = fully undone."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.97, 0.97, 1.0); rrect(c, -230, -40, 470, 60, 28); c.fill()
    c.set_source_rgb(0.75, 0.75, 0.85); c.rectangle(-220, 4, 450, 8); c.fill()
    c.set_source_rgb(*col)
    c.move_to(-220, -40); c.curve_to(-230, -150, -170, -230, -90, -235); c.line_to(20, -200); c.curve_to(120, -150, 220, -120, 238, -40); c.close_path(); c.fill()
    c.set_source_rgb(0.15, 0.10, 0.28); c.move_to(-200, -150); c.curve_to(-120, -200, -40, -210, 0, -205); c.line_to(-10, -175); c.curve_to(-60, -180, -130, -160, -190, -120); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(10)
    c.move_to(-160, -80); c.curve_to(-60, -120, 60, -110, 160, -70); c.stroke()
    # bow
    bx, by = -20, -205
    k = sm(lace)
    c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(1, 1, 1)
    for side in (-1, 1):
        r = 60 * (1 - k)
        if r > 4:
            c.save(); c.translate(bx + side * 45 * (1 - k), by - 30 * (1 - k)); c.scale(1.4, 0.8); c.arc(0, 0, r * 0.6, 0, 7); c.restore(); c.stroke()
        # loose ends slither down the side of the shoe
        ex = bx + side * lerp(30, 120, k); ey = by + lerp(70, 200, k)
        c.move_to(bx, by); c.curve_to(bx + side * 40, by + 40 + 60 * k, ex - side * 20, ey - 40, ex, ey + 8 * math.sin(t * 8 + side)); c.stroke()
    c.set_source_rgb(1, 1, 1); c.arc(bx, by, 14 * (1 - k) + 6, 0, 7); c.fill()
    c.restore()


def chip(c, t, txt, x, y, col=RED, a=1.0, fs=44):
    c.select_font_face("Luckiest Guy"); c.set_font_size(fs); e = c.text_extents(txt)
    c.set_source_rgba(0.06, 0.02, 0.12, 0.75 * a); rrect(c, x - e[4] / 2 - 26, y - fs * 0.9, e[4] + 52, fs * 1.8, 22); c.fill()
    c.set_source_rgba(*col, a); c.set_line_width(5); rrect(c, x - e[4] / 2 - 26, y - fs * 0.9, e[4] + 52, fs * 1.8, 22); c.stroke()
    ftext(c, txt, x, y, fs, font="Luckiest Guy", fill=col, stroke=(0.1, 0, 0.1), sw=6, shadow=False, a=a)


def big(c, txt, y, p0, p, size=120, fill=(1, 0.86, 0.15), stroke=(0.75, 0.05, 0.30), rot=-0.04, x=W / 2):
    k = sm((p - p0) * 6)
    if k <= 0: return
    c.save(); c.translate(x, y); sc = 0.6 + 0.4 * k + 0.25 * (1 - sm((p - p0) * 10)); c.scale(sc, sc); c.rotate(rot)
    ftext(c, txt, 0, 0, size, font="Luckiest Guy", fill=fill, stroke=stroke, sw=20, a=k); c.restore()


# ------------------------------------------------------------------ the city in chaos (hook and loop end)
def chaos(c, t, extra=0.0):
    street(c, t)
    # three cars sliding sideways and spinning
    for i, (x0, v, y, col, r0) in enumerate([(-250, 260, HZ + 260, (1, 0.25, 0.35), 0.0), (1250, -230, HZ + 470, (0.20, 0.75, 1.0), 0.6), (300, 120, HZ + 650, (1, 0.75, 0.15), -0.4)]):
        x = (x0 + v * (t + extra) + 400) % 1900 - 400
        car(c, x, y, 0.95, t, rot=r0 + 0.9 * math.sin((t + extra) * 1.3 + i), col=col, brake=1.0)
        speed_lines(c, x - 200 * (1 if v > 0 else -1), y - 60, t, dirx=-1 if v > 0 else 1, a=0.5)
    # pedestrians sliding and toppling on the pavement
    for i, (x0, kind, v) in enumerate([(80, "arjun", 70), (760, "meera", -60), (980, "dad", 55)]):
        x = x0 + v * math.sin((t + extra) * 0.9 + i); ang = 0.5 * math.sin((t + extra) * 1.7 + i * 2)
        person_tilt(c, x, HZ + 40, 0.42, t, ang, kind=kind, who="none", emotion="shock", arm_out=0.8, arm_l=0.8)


def shot_hook(c, t, p):
    z, fx, fy = keys(p, [(0, 1.12, 540, 1250), (0.5, 1.12, 560, 1260), (0.55, 1.45, 540, 1300), (1, 1.6, 540, 1320)])
    c.save(); cam(c, z, fx, fy); shake(c, t, 0.0, 10); shake(c, t, 1.15, 16)
    chaos(c, t)
    # Maya in mid-fall, front and centre
    a = -0.35 - 0.35 * sm(p)
    person_tilt(c, 540, 1700, 0.95, t, a, kind="maya", who="maya", emotion="shock", arm_out=1.0, arm_l=1.0, sweat=0.6)
    c.restore()
    K.flash(c, t, 1.1, dur=0.12)
    vignette(c, 0.55)
    c.save(); c.translate(W / 2, 330); pul = 1 + 0.04 * math.sin(t * 9); c.scale(pul, pul); c.rotate(-0.05)
    ftext(c, "NO FRICTION", 0, -70, 140, font="Luckiest Guy", fill=(1, 0.22, 0.30), stroke=(1, 1, 1), sw=16)
    ftext(c, "FOR 5 SECONDS?", 0, 75, 104, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.35, 0.0, 0.25), sw=16)
    c.restore()


# ------------------------------------------------------------------ story shots
def shot_slip(c, t, p):
    # medium shot: Maya's feet shoot forward, she windmills and goes down
    z, fx, fy = keys(p, [(0, 1.25, 540, 1250), (0.45, 1.35, 540, 1220), (0.5, 1.5, 600, 1250), (1, 1.55, 620, 1260)])
    c.save(); cam(c, z, fx, fy); shake(c, t, T0 + 0.85, 12)
    street(c, t)
    ang = -0.05 - 0.75 * sm((p - 0.2) / 0.7)
    x = 540 + 120 * sm(p)
    person_tilt(c, x, 1600, 1.05, t, ang, kind="maya", who="maya", emotion="shock", arm_out=0.5 + 0.5 * math.sin(t * 11), arm_l=0.5 + 0.5 * math.cos(t * 11), sweat=0.8, walk=1.5)
    speed_lines(c, x + 160, 1580, t, n=4, length=180, dirx=1, a=0.7)
    c.restore(); vignette(c, 0.5)
    K.flash(c, t, T0 + 0.85, dur=0.1)


def shot_feet(c, t, p):
    # ground-level close-up of a sneaker: push arrows, then the friction arrow shatters and the shoe skids
    c.save(); z = lerp(1.0, 1.08, sm(p)) if p < 0.48 else lerp(1.25, 1.35, sm((p - 0.48) * 2)); cam(c, z, 540, 1000)
    if p >= 0.48: shake(c, t, T("feet")["start"] + 1.8, 14)
    c.save(); c.translate(0, -480); sky(c, t); buildings(c, t); c.restore()
    g = cairo.LinearGradient(0, 700, 0, H); g.add_color_stop_rgb(0, 0.18, 0.12, 0.34); g.add_color_stop_rgb(1, 0.06, 0.04, 0.14)
    c.set_source(g); c.rectangle(-600, 700, W + 1200, H + 600); c.fill()
    for i in range(30):
        c.set_source_rgba(1, 1, 1, 0.06); c.arc((i * 191) % W, 800 + (i * 337) % 900, 6 + i % 5, 0, 7); c.fill()
    for k, col in enumerate((PINK, NEON_C, ORANGE)):
        g = cairo.LinearGradient(0, 700, 0, 1500); g.add_color_stop_rgba(0, *col, 0.35); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.rectangle(100 + k * 330, 700, 120, 800); c.fill()
    if p < 0.48:
        q = p / 0.48; sx = 540 - 40 * sm(q)
        sneaker(c, sx, 1150, 1.25, t)
        c.set_line_width(22); c.set_source_rgb(1, 0.85, 0.2); c.move_to(sx + 120, 1250); c.line_to(sx - 260, 1250); c.stroke()
        c.move_to(sx - 300, 1250); c.line_to(sx - 240, 1210); c.line_to(sx - 240, 1290); c.close_path(); c.fill()
        ftext(c, "FOOT PUSHES BACK", 540, 520, 76, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.3, 0, 0.2), sw=14, a=sm(q * 5))
        kk = sm((q - 0.35) * 4)
        c.set_source_rgba(0.4, 1, 0.5, kk); c.set_line_width(22); c.move_to(sx - 200, 1320); c.line_to(sx + 220, 1320); c.stroke()
        c.move_to(sx + 260, 1320); c.line_to(sx + 200, 1280); c.line_to(sx + 200, 1360); c.close_path(); c.fill()
        ftext(c, "GROUND PUSHES YOU", 540, 640, 76, font="Luckiest Guy", fill=(0.5, 1, 0.55), stroke=(0.05, 0.25, 0.1), sw=14, a=kk)
    else:
        q = (p - 0.48) / 0.52; sx = 540 - 520 * sm(q * 1.3)
        sneaker(c, sx, 1150, 1.25, t)
        speed_lines(c, sx + 330, 1100, t, n=6, length=260, dirx=1, a=0.8)
        for i in range(8):  # shattered green arrow
            a_ = i * 0.8; d = 300 * sm(q * 2)
            c.set_source_rgba(0.4, 1, 0.5, 1 - sm(q * 2)); c.rectangle(540 + math.cos(a_) * d - 20, 1320 + math.sin(a_) * d - 10, 50, 20); c.fill()
        big(c, "NO GRIP!", 560, 0.5, p, size=170, fill=(1, 0.25, 0.32), stroke=(1, 1, 1))
    c.restore(); vignette(c, 0.45)
    K.flash(c, t, T("feet")["start"] + 1.8, dur=0.12)


def shot_cars(c, t, p):
    # a car slams the brakes (red lights blazing) but glides on, then spins towards camera
    s0 = T("cars")["start"]
    if p < 0.5:
        q = p / 0.5
        z, fx, fy = keys(q, [(0, 1.15, 300, 1450), (1, 1.25, 640, 1450)])
        c.save(); cam(c, z, fx, fy); street(c, t)
        x = lerp(-50, 900, q)
        car(c, x, 1560, 1.25, t, rot=0.05 * math.sin(t * 6), col=(1, 0.25, 0.35), brake=1.0)
        speed_lines(c, x - 260, 1500, t, n=6, dirx=-1, a=0.7)
        for k in range(4):  # brake sparks... that do nothing
            c.set_source_rgba(1, 0.8, 0.3, 0.6); c.arc(x - 120 - k * 40, 1610 + 6 * math.sin(t * 30 + k), 6, 0, 7); c.fill()
        c.restore()
        chip(c, t, "BRAKES: USELESS", W / 2, 420, RED, a=sm(q * 5), fs=90)
    else:
        q = (p - 0.5) / 0.5
        c.save(); cam(c, lerp(1.3, 1.9, sm(q)), 540, 1450); shake(c, t, s0 + 1.3, 18); street(c, t)
        car(c, 540, 1500, lerp(0.8, 1.3, sm(q)), t, rot=-2.5 * sm(q), col=(0.2, 0.75, 1.0), brake=1.0)
        c.restore()
        big(c, "IT CAN'T TURN!", 430, 0.05, q, size=130)
    vignette(c, 0.5)
    K.flash(c, t, s0 + 1.25, dur=0.1)


def shot_knots(c, t, p):
    # extreme close-up of a tied bow; the loops shrink and the ends slither loose
    c.set_source_rgb(0.08, 0.05, 0.16); c.paint()
    glow(c, 540, 900, 900, PURP, 0.45); glow(c, 900, 500, 500, PINK, 0.3)
    z, fx, fy = keys(p, [(0, 1.0, 540, 980), (0.45, 1.15, 540, 900), (0.5, 1.35, 520, 900), (1, 1.4, 520, 900)])
    c.save(); cam(c, z, fx, fy)
    sneaker(c, 560, 1250, 1.9, t, lace=sm((p - 0.15) / 0.6), col=(0.10, 0.70, 0.95))
    c.restore()
    big(c, "KNOTS UNTIE!", 360, 0.08, p, size=140)
    vignette(c, 0.5)


def shot_nails(c, t, p):
    # a wall shelf: screws creep out of the wall, then the shelf drops
    s0 = T("nails")["start"]
    z = lerp(1.45, 1.55, sm(p)) if p < 0.5 else 1.35
    c.save(); cam(c, z, 540, 900 if p < 0.5 else 1050); shake(c, t, s0 + 1.55, 20)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.40, 0.18, 0.55); g.add_color_stop_rgb(1, 0.22, 0.10, 0.35)
    c.set_source(g); c.rectangle(-600, -600, W + 1200, H + 1200); c.fill()
    for i in range(-6, 16):
        c.set_source_rgba(1, 0.7, 0.9, 0.08); c.rectangle(i * 110, -600, 50, H + 1200); c.fill()
    c.set_source_rgb(0.25, 0.12, 0.20); c.rectangle(-600, 1650, W + 1200, 800); c.fill()  # floor
    out = sm(p / 0.45)
    drop = 0.0 if p < 0.5 else (p - 0.5) * 2
    dy = 900 * drop * drop; rot = 0.5 * sm(drop * 2)
    # screws (left behind on the wall, then falling)
    for sx in (300, 780):
        for k, sy in enumerate((760, 860)):
            yy = sy + (dy * 1.2 if drop > 0 else 0)
            c.set_source_rgb(0.15, 0.07, 0.15); c.arc(sx, sy, 12, 0, 7); c.fill()  # hole
            c.save(); c.translate(sx + 30 * out * (1 if sx > 540 else -1), yy + 10 * out); c.rotate(out * 3 + drop * 8)
            c.set_source_rgb(0.80, 0.82, 0.90); c.rectangle(-6, 0, 12, 60 * out); c.fill()
            c.arc(0, 0, 22, 0, 7); c.fill(); c.set_source_rgb(0.4, 0.4, 0.5); c.set_line_width(5); c.move_to(-14, 0); c.line_to(14, 0); c.stroke()
            c.restore()
            if 0.1 < out < 0.99: glow(c, sx, sy, 50, (1, 1, 1), 0.5)
    # shelf with books, a plant and a speaker
    c.save(); c.translate(540, 800 + dy); c.rotate(rot)
    c.set_source_rgb(0.75, 0.45, 0.25); rrect(c, -330, 0, 660, 40, 8); c.fill()
    cols = [(1, 0.3, 0.4), (0.2, 0.75, 1), (1, 0.8, 0.2), (0.5, 1, 0.4), (0.8, 0.4, 1)]
    for i, col in enumerate(cols):
        c.save(); c.translate(-280 + i * 55, 0); c.rotate(-drop * (0.3 + 0.2 * i)); c.set_source_rgb(*col); c.rectangle(0, -170 + i % 2 * 20, 46, 170 - i % 2 * 20); c.fill(); c.restore()
    c.set_source_rgb(0.85, 0.40, 0.30); c.move_to(110, 0); c.line_to(190, 0); c.line_to(200, -90); c.line_to(100, -90); c.close_path(); c.fill()
    c.set_source_rgb(0.2, 0.8, 0.4)
    for a_ in (-0.6, 0, 0.6): c.save(); c.translate(150, -90); c.rotate(a_); c.scale(0.5, 1); c.arc(0, -70, 70, 0, 7); c.restore(); c.fill()
    c.set_source_rgb(0.1, 0.08, 0.15); rrect(c, 230, -150, 90, 150, 14); c.fill(); glow(c, 275, -75, 60, NEON_C, 0.6)
    c.restore()
    c.restore()
    if p < 0.5: chip(c, t, "SCREWS SLIDE OUT", W / 2, 360, GOLD, a=sm(p * 6), fs=86)
    else: big(c, "CRASH!", 380, 0.5, p, size=170, fill=(1, 0.25, 0.32), stroke=(1, 1, 1))
    vignette(c, 0.5)
    K.flash(c, t, s0 + 1.55, dur=0.12)


def shot_phone(c, t, p):
    # close-up: the phone squirts out of Maya's hand like wet soap and spins away
    s0 = T("phone")["start"]
    z, fx, fy = keys(p, [(0, 1.0, 540, 950), (0.4, 1.05, 540, 930), (0.45, 1.3, 600, 800), (1, 1.35, 600, 760)])
    c.save(); cam(c, z, fx, fy)
    street(c, t); tint(c, (0.05, 0, 0.15), 0.35)
    ox, oy, s = 470, 2550, 2.0
    K.char(c, ox, oy, s, t, kind="maya", who="maya", emotion="shock", arm_out=1.0 if p > 0.3 else 0.6, look=0.6, sweat=0.7)
    hx, hy = K.hand_r(ox, oy, s, 1.0 if p > 0.3 else 0.6)
    q = sm((p - 0.15) / 0.75)
    px = hx - 60 * q; py = hy - 1400 * q + 500 * q * q
    K.phone(c, px, py, 1.7, t, rot=q * 9, glow_k=1.0, buzz=0.4 if p < 0.2 else 0.0)
    if q > 0.05:
        for k in range(5): c.set_source_rgba(0.7, 1, 1, 0.6 * (1 - k / 5)); c.arc(px - 40 * k * q, py + 60 * k * q, 18 - 3 * k, 0, 7); c.fill()
    c.restore()
    big(c, "IT SLIPS OUT!", 330, 0.42, p, size=130, fill=(0.4, 1, 1), stroke=(0.1, 0.1, 0.45))
    vignette(c, 0.45)
    K.flash(c, t, s0 + 0.8, dur=0.1)


def shot_end(c, t, p):
    # pull up over the sliding city, choice card, then fall back into the hook framing for the loop
    z, fx, fy = keys(p, [(0, 0.85, 540, 1150), (0.6, 0.9, 540, 1200), (0.88, 1.0, 540, 1240), (1, 1.12, 540, 1250)])
    c.save(); cam(c, z, fx, fy, slack=600)
    chaos(c, t)
    c.restore()
    vignette(c, 0.55)
    k = sm((p - 0.25) * 5) * (1 - sm((p - 0.95) * 25))
    if k > 0:
        c.set_source_rgba(0.06, 0.02, 0.14, 0.72 * k); rrect(c, 70, 230, W - 140, 520, 50); c.fill()
        c.set_source_rgba(1, 0.86, 0.15, k); c.set_line_width(8); rrect(c, 70, 230, W - 140, 520, 50); c.stroke()
        ftext(c, "COULD YOU SURVIVE", W / 2, 340, 88, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.4, 0.0, 0.3), sw=14, a=k)
        ftext(c, "5 SECONDS?", W / 2, 455, 104, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.4, 0.0, 0.3), sw=14, a=k)
        for x, txt, col in ((300, "YES", (0.25, 0.85, 0.40)), (780, "NO", (1.0, 0.25, 0.32))):
            pp = 1 + 0.06 * math.sin(t * 8 + x)
            c.save(); c.translate(x, 630); c.scale(pp * k, pp * k)
            c.set_source_rgb(*col); rrect(c, -170, -60, 340, 120, 60); c.fill()
            ftext(c, txt, 0, 0, 84, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.1, 0.05, 0.1), sw=10, shadow=False); c.restore()
        ftext(c, "Comment below + follow for more WHAT IFs", W / 2, 1700, 46, a=k)


# ------------------------------------------------------------------ overlay: slow-mo chip and the five-second timer
def overlay(c, t):
    if T0 - 0.2 <= t < T1:
        a = sm((t - T0 + 0.2) * 4) * (1 - sm((t - T1 + 0.2) * 5))
        secs = max(0.0, 5.0 * (1 - (t - T0) / (T1 - T0)))
        chip(c, t, "SLOW-MO", 180, 120, NEON_C, a=a)
        c.select_font_face("Luckiest Guy"); c.set_font_size(64)
        c.set_source_rgba(0.06, 0.02, 0.12, 0.75 * a); rrect(c, 700, 70, 330, 110, 28); c.fill()
        c.set_source_rgba(*RED, a); c.set_line_width(6); rrect(c, 700, 70, 330, 110, 28); c.stroke()
        ftext(c, f"0:{secs:04.1f}", 865, 125, 70, font="Luckiest Guy", fill=(1, 0.3, 0.35), stroke=(0.1, 0, 0.05), sw=6, shadow=False, a=a)


def frame(t, out):
    """v3kit frame without the closing fade-to-black, so the end flows straight back into frame 1 (loop)."""
    if K.SURF_B is None: K.SURF_B = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    B = K.BOUNDS; idx = max(i for i, b in enumerate(B) if b[1] <= t + 1e-6)
    K.draw_shot(out, idx, t)
    XF = 0.28
    if idx + 1 < len(B) and B[idx + 1][0] not in K.HARD_CUTS and B[idx + 1][1] - t < XF:
        K.draw_shot(K.SURF_B, idx + 1, t); c = cairo.Context(out); c.set_source_surface(K.SURF_B, 0, 0); c.paint_with_alpha(1 - (B[idx + 1][1] - t) / XF)
    c = cairo.Context(out)
    if idx + 1 < len(B) and B[idx + 1][0] in K.HARD_CUTS and 0 < B[idx + 1][1] - t < 0.06: c.set_source_rgba(1, 1, 1, 0.8); c.paint()
    overlay(c, t)
    K.subtitles(c, t)


K.frame = frame
K.SHOTS.update(hook=shot_hook, slip=shot_slip, feet=shot_feet, cars=shot_cars, knots=shot_knots, nails=shot_nails, phone=shot_phone, end=shot_end)
K.HARD_CUTS |= {"slip", "feet", "cars", "knots", "nails", "phone", "end"}
K.KEY |= {"friction", "five", "seconds", "stand", "slip", "brake", "sliding", "knot", "shoelaces", "phone", "city"}
K.CUT_WORDS.update({"lost": RED, "can't": RED, "apart": RED, "fall": RED})
K.SUB_Y = 1470
K.bounds({"slip": T("slip")["start"] - 0.1})

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_boing
        sr = K.SR
        def at(sc, d=0.0): return T(sc)["start"] + d
        screech = K.band(np.sign(np.sin(2 * np.pi * np.cumsum(np.full(int(1.2 * sr), 900.0) + 120 * np.sin(np.arange(int(1.2 * sr)) / sr * 40)) / sr)), 700, 4000) * np.hanning(int(1.2 * sr)) * 0.5
        tick = K.tone(1600, 0.03, 0.5)
        cues = [(0.0, fx_thud(sr), 0.9), (0.0, screech, 0.5), (0.05, fx_whoosh(sr, 1.0), 0.5), (1.1, fx_thud(sr), 0.8), (1.0, screech, 0.35)]
        cues += [(T0 + 0.25 * i, tick, 0.35) for i in range(int((T1 - T0) / 0.25))]                                   # the five-second timer
        cues += [(at("slip", -0.1), fx_whoosh(sr, 0.6), 0.6), (at("slip", 0.75), fx_thud(sr), 0.9)]
        cues += [(at("feet", 1.75), K.noise(0.5, 1500, 6000, 4), 0.7), (at("feet", 1.8), fx_whoosh(sr, 0.7), 0.6), (at("feet", 2.0), K.tone(300, 0.4, 0.4, -200), 0.6)]
        cues += [(at("cars", -0.1), screech, 0.55), (at("cars", 1.25), fx_thud(sr), 0.8), (at("cars", 1.25), fx_whoosh(sr, 1.0), 0.6)]
        cues += [(at("knots", 0.4 + 0.25 * k), K.noise(0.12, 2000, 7000, 9 + k), 0.6) for k in range(5)]                # laces slithering
        cues += [(at("nails", 0.2 + 0.18 * k), K.tone(2400 + 300 * k, 0.05, 0.3), 0.6) for k in range(4)]               # screws creaking out
        cues += [(at("nails", 1.55), fx_thud(sr), 1.0), (at("nails", 1.6), K.noise(0.6, 300, 5000, 12), 0.8)]
        cues += [(at("phone", 0.2), fx_boing(sr), 0.5), (at("phone", 0.8), fx_whoosh(sr, 0.8), 0.6)]
        cues += [(at("end", -0.1), fx_whoosh(sr, 1.2), 0.5), (at("end", 0.9), fx_chime(sr), 0.4), (K.TOTAL - 0.35, screech, 0.3)]
        music = [("suspense", 23, 0, T("cars")["start"], 1.0), ("suspense", 47, T("cars")["start"] - 0.3, T("end")["start"], 1.0),
                 ("bouncy", 31, T("end")["start"] - 0.3, K.TOTAL, 0.8)]
        K.mix(music, cues, amb="town", out_name="final.mp4")
    else:
        K.main()
