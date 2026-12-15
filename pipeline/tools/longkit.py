"""Wide 16:9 (1920x1080) kit for Beyond Fiction long videos.
Reuses Sid (hd2d.person) and Bixy (supersid.bot); adds cockroach, housefly, dog Bruno, wide sets,
fact cards, chapter cards and bottom captions. Episode files define SHOTS = {name: fn(c, p, t, line, talk)}."""
import math, json, os, subprocess, sys
import numpy as np, cairocffi as cairo
sys.path.insert(0, "/home/claude/tools")
import hd2d
from hd2d import person, glow, soft_shadow, lit, dk, vignette
from supersid import bot
from shortkit import text, rrect, ease, FONT

LW, LH, LFPS = 1920, 1080, 30
BROWN, DBROWN = (0.50, 0.24, 0.10), (0.28, 0.12, 0.05)
NAVY = (0.16, 0.25, 0.55)
YEL = (1, 0.88, 0.12)


def sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)


def cam(c, p, z0=1.0, z1=1.06, fx=LW / 2, fy=LH / 2):
    z = z0 + (z1 - z0) * sm(p)
    c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)


# ---------------------------------------------------------------- sets
def bedroom(c, t, night=False, dim=0.0):
    top, bot_ = ((0.20, 0.24, 0.42), (0.12, 0.14, 0.28)) if night else ((0.98, 0.86, 0.70), (0.94, 0.72, 0.55))
    g = cairo.LinearGradient(0, 0, 0, LH); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot_)
    c.set_source(g); c.paint()
    # window
    c.set_source_rgb(*((0.10, 0.12, 0.30) if night else (0.55, 0.80, 1.0))); rrect(c, 1250, 140, 420, 330, 20); c.fill()
    if night:
        c.set_source_rgb(1, 0.97, 0.8); c.arc(1560, 230, 40, 0, 7); c.fill()
        c.set_source_rgb(0.20, 0.24, 0.42); c.arc(1580, 220, 36, 0, 7); c.fill()
    c.set_source_rgb(0.98, 0.96, 0.92); c.set_line_width(14); rrect(c, 1250, 140, 420, 330, 20); c.stroke()
    c.move_to(1460, 140); c.line_to(1460, 470); c.stroke()
    # poster
    c.set_source_rgb(0.95, 0.35, 0.30); rrect(c, 250, 160, 220, 290, 10); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8); c.arc(360, 270, 60, 0, 7); c.fill()
    # floor + bed
    c.set_source_rgb(*((0.25, 0.20, 0.25) if night else (0.80, 0.60, 0.42))); c.rectangle(0, 800, LW, LH); c.fill()
    c.set_source_rgb(0.42, 0.28, 0.20); rrect(c, 1080, 640, 760, 230, 30); c.fill()
    c.set_source_rgb(0.55, 0.72, 0.95); rrect(c, 1100, 600, 720, 120, 40); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, 1130, 560, 200, 90, 40); c.fill()
    if dim: c.set_source_rgba(0, 0, 0.05, dim); c.paint()


def kitchen(c, t, evening=False):
    g = cairo.LinearGradient(0, 0, 0, LH)
    if evening: g.add_color_stop_rgb(0, 0.95, 0.62, 0.45); g.add_color_stop_rgb(1, 0.70, 0.38, 0.32)
    else: g.add_color_stop_rgb(0, 1.0, 0.86, 0.55); g.add_color_stop_rgb(1, 0.98, 0.62, 0.30)
    c.set_source(g); c.paint()
    for x in range(-40, LW, 330):
        c.set_source_rgba(0.55, 0.32, 0.18, 0.35); rrect(c, x + 20, 60, 290, 300, 18); c.fill()
        c.set_source_rgba(1, 1, 1, 0.18); c.arc(x + 260, 210, 10, 0, 7); c.fill()
    # fridge
    c.set_source_rgb(0.92, 0.94, 0.97); rrect(c, 1560, 120, 300, 700, 30); c.fill()
    c.set_source_rgb(0.75, 0.78, 0.84); c.rectangle(1560, 400, 300, 8); c.fill(); rrect(c, 1590, 220, 16, 120, 8); c.fill()
    # counter
    c.set_source_rgb(0.62, 0.40, 0.25); c.rectangle(0, 560, 1500, 260); c.fill()
    c.set_source_rgb(0.85, 0.82, 0.78); c.rectangle(0, 540, 1500, 30); c.fill()
    c.set_source_rgb(0.93, 0.80, 0.62); c.rectangle(0, 820, LW, LH); c.fill()
    c.set_source_rgba(0.6, 0.45, 0.30, 0.35); c.set_line_width(4)
    for x in range(-600, LW + 600, 160):
        c.move_to(LW / 2 + (x - LW / 2) * 0.35, 820); c.line_to(x, LH); c.stroke()


def giant_floor(c, t, dark=0.0):
    """Ground-level, bug's-eye view: huge tiles, the dark gap under the fridge."""
    g = cairo.LinearGradient(0, 0, 0, LH); g.add_color_stop_rgb(0, 0.98, 0.84, 0.60); g.add_color_stop_rgb(1, 0.93, 0.70, 0.45)
    c.set_source(g); c.paint()
    c.set_source_rgb(0.86, 0.88, 0.92); c.rectangle(1250, 0, 670, 560); c.fill()      # fridge wall
    c.set_source_rgb(0.10, 0.07, 0.06); c.rectangle(1250, 470, 670, 110); c.fill()    # gap under fridge
    c.set_source_rgb(0.95, 0.83, 0.65); c.move_to(0, 560); c.line_to(LW, 560); c.line_to(LW, LH); c.line_to(0, LH); c.fill()
    c.set_source_rgba(0.6, 0.45, 0.30, 0.45); c.set_line_width(10)
    for x in range(-2400, LW + 2400, 700):
        c.move_to(LW / 2 + (x - LW / 2) * 0.2, 560); c.line_to(x, LH); c.stroke()
    for y in (640, 780, 1000):
        c.move_to(0, y); c.line_to(LW, y); c.stroke()
    if dark: c.set_source_rgba(0, 0, 0.05, dark); c.paint()


def crumb(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.15)
    soft_shadow(c, 0, 70, 220, 30, 0.35)
    c.set_source_rgb(0.86, 0.60, 0.28); rrect(c, -220, -130, 440, 260, 80); c.fill()
    c.set_source_rgba(1, 0.92, 0.7, 0.75); rrect(c, -160, -85, 290, 140, 50); c.fill()
    c.restore()


def walls(c, t, flood=0.0):
    g = cairo.LinearGradient(0, 0, 0, LH); g.add_color_stop_rgb(0, 0.16, 0.12, 0.12); g.add_color_stop_rgb(1, 0.06, 0.04, 0.05)
    c.set_source(g); c.paint()
    # pipes and wires
    for i, (y, col) in enumerate(((220, (0.45, 0.48, 0.52)), (480, (0.55, 0.36, 0.22)), (760, (0.45, 0.48, 0.52)))):
        c.set_source_rgb(*col); c.rectangle(0, y, LW, 70); c.fill()
        c.set_source_rgba(1, 1, 1, 0.15); c.rectangle(0, y + 8, LW, 12); c.fill()
        for x in range(150 + i * 90, LW, 520):
            c.set_source_rgb(*dk(col, 0.3)); c.rectangle(x, y - 10, 40, 90); c.fill()
    c.set_source_rgb(0.85, 0.20, 0.15); c.set_line_width(10)
    c.move_to(0, 380); c.curve_to(600, 330, 1200, 440, LW, 360); c.stroke()
    c.set_source_rgb(0.95, 0.80, 0.15); c.move_to(0, 640); c.curve_to(700, 690, 1300, 600, LW, 660); c.stroke()
    glow(c, 960, 100, 500, (1, 0.8, 0.4), 0.18)
    if flood > 0:
        lvl = LH - flood * 900
        c.set_source_rgba(0.20, 0.45, 0.75, 0.65); c.rectangle(0, lvl, LW, LH); c.fill()
        c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(6)
        c.move_to(0, lvl)
        for x in range(0, LW + 40, 40):
            c.line_to(x, lvl + 10 * math.sin(x * 0.02 + t * 4))
        c.stroke()
        for i in range(30):
            bx = (i * 173) % LW; by = LH - ((t * 120 + i * 97) % (LH - lvl + 1))
            c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(3); c.arc(bx, by, 6 + i % 7, 0, 7); c.stroke()


def hallway(c, t, light=1.0, open_k=0.0):
    g = cairo.LinearGradient(0, 0, 0, LH)
    g.add_color_stop_rgb(0, *dk((0.98, 0.88, 0.72), 1 - light)); g.add_color_stop_rgb(1, *dk((0.90, 0.74, 0.58), 1 - light))
    c.set_source(g); c.paint()
    # front door
    c.set_source_rgb(*dk((0.55, 0.32, 0.18), 1 - light)); rrect(c, 760, 160, 400, 660, 16); c.fill()
    if open_k:
        c.set_source_rgba(1, 0.9, 0.6, open_k); rrect(c, 760, 160, 400 * open_k, 660, 16); c.fill()
    c.set_source_rgb(*dk((0.42, 0.24, 0.13), 1 - light))
    for (x, y) in ((800, 210), (970, 210), (800, 500), (970, 500)):
        rrect(c, x, y, 150, 250, 10); c.fill()
    c.set_source_rgb(0.95, 0.80, 0.30); c.arc(1120, 500, 16, 0, 7); c.fill()
    c.set_source_rgb(*dk((0.70, 0.52, 0.38), 1 - light)); c.rectangle(0, 820, LW, LH); c.fill()
    c.set_source_rgb(*dk((0.80, 0.30, 0.28), 1 - light)); c.save(); c.translate(960, 900); c.scale(1, 0.25); c.arc(0, 0, 330, 0, 7); c.restore(); c.fill()
    # window light patch moving with the time of day
    c.set_source_rgba(1, 0.95, 0.7, 0.25 * light); c.move_to(200, 820); c.line_to(560, 820); c.line_to(700, LH); c.line_to(260, LH); c.fill()


def park(c, t):
    g = cairo.LinearGradient(0, 0, 0, LH); g.add_color_stop_rgb(0, 0.55, 0.82, 1.0); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
    c.set_source(g); c.paint()
    c.set_source_rgb(1, 0.92, 0.5); c.arc(1650, 180, 90, 0, 7); c.fill()
    for (x, s) in ((250, 1.0), (1500, 1.2), (900, 0.7)):
        c.set_source_rgb(0.45, 0.30, 0.20); c.rectangle(x - 18 * s, 500 - 60 * s, 36 * s, 260 * s); c.fill()
        c.set_source_rgb(0.25, 0.62, 0.30); c.arc(x, 420 - 60 * s, 150 * s, 0, 7); c.fill()
    c.set_source_rgb(0.40, 0.75, 0.35); c.rectangle(0, 720, LW, LH); c.fill()
    c.set_source_rgb(0.92, 0.85, 0.65); c.move_to(700, LH); c.curve_to(900, 900, 1000, 800, 1100, 720); c.line_to(1180, 720); c.curve_to(1100, 820, 1050, 950, 1100, LH); c.fill()


def dog_grade(c, a=1.0):
    """Approximate dog colour vision: reds/greens fold into browns/greys, blues and yellows stay."""
    s = c.get_target(); s.flush()
    buf = np.ndarray((LH, LW, 4), np.uint8, buffer=s.get_data())
    b, g, r = buf[..., 0].astype(np.int16), buf[..., 1].astype(np.int16), buf[..., 2].astype(np.int16)
    yel = (r + g) // 2
    nr, ng = yel, yel
    buf[..., 2] = (r + (nr - r) * a).clip(0, 255).astype(np.uint8)
    buf[..., 1] = (g + (ng - g) * a).clip(0, 255).astype(np.uint8)
    s.mark_dirty()


def hex_eye(c, t, a=0.55):
    """Compound-eye overlay: a honeycomb of lenses."""
    r = 46; h = r * math.sqrt(3)
    c.set_line_width(5)
    for j in range(-1, int(LH / h) + 2):
        for i in range(-1, int(LW / (1.5 * r)) + 2):
            x = i * 1.5 * r; y = j * h + (h / 2 if i % 2 else 0)
            c.new_path()
            for k in range(6):
                ang = math.pi / 3 * k
                c.line_to(x + r * math.cos(ang), y + r * math.sin(ang))
            c.close_path()
            c.set_source_rgba(0.1, 0.05, 0.02, a); c.stroke_preserve()
            c.set_source_rgba(1, 1, 1, 0.05 + 0.04 * math.sin(i + j + t)); c.fill()
    # darken the edges: nearly-round field of view
    g = cairo.RadialGradient(LW / 2, LH / 2, 300, LW / 2, LH / 2, 1150)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.7); c.set_source(g); c.paint()


# ---------------------------------------------------------------- characters
def roach(c, x, y, sc, t, hoodie=True, phone=True, talk=0.0, emotion="smug", cake=0.0, sleep=False):
    """Upright cartoon cockroach (the one living in Sid's body). Feet at (x,y); ~1150 px tall at sc=1."""
    c.save(); c.translate(x, y + 6 * math.sin(t * 2)); c.scale(sc, sc)
    soft_shadow(c, 0, 0, 260, 40, 0.45)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for side in (-1, 1):
        for (ax, ay, kx, ky, fx, fy) in ((60, -330, 170, -200, 140, 0), (40, -300, 120, -150, 60, 0)):
            c.set_source_rgb(*DBROWN); c.set_line_width(26)
            c.move_to(side * ax, ay); c.line_to(side * kx, ky); c.line_to(side * fx, fy); c.stroke()
            for k in range(3):
                px = side * (kx + (fx - kx) * (0.25 + 0.25 * k)); py = ky + (fy - ky) * (0.25 + 0.25 * k)
                c.set_line_width(7); c.move_to(px, py); c.line_to(px + side * 26, py - 10); c.stroke()
    c.save(); c.translate(0, -560); c.scale(1, 1.55)
    g = cairo.RadialGradient(-60, -80, 20, 0, 0, 260)
    g.add_color_stop_rgb(0, 0.85, 0.48, 0.22); g.add_color_stop_rgb(0.5, *BROWN); g.add_color_stop_rgb(1, *DBROWN)
    c.arc(0, 0, 230, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()
    c.set_source_rgba(*DBROWN, 0.8); c.set_line_width(6); c.move_to(0, -900); c.line_to(0, -230); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.5); c.save(); c.translate(-100, -760); c.rotate(-0.4); c.scale(1, 2.4); c.arc(0, 0, 26, 0, 7); c.fill(); c.restore()
    if hoodie:
        c.new_path(); rrect(c, -205, -820, 410, 330, 120)
        g = cairo.LinearGradient(-205, 0, 205, 0); g.add_color_stop_rgb(0, *lit(NAVY, 0.18)); g.add_color_stop_rgb(1, *dk(NAVY, 0.3))
        c.set_source(g); c.fill()
        c.set_source_rgb(*dk(NAVY, 0.35)); rrect(c, -110, -610, 220, 80, 30); c.fill()
        c.set_source_rgb(0.95, 0.95, 0.98); c.set_line_width(7)
        for sx in (-40, 40): c.move_to(sx, -800); c.line_to(sx * 1.2, -700); c.stroke()
    if cake:  # cake smears
        c.set_source_rgba(1, 0.95, 0.9, 0.95 * cake)
        for (cx, cy, r) in ((-120, -700, 40), (90, -640, 34), (-30, -560, 28)): c.arc(cx, cy, r, 0, 7); c.fill()
        c.set_source_rgba(0.95, 0.4, 0.55, cake); c.arc(-120, -712, 12, 0, 7); c.fill()
    arm = (0.16, 0.25, 0.55) if hoodie else DBROWN
    wave = math.sin(t * 3) * 20
    for side in (-1, 1):
        c.set_source_rgb(*arm); c.set_line_width(70 if hoodie else 30)
        hx, hy = (-220, -520) if (side < 0 or not phone) else (250, -860 + wave)
        if side > 0 and not phone: hx = 220
        c.move_to(side * 180, -760); c.line_to(side * 270, -620); c.line_to(hx, hy); c.stroke()
        c.set_source_rgb(*DBROWN); c.set_line_width(24); c.move_to(hx, hy); c.line_to(hx + side * 30, hy - 40); c.stroke()
    if phone:
        c.save(); c.translate(300, -960 + wave); c.rotate(0.25)
        c.set_source_rgb(0.1, 0.1, 0.12); rrect(c, -55, -95, 110, 190, 18); c.fill()
        c.set_source_rgb(0.35, 0.75, 1.0); rrect(c, -45, -82, 90, 164, 12); c.fill(); c.restore()
    hx, hy = 0, -950
    g = cairo.RadialGradient(hx - 40, hy - 40, 10, hx, hy, 160)
    g.add_color_stop_rgb(0, 0.82, 0.46, 0.22); g.add_color_stop_rgb(1, *DBROWN)
    c.save(); c.translate(hx, hy); c.scale(1.15, 0.95); c.arc(0, 0, 150, 0, 7); c.restore(); c.set_source(g); c.fill()
    c.set_source_rgb(*DBROWN); c.set_line_width(12)
    sway = 30 * math.sin(t * 1.7)
    for side in (-1, 1):
        c.move_to(side * 60, hy - 120); c.curve_to(side * 140, hy - 380, side * 360 + sway, hy - 420, side * 520 + sway, hy - 330); c.stroke()
    for side in (-1, 1):
        ex, ey = side * 62, hy - 20
        c.set_source_rgb(1, 1, 1); c.save(); c.translate(ex, ey); c.scale(1, 1.15); c.arc(0, 0, 48, 0, 7); c.restore(); c.fill()
        if sleep:
            c.set_source_rgb(*DBROWN); c.save(); c.translate(ex, ey); c.scale(1, 1.15); c.arc(0, 0, 50, math.pi, 2 * math.pi); c.restore(); c.fill()
            c.rectangle(ex - 50, ey - 4, 100, 10); c.fill()
            continue
        c.set_source_rgb(0.05, 0.05, 0.06); c.arc(ex + 12, ey + 8, 24, 0, 7); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(ex + 4, ey - 2, 8, 0, 7); c.fill()
        if emotion == "smug":
            c.set_source_rgb(*DBROWN); c.save(); c.translate(ex, ey - 30); c.rotate(side * 0.18); c.rectangle(-55, -40, 110, 34); c.fill(); c.restore()
    c.set_source_rgb(0.15, 0.05, 0.03)
    if talk > 0.1:
        c.save(); c.translate(5, hy + 75); c.scale(1, 0.4 + 0.8 * talk); c.arc(0, 0, 40, 0, 7); c.restore(); c.fill()
    else:
        c.set_line_width(10); c.move_to(-70, hy + 70); c.curve_to(-20, hy + 110, 40, hy + 105, 85, hy + 55); c.stroke()
        c.set_source_rgb(1, 1, 1); c.move_to(-20, hy + 92); c.line_to(-8, hy + 118); c.line_to(4, hy + 96); c.fill()
    c.restore()


def roach_sid(c, x, y, sc, t, emotion="shock", run=0.0, flip=False, talk=0.0):
    """Sid as a cockroach, side-on, on the floor: shell + Sid's black quiff + worried eyes. ~600 px long at sc=1."""
    c.save(); c.translate(x, y); c.scale(-sc if flip else sc, sc)
    soft_shadow(c, 0, 10, 300, 30, 0.4)
    ph = t * (22 if run else 3)
    c.set_source_rgb(*DBROWN); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, lx in enumerate((-150, 0, 150)):
        for side in (-1, 1):
            sw = (40 if run else 6) * math.sin(ph + i * 2 + side)
            c.move_to(lx, -60); c.line_to(lx + side * 40 + sw, -20); c.line_to(lx + side * 70 + sw * 1.4, 0); c.stroke()
    c.save(); c.translate(-40, -110); c.scale(1.9, 0.75)
    g = cairo.RadialGradient(-40, -50, 10, 0, 0, 160)
    g.add_color_stop_rgb(0, 0.88, 0.52, 0.25); g.add_color_stop_rgb(0.6, *BROWN); g.add_color_stop_rgb(1, *DBROWN)
    c.arc(0, 0, 150, 0, 7); c.set_source(g); c.fill(); c.restore()
    c.set_source_rgba(*DBROWN, 0.7); c.set_line_width(5); c.move_to(-300, -110); c.line_to(150, -110); c.stroke()
    # head
    hx, hy = 250, -110
    c.set_source_rgb(*BROWN); c.arc(hx, hy, 95, 0, 7); c.fill()
    # Sid's quiff on the bug head
    c.set_source_rgb(0.08, 0.06, 0.06)
    c.move_to(hx - 80, hy - 50); c.curve_to(hx - 60, hy - 150, hx + 60, hy - 170, hx + 90, hy - 90); c.curve_to(hx + 20, hy - 110, hx - 30, hy - 80, hx - 80, hy - 50); c.fill()
    sway = 25 * math.sin(t * (9 if run else 2))
    c.set_source_rgb(*DBROWN); c.set_line_width(8)
    for k in (0, 1):
        c.move_to(hx + 40, hy - 70); c.curve_to(hx + 160, hy - 260 - 40 * k, hx + 320 + sway, hy - 280 - 60 * k, hx + 420 + sway, hy - 180 - 70 * k); c.stroke()
    for k, ex in enumerate((hx + 5, hx + 60)):
        ey = hy - 15
        r = 32 if emotion == "shock" else 26
        c.set_source_rgb(1, 1, 1); c.arc(ex, ey, r, 0, 7); c.fill()
        c.set_source_rgb(0.05, 0.05, 0.06); c.arc(ex + 6, ey + 2, 13, 0, 7); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(ex + 2, ey - 4, 5, 0, 7); c.fill()
    c.set_source_rgb(0.15, 0.05, 0.03)
    if emotion == "shock" or talk > 0.1:
        c.save(); c.translate(hx + 40, hy + 45); c.scale(1, 0.6 + 0.7 * max(talk, 0.5 if emotion == "shock" else 0)); c.arc(0, 0, 20, 0, 7); c.restore(); c.fill()
    else:
        c.set_line_width(6); c.move_to(hx + 15, hy + 45); c.curve_to(hx + 30, hy + 58, hx + 55, hy + 58, hx + 70, hy + 42); c.stroke()
    if emotion == "shock":
        c.set_source_rgb(0.55, 0.85, 1.0); c.move_to(hx - 50, hy - 70); c.curve_to(hx - 70, hy - 40, hx - 30, hy - 40, hx - 50, hy - 70); c.fill()
    c.restore()


def small_roach(c, x, y, sc, t, seed=0, rest=True):
    c.save(); c.translate(x, y); c.scale(sc * (1 if seed % 2 else -1), sc)
    c.set_source_rgb(*DBROWN); c.set_line_width(10)
    for lx in (-60, 0, 60):
        for side in (-1, 1): c.move_to(lx, -20); c.line_to(lx + side * 30, 10); c.stroke()
    c.set_source_rgb(*BROWN); c.save(); c.translate(0, -40); c.scale(1.8, 0.7); c.arc(0, 0, 60, 0, 7); c.restore(); c.fill()
    c.arc(110, -40, 32, 0, 7); c.fill()
    sw = 10 * math.sin(t * 1.5 + seed)
    c.set_source_rgb(*DBROWN); c.set_line_width(5)
    c.move_to(125, -60); c.curve_to(180, -140, 240 + sw, -150, 280 + sw, -100); c.stroke()
    for ex in (105, 128):
        c.set_source_rgb(1, 1, 1); c.arc(ex, -48, 10, 0, 7); c.fill()
        c.set_source_rgb(0, 0, 0)
        if rest: c.rectangle(ex - 10, -50, 20, 4); c.fill()
        else: c.arc(ex + 2, -47, 5, 0, 7); c.fill()
    c.restore()


def old_roach(c, x, y, sc, t, talk=0.0):
    small_roach(c, x, y, sc, t, seed=2, rest=False)
    c.save(); c.translate(x, y); c.scale(-sc, sc)  # white eyebrows + whiskers make him "old"
    c.set_source_rgb(0.95, 0.95, 0.95); c.set_line_width(7)
    for ex in (105, 128): c.move_to(ex - 14, -66); c.line_to(ex + 12, -70); c.stroke()
    for k in (-1, 1): c.move_to(120, -20); c.line_to(170, -20 + k * 18); c.stroke()
    if talk > 0.1: c.set_source_rgb(0.1, 0.03, 0.02); c.arc(122, -22, 6 + 6 * talk, 0, 7); c.fill()
    c.restore()


def fly(c, x, y, sc, t, sid=True, flying=True, upside=False, emotion="happy", blur=1.0):
    """Cartoon housefly with big red eyes. If sid=True he has Sid's quiff. ~360 px wide at sc=1."""
    c.save(); c.translate(x, y + (8 * math.sin(t * 5) if flying else 0)); c.scale(sc, -sc if upside else sc)
    # wings (fast flap blur)
    flap = math.sin(t * 60) if flying else 0.3
    for side in (-1, 1):
        c.save(); c.translate(side * 40, -80); c.rotate(side * (0.5 + 0.35 * flap))
        c.set_source_rgba(0.85, 0.95, 1.0, 0.45 * blur); c.save(); c.scale(0.55, 1); c.arc(0, -110, 110, 0, 7); c.restore(); c.fill()
        c.set_source_rgba(0.5, 0.6, 0.7, 0.5); c.set_line_width(3); c.save(); c.scale(0.55, 1); c.arc(0, -110, 110, 0, 7); c.restore(); c.stroke()
        c.restore()
    c.set_source_rgb(0.12, 0.12, 0.14); c.set_line_width(9)
    for lx in (-50, 0, 50):
        for side in (-1, 1): c.move_to(lx * 0.6, 20); c.line_to(lx + side * 30, 90); c.line_to(lx + side * 46, 120); c.stroke()
    g = cairo.RadialGradient(-20, -30, 10, 0, 0, 120)
    g.add_color_stop_rgb(0, 0.40, 0.42, 0.48); g.add_color_stop_rgb(1, 0.10, 0.10, 0.12)
    c.save(); c.scale(1.3, 0.9); c.arc(0, 0, 100, 0, 7); c.restore(); c.set_source(g); c.fill()
    c.set_source_rgba(0.9, 0.9, 0.95, 0.25); c.set_line_width(10)
    for k in (-30, 10): c.move_to(-60, k); c.line_to(60, k); c.stroke()
    hx, hy = 0, -120
    c.set_source_rgb(0.18, 0.18, 0.2); c.arc(hx, hy, 70, 0, 7); c.fill()
    for side in (-1, 1):
        ex = hx + side * 58
        g = cairo.RadialGradient(ex - 15, hy - 25, 5, ex, hy - 10, 60)
        g.add_color_stop_rgb(0, 1.0, 0.55, 0.45); g.add_color_stop_rgb(1, 0.65, 0.05, 0.05)
        c.save(); c.translate(ex, hy - 10); c.scale(0.9, 1.05); c.arc(0, 0, 55, 0, 7); c.restore(); c.set_source(g); c.fill()
        c.set_source_rgba(1, 1, 1, 0.8); c.arc(ex - 14, hy - 34, 12, 0, 7); c.fill()
        c.set_source_rgb(0.05, 0.02, 0.02); c.arc(ex + side * -6, hy - 4, 14, 0, 7); c.fill()
    if sid:
        c.set_source_rgb(0.08, 0.06, 0.06)
        c.move_to(hx - 40, hy - 50); c.curve_to(hx - 30, hy - 120, hx + 50, hy - 130, hx + 60, hy - 70); c.curve_to(hx + 10, hy - 85, hx - 10, hy - 65, hx - 40, hy - 50); c.fill()
    c.set_source_rgb(0.08, 0.05, 0.05); c.set_line_width(6)
    if emotion == "shock":
        c.arc(hx, hy + 45, 12, 0, 7); c.fill()
    else:
        c.move_to(hx - 18, hy + 40); c.curve_to(hx - 5, hy + 52, hx + 8, hy + 52, hx + 20, hy + 38); c.stroke()
    c.restore()


def dog(c, x, y, sc, t, wag=1.0, emotion="happy", sit=True, sleep=False, look=0.0, ears_up=0.0, sniff=0.0):
    """Bruno: golden-brown pup with floppy ears and a red collar. Feet at (x,y), ~620 px tall at sc=1."""
    fur, dfur, light_ = (0.86, 0.60, 0.30), (0.62, 0.38, 0.16), (0.98, 0.88, 0.70)
    c.save(); c.translate(x, y); c.scale(sc, sc)
    soft_shadow(c, 0, 0, 260, 36, 0.4)
    # tail
    tw = math.sin(t * (16 if wag > 0.5 else 4)) * (0.6 * wag)
    c.save(); c.translate(-170, -150); c.rotate(-0.9 + tw)
    c.set_source_rgb(*dfur); c.set_line_width(36); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(0, 0); c.curve_to(-40, -80, -20, -150, 30, -190); c.stroke()
    c.restore()
    if sleep:
        c.set_source_rgb(*fur); c.save(); c.translate(0, -110); c.scale(1.7, 0.75); c.arc(0, 0, 150, 0, 7); c.restore(); c.fill()
        hx, hy = 210, -120
    else:
        c.set_source_rgb(*dfur)
        for lx in (-130, 110):  # back legs / front legs
            rrect(c, lx - 30, -150, 60, 150, 26); c.fill()
        c.set_source_rgb(*fur); c.save(); c.translate(-20, -200); c.scale(1.25, 1.0); c.arc(0, 0, 160, 0, 7); c.restore(); c.fill()
        c.set_source_rgb(*light_); c.save(); c.translate(70, -170); c.scale(0.7, 0.9); c.arc(0, 0, 90, 0, 7); c.restore(); c.fill()
        c.set_source_rgb(*fur)
        for lx in (60, 150): rrect(c, lx - 28, -200, 56, 200, 26); c.fill()
        c.set_source_rgb(*light_)
        for lx in (60, 150): c.save(); c.translate(lx, -10); c.scale(1.2, 0.6); c.arc(0, 0, 32, 0, 7); c.restore(); c.fill()
        hx, hy = 110 + 20 * look, -400 + 6 * math.sin(t * 2)
    # head
    c.set_source_rgb(*fur); c.arc(hx, hy, 125, 0, 7); c.fill()
    c.set_source_rgb(*light_); c.save(); c.translate(hx + 20, hy + 55); c.scale(1.15, 0.8); c.arc(0, 0, 70, 0, 7); c.restore(); c.fill()
    # ears
    for side in (-1, 1):
        c.save(); c.translate(hx + side * 95, hy - 70); c.rotate(side * (0.35 - 0.9 * ears_up) + 0.08 * math.sin(t * 3))
        c.set_source_rgb(*dfur); c.save(); c.scale(0.55, 1.1); c.arc(0, 70, 80, 0, 7); c.restore(); c.fill(); c.restore()
    # collar
    if not sleep:
        c.set_source_rgb(0.85, 0.15, 0.15); c.set_line_width(26); c.move_to(hx - 90, hy + 110); c.curve_to(hx - 30, hy + 140, hx + 50, hy + 140, hx + 100, hy + 105); c.stroke()
        c.set_source_rgb(1, 0.85, 0.2); c.arc(hx + 10, hy + 150, 18, 0, 7); c.fill()
    # eyes
    for side in (-1, 1):
        ex, ey = hx + side * 48 + 12 * look, hy - 15
        if sleep or emotion == "sleep":
            c.set_source_rgb(0.15, 0.08, 0.05); c.set_line_width(7); c.arc(ex, ey, 18, 0.2, math.pi - 0.2); c.stroke(); continue
        c.set_source_rgb(0.08, 0.05, 0.04); c.arc(ex, ey, 24 if emotion != "sad" else 26, 0, 7); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(ex - 7, ey - 8, 8, 0, 7); c.fill()
        if emotion == "sad":
            c.set_source_rgb(*dfur); c.set_line_width(9); c.move_to(ex - side * 30, ey - 30); c.line_to(ex + side * 18, ey - 44); c.stroke()
    # nose + mouth
    nx, ny = hx + 22 + 8 * look, hy + 40 + 4 * math.sin(t * 30) * sniff
    c.set_source_rgb(0.1, 0.06, 0.05); c.save(); c.translate(nx, ny); c.scale(1.3, 0.9); c.arc(0, 0, 22, 0, 7); c.restore(); c.fill()
    if emotion == "happy" and not sleep:
        c.set_source_rgb(0.1, 0.06, 0.05); c.set_line_width(6)
        c.move_to(nx, ny + 18); c.line_to(nx, ny + 34); c.curve_to(nx - 20, ny + 50, nx - 40, ny + 40, nx - 46, ny + 30); c.move_to(nx, ny + 34); c.curve_to(nx + 20, ny + 50, nx + 40, ny + 40, nx + 46, ny + 30); c.stroke()
        c.set_source_rgb(0.95, 0.45, 0.50); c.save(); c.translate(nx + 4, ny + 62); c.scale(0.8, 1.1); c.arc(0, 0, 20, 0, math.pi); c.restore(); c.fill()
    c.restore()


def slipper(c, x, y, sc, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.set_source_rgb(0.95, 0.40, 0.55); rrect(c, -380, -120, 760, 240, 120); c.fill()
    c.set_source_rgb(0.80, 0.25, 0.40); rrect(c, -100, -140, 300, 120, 50); c.fill()
    c.set_source_rgba(1, 1, 1, 0.5)
    for k in range(5): c.arc(-250 + k * 110, 40, 16, 0, 7); c.fill()
    c.restore()


def newspaper(c, x, y, sc, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.set_source_rgb(0.92, 0.92, 0.88); rrect(c, -90, -330, 180, 660, 30); c.fill()
    c.set_source_rgba(0.3, 0.3, 0.3, 0.6)
    for k in range(10): c.rectangle(-60, -280 + k * 55, 120, 12); c.fill()
    c.restore()


def sandwich(c, x, y, sc):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    soft_shadow(c, 0, 60, 400, 40, 0.35)
    c.set_source_rgb(0.92, 0.72, 0.42); rrect(c, -420, -20, 840, 80, 30); c.fill()
    c.set_source_rgb(0.35, 0.75, 0.30); c.move_to(-440, -30)
    for k in range(18): c.line_to(-440 + k * 52, -30 + (25 if k % 2 else -10))
    c.line_to(440, -30); c.fill()
    c.set_source_rgb(0.90, 0.30, 0.25); rrect(c, -380, -70, 760, 45, 20); c.fill()
    c.set_source_rgb(0.98, 0.80, 0.45); rrect(c, -420, -180, 840, 110, 50); c.fill()
    c.restore()


def bin_(c, x, y, sc):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgb(0.35, 0.55, 0.40); c.move_to(-120, -300); c.line_to(120, -300); c.line_to(95, 0); c.line_to(-95, 0); c.fill()
    c.set_source_rgb(0.28, 0.45, 0.33); rrect(c, -135, -330, 270, 40, 14); c.fill()
    c.restore()


def clock_badge(c, txt, x=1700, y=110):
    c.set_source_rgba(0, 0, 0, 0.55); rrect(c, x - 170, y - 55, 340, 110, 55); c.fill()
    text(c, txt, x, y, 64, rgb=(1, 1, 1))


def zzz(c, x, y, t):
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1
        text(c, "z", x + 40 * ph * 3, y - 160 * ph, 40 + 30 * k, rgb=(1, 1, 1), a=1 - ph)


def flash(c, a):
    if a > 0: c.set_source_rgba(1, 1, 1, a); c.paint()


def speed_lines(c, t, a=0.6, y0=300, y1=900):
    c.set_line_width(6)
    for i in range(24):
        y = y0 + (i * 97) % (y1 - y0); x = (LW - (t * 3200 + i * 431) % (LW + 600))
        c.set_source_rgba(1, 1, 1, a); c.move_to(x, y); c.line_to(x + 260, y); c.stroke()


# ---------------------------------------------------------------- cards
def fact_card(c, p, t, big, small, actor=None, col=(0.16, 0.20, 0.42)):
    g = cairo.LinearGradient(0, 0, LW, LH); g.add_color_stop_rgb(0, *lit(col, 0.15)); g.add_color_stop_rgb(1, *dk(col, 0.35))
    c.set_source(g); c.paint()
    for i in range(14):  # floating dots
        x = (i * 271 + t * 30) % LW; y = (i * 173 + math.sin(t + i) * 40) % LH
        c.set_source_rgba(1, 1, 1, 0.06); c.arc(x, y, 30 + i * 3, 0, 7); c.fill()
    k = sm(p * 6)
    c.save(); c.translate(1150, 430); s = 0.6 + 0.4 * k + 0.03 * math.sin(t * 3); c.scale(s, s)
    sz = 240 if len(big) <= 6 else (190 if len(big) <= 9 else 150)
    text(c, big, 0, 0, sz, rgb=YEL, stroke=16)
    c.restore()
    text(c, small.upper(), 1150, 640, 58, rgb=(1, 1, 1), a=sm(p * 6 - 1))
    c.set_source_rgba(1, 1, 1, 0.15); rrect(c, 70, 70, 300, 70, 35); c.fill()
    text(c, "REAL FACT", 220, 105, 40, rgb=(1, 1, 1))
    if actor: actor(c, t)


def chapter_card(c, p, t, num, title, sub):
    c.set_source_rgb(0.07, 0.07, 0.12); c.paint()
    glow(c, LW / 2, LH / 2, 700, (0.95, 0.55, 0.20), 0.25)
    a = sm(p * 4) * (1 - sm((p - 0.85) * 7))
    text(c, f"SWAP #{num}", LW / 2, 330, 70, rgb=(1, 1, 1), a=a)
    c.save(); c.translate(LW / 2, 520); s = 0.9 + 0.1 * sm(p * 3); c.scale(s, s)
    text(c, title, 0, 0, 170, rgb=YEL, stroke=14, a=a); c.restore()
    text(c, sub, LW / 2, 700, 52, rgb=(0.85, 0.85, 0.9), a=a)


# ---------------------------------------------------------------- captions + render
def caption_bar(c, words, a=1.0):
    if not words: return
    s = " ".join(words)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(56)
    w = c.text_extents(s)[4]
    c.set_source_rgba(0, 0, 0, 0.55 * a); rrect(c, LW / 2 - w / 2 - 34, 950, w + 68, 90, 45); c.fill()
    text(c, s, LW / 2, 995, 56, rgb=(1, 1, 1), a=a)


def chunk_words(txt, n=7):
    w = txt.split(); return [w[i:i + n] for i in range(0, len(w), n)] or [[]]


def render_range(folder, shots, t0, t1, out, no_caption=("title", "ch1", "ch2", "ch3", "outro_end")):
    tm = json.load(open(f"{folder}/timing.json")); sc = json.load(open(f"{folder}/script.json"))["lines"]
    lines = [dict(a, **{k: v for k, v in b.items() if k not in a}) for a, b in zip(tm["lines"], sc)]
    for i in range(1, len(lines)):  # a reaction line on a fact card keeps the card's text
        for key in ("big", "small"):
            if key not in lines[i] and lines[i]["shot"] == lines[i - 1]["shot"] and key in lines[i - 1]: lines[i][key] = lines[i - 1][key]
    # each shot keeps running through the gap after its line; a shot spans consecutive lines with the same name
    spans = []
    for i, ln in enumerate(lines):
        end = lines[i + 1]["start"] if i + 1 < len(lines) else tm["total"]
        spans.append((ln["start"] if i else 0.0, end, ln))
    groups = []  # (shot name, start, end) for p across a run of lines
    for st, en, ln in spans:
        if groups and groups[-1][0] == ln["shot"]: groups[-1][2] = en
        else: groups.append([ln["shot"], st, en])
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW, LH)
    tmp = out[:-4] + ".tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{LW}x{LH}", "-r", str(LFPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp],
                          stdin=subprocess.PIPE)
    f0, f1 = int(round(t0 * LFPS)), int(round(t1 * LFPS))
    for f in range(f0, f1):
        t = f / LFPS; hd2d.T_ABS[0] = t
        c = cairo.Context(surf); c.set_operator(cairo.OPERATOR_SOURCE); c.set_source_rgb(0, 0, 0); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        ln = next(s[2] for s in reversed(spans) if s[0] <= t + 1e-6)
        g = next(gg for gg in reversed(groups) if gg[1] <= t + 1e-6)
        p = (t - g[1]) / max(0.01, g[2] - g[1])
        speaking = ln["start"] <= t <= ln["end"]
        talk = (0.45 + 0.45 * abs(math.sin(t * 13))) if speaking else 0.0
        c.save(); shots[ln["shot"]](c, p, t, ln, talk); c.restore()
        if ln["shot"] not in no_caption and speaking:
            ch = chunk_words(ln["text"]); k = min(len(ch) - 1, int((t - ln["start"]) / max(0.01, ln["end"] - ln["start"]) * len(ch)))
            caption_bar(c, ch[k])
        # short dip to black around chapter changes
        for gg in groups:
            d = abs(t - gg[1])
            if gg[0].startswith("ch") and d < 0.25: c.set_source_rgba(0, 0, 0, 1 - d / 0.25); c.paint()
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    os.replace(tmp, out)


def still(folder, shots, t, out):
    tm = json.load(open(f"{folder}/timing.json")); sc = json.load(open(f"{folder}/script.json"))["lines"]
    render_range.__globals__  # noqa
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW, LH)
    lines = [dict(a, **{k: v for k, v in b.items() if k not in a}) for a, b in zip(tm["lines"], sc)]
    for i in range(1, len(lines)):  # a reaction line on a fact card keeps the card's text
        for key in ("big", "small"):
            if key not in lines[i] and lines[i]["shot"] == lines[i - 1]["shot"] and key in lines[i - 1]: lines[i][key] = lines[i - 1][key]
    ln = next(l for l in reversed(lines) if l["start"] <= t + 1e-6)
    hd2d.T_ABS[0] = t
    c = cairo.Context(surf); c.set_source_rgb(0, 0, 0); c.paint()
    p = 0.5
    c.save(); shots[ln["shot"]](c, p, t, ln, 0.6); c.restore()
    caption_bar(c, chunk_words(ln["text"])[0])
    surf.write_to_png(out)


# ---------------------------------------------------------------- ants
def ant(c, x, y, sc, t, sid=False, walk=0.0, emotion="neutral", lift=0.0, flip=False, col=None):
    """Side-on cartoon ant; sid=True gives Sid's quiff + big eyes. ~520 px long at sc=1. lift: arms up holding a load."""
    if col is None: col = (0.72, 0.22, 0.12) if sid else (0.22, 0.13, 0.10)
    c.save(); c.translate(x, y); c.scale(-sc if flip else sc, sc)
    soft_shadow(c, 0, 6, 240, 24, 0.35)
    ph = t * 18 * walk
    c.set_source_rgb(*dk(col, 0.2)); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, lx in enumerate((-40, 20, 80)):
        for side in (-1, 1):
            sw = 30 * walk * math.sin(ph + i * 2.1 + side)
            c.move_to(lx, -90); c.line_to(lx + side * 40 + sw, -45); c.line_to(lx + side * 55 + sw * 1.3, 0); c.stroke()
    g = cairo.RadialGradient(-20, -30, 5, 0, 0, 120)
    g.add_color_stop_rgb(0, *lit(col, 0.35)); g.add_color_stop_rgb(1, *col)
    c.save(); c.translate(-150, -120); c.scale(1.35, 1.0); c.arc(0, 0, 90, 0, 7); c.restore(); c.set_source(g); c.fill()
    c.set_source_rgb(*col); c.save(); c.translate(30, -110); c.scale(1.2, 0.8); c.arc(0, 0, 55, 0, 7); c.restore(); c.fill()
    hx, hy = 150, -150
    c.set_source_rgb(*lit(col, 0.1)); c.arc(hx, hy, 70, 0, 7); c.fill()
    sway = 14 * math.sin(t * 3)
    c.set_source_rgb(*dk(col, 0.2)); c.set_line_width(8)
    for k in (0, 1):
        c.move_to(hx + 20, hy - 55); c.line_to(hx + 60 + 30 * k, hy - 150); c.line_to(hx + 150 + 20 * k + sway, hy - 170 + 25 * k); c.stroke()
    if lift:
        c.set_line_width(12)
        for k in (-1, 1): c.move_to(hx - 40, hy + 30); c.line_to(hx - 50 + 20 * k, hy - 120 * lift); c.stroke()
    if sid:
        c.set_source_rgb(0.08, 0.06, 0.06)
        c.move_to(hx - 60, hy - 35); c.curve_to(hx - 45, hy - 115, hx + 45, hy - 120, hx + 65, hy - 55); c.curve_to(hx + 10, hy - 75, hx - 20, hy - 55, hx - 60, hy - 35); c.fill()
        for ex in (hx + 5, hx + 45):
            r = 24 if emotion == "shock" else 19
            c.set_source_rgb(1, 1, 1); c.arc(ex, hy - 5, r, 0, 7); c.fill()
            c.set_source_rgb(0.04, 0.04, 0.05); c.arc(ex + 5, hy - 3, 10, 0, 7); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(ex + 2, hy - 8, 4, 0, 7); c.fill()
        c.set_source_rgb(0.1, 0.03, 0.02)
        if emotion == "shock": c.arc(hx + 28, hy + 38, 12, 0, 7); c.fill()
        else:
            c.set_line_width(5); c.move_to(hx + 8, hy + 32); c.curve_to(hx + 20, hy + 44, hx + 38, hy + 44, hx + 50, hy + 30); c.stroke()
    else:
        c.set_source_rgb(0.02, 0.02, 0.02); c.arc(hx + 35, hy - 10, 12, 0, 7); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(hx + 32, hy - 14, 4, 0, 7); c.fill()
    c.restore()


def sugar_cube(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.97, 0.97, 1.0); c.rectangle(-150, -260, 300, 260); c.fill()
    c.set_source_rgb(0.86, 0.88, 0.95); c.move_to(150, -260); c.line_to(210, -300); c.line_to(210, -40); c.line_to(150, 0); c.fill()
    c.set_source_rgb(1, 1, 1); c.move_to(-150, -260); c.line_to(-90, -300); c.line_to(210, -300); c.line_to(150, -260); c.fill()
    c.set_source_rgba(0.75, 0.78, 0.86, 0.6)
    for i in range(40): c.rectangle(-140 + (i * 53) % 280, -250 + (i * 37) % 240, 10, 10); c.fill()
    c.restore()


def tunnel(c, t, light=0.0):
    g = cairo.LinearGradient(0, 0, 0, LH); g.add_color_stop_rgb(0, 0.78, 0.58, 0.36); g.add_color_stop_rgb(1, 0.60, 0.42, 0.25)
    c.set_source(g); c.paint()
    c.set_source_rgb(0.42, 0.28, 0.16)
    for (cx, cy, rx, ry) in ((420, 520, 380, 230), (1400, 450, 420, 260), (950, 880, 700, 170)):
        c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
    for i in range(60):
        c.set_source_rgba(0.55, 0.38, 0.22, 0.35); c.arc((i * 337) % LW, (i * 211) % LH, 6 + i % 9, 0, 7); c.fill()
    if light: glow(c, LW - 200, 200, 500, (1, 0.9, 0.6), 0.4 * light)


def garden_trail(c, t):
    g = cairo.LinearGradient(0, 0, 0, LH); g.add_color_stop_rgb(0, 0.60, 0.85, 1.0); g.add_color_stop_rgb(1, 0.9, 0.97, 1.0)
    c.set_source(g); c.paint()
    c.set_source_rgb(0.95, 0.88, 0.75); c.rectangle(1300, 0, 620, 800); c.fill()  # house wall
    c.set_source_rgb(0.35, 0.68, 0.30); c.rectangle(0, 760, LW, LH); c.fill()
    for i in range(70):
        x = (i * 97) % 1350; h = 60 + (i * 37) % 120
        c.set_source_rgb(0.25, 0.55 + (i % 3) * 0.05, 0.22); c.move_to(x, 800); c.line_to(x + 12, 800 - h); c.line_to(x + 24, 800); c.fill()
    # smell trail dots leading to the wall
    for i in range(40):
        k = i / 40; x = 80 + k * 1300; y = 860 - 40 * math.sin(k * 6)
        c.set_source_rgba(0.95, 0.85, 0.30, 0.25 + 0.25 * math.sin(t * 3 - i * 0.5)); c.arc(x, y, 10, 0, 7); c.fill()
