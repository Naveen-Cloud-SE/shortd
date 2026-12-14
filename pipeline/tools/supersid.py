"""Super Sid art kit (Sid look locked 2026-12-14: fair skin, quiff, clean-shaven, navy hoodie).
Builds on bluedoor (bedroom, sky, sparkles, items, FX, episode) and minutethief (clock town, crowd)."""
import sys, math
sys.path.insert(0, "/home/claude/tools"); sys.path.insert(0, "/home/claude/bluedoor")
from minutethief import *
from common import face


def cape(c, x, y, s, t, col=(0.92, 0.18, 0.22), fly=0.0):
    wave = 30 * math.sin(t * 5) + 120 * fly
    c.new_path(); c.move_to(x - 85 * s, y - 640 * s); c.line_to(x + 85 * s, y - 640 * s)
    c.curve_to(x + 160 * s, y - 400 * s, x + 200 * s + wave * s, y - 200 * s, x + 230 * s + wave * s, y - 60 * s)
    c.curve_to(x + 80 * s, y - 20 * s, x - 80 * s, y - 20 * s, x - 230 * s + wave * s, y - 60 * s)
    c.curve_to(x - 200 * s + wave * s, y - 200 * s, x - 160 * s, y - 400 * s, x - 85 * s, y - 640 * s); c.close_path()
    shaded(c, col, x - 230 * s, y - 640 * s, x + 230 * s, y, 0.15, 0.3)


def emblem(c, x, y, s):
    c.new_path(); c.arc(x, y, 44 * s, 0, 7); shaded(c, (1, 0.82, 0.25), x - 44 * s, y - 44 * s, x + 44 * s, y + 44 * s, 0.3, 0.2)
    c.set_source_rgb(0.92, 0.18, 0.22); c.move_to(x, y - 30 * s)
    for k in range(1, 10):
        r = 30 * s if k % 2 == 0 else 13 * s; a = -math.pi / 2 + k * math.pi / 5
        c.line_to(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path(); c.fill()


def hero(c, x, y, s, t, cape_on=True, fly=0.0, **kw):
    """Super Sid: cape behind, gold star badge on the chest."""
    if cape_on: cape(c, x, y, s, t, fly=fly)
    person(c, x, y, s, "sid", t=t, **kw)
    if cape_on: emblem(c, x, y - s * 1.08 * 470, s)


def poster(c, x, y, burn=0.0, t=0.0):
    c.new_path(); rrect(c, x - 140, y - 190, 280, 380, 10); shaded(c, (0.25, 0.35, 0.80), x - 140, y - 190, x + 140, y + 190, 0.15, 0.2)
    c.set_source_rgb(1, 1, 1)
    for i in range(12):
        c.arc(x - 120 + (i * 53) % 240, y - 170 + (i * 89) % 340, 4, 0, 7); c.fill()
    c.new_path(); c.move_to(x, y - 120); c.curve_to(x + 45, y - 70, x + 45, y + 40, x + 35, y + 80); c.line_to(x - 35, y + 80)
    c.curve_to(x - 45, y + 40, x - 45, y - 70, x, y - 120); shaded(c, (0.95, 0.95, 1), x - 45, y - 120, x + 45, y + 80)
    c.set_source_rgb(1, 0.55, 0.2); c.move_to(x - 25, y + 80); c.line_to(x, y + 150); c.line_to(x + 25, y + 80); c.fill()
    text(c, "SPACE", x, y + 165, 40, (1, 0.85, 0.3), 1)
    if burn > 0:
        c.set_source_rgba(0.12, 0.08, 0.06, burn); c.arc(x, y - 20, 60, 0, 7); c.fill()
        c.set_source_rgba(1, 0.5, 0.15, burn * 0.8); c.set_line_width(8); c.arc(x, y - 20, 64, 0, 7); c.stroke()
        for i in range(6):
            k = (t * 0.5 + i * 0.17) % 1
            c.set_source_rgba(0.6, 0.6, 0.65, burn * 0.6 * (1 - k)); c.arc(x + 20 * math.sin(t + i), y - 80 - 300 * k, 30 + 40 * k, 0, 7); c.fill()


def sid_room(c, t, burn=0.0):
    bedroom(c, t, box=False)
    poster(c, 790, 520, burn, t)


def lasers(c, x, y, s, tx, ty, k, t):
    """Beams from Sid's eyes (feet at x, y, scale s) to (tx, ty)."""
    if k <= 0: return
    ey = y - s * 1.08 * 735
    for side in (-1, 1):
        ex = x + side * 40 * s
        for w, a in ((40, 0.25), (18, 0.6), (6, 1)):
            c.set_source_rgba(1, 0.2 + 0.6 * (w == 6), 0.2 + 0.6 * (w == 6), a * k); c.set_line_width(w * s)
            c.move_to(ex, ey); c.line_to(tx + side * 12, ty); c.stroke()
    glow(c, tx, ty, 160, (1, 0.4, 0.2), 0.7 * k)


def bus(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.new_path(); rrect(c, -330, -300, 660, 260, 40); shaded(c, (1, 0.80, 0.15), -330, -300, 330, -40, 0.15, 0.2)
    for i in range(5):
        c.set_source_rgb(0.75, 0.9, 1); rrect(c, -290 + i * 115, -270, 90, 90, 12); c.fill()
    c.set_source_rgb(0.15, 0.15, 0.2); rrect(c, -330, -110, 660, 22, 6); c.fill()
    text(c, "SCHOOL BUS", 0, -150, 40, (0.2, 0.15, 0.1), 1)
    for wx in (-200, 200):
        c.set_source_rgb(0.12, 0.12, 0.15); c.arc(wx, -40, 52, 0, 7); c.fill(); c.set_source_rgb(0.7, 0.7, 0.75); c.arc(wx, -40, 20, 0, 7); c.fill()
    c.restore()


def speed_lines(c, t, y0, y1, a=0.5, dirn=-1):
    for i in range(14):
        y = y0 + (i * 97) % (y1 - y0); x = (i * 211 + dirn * t * 1600) % 1400 - 200
        c.set_source_rgba(1, 1, 1, a); c.set_line_width(6); c.move_to(x, y); c.line_to(x + 180, y); c.stroke()


def kite_on_tower(c, t, a=1.0):
    """Kite stuck at the very top of the clock tower (clock_town / tower at W/2, base 1320, scale 0.95)."""
    c.save(); c.translate(W / 2 + 60, 1320 - 0.95 * 1250); c.rotate(0.4 + 0.08 * math.sin(t * 3))
    item(c, "kite", 0, 120, 1.4, 0); c.restore()


def sky_fly(c, t, speed=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.30, 0.62, 1.0); g.add_color_stop_rgb(1, 0.78, 0.92, 1.0)
    c.set_source(g); c.paint()
    for i in range(7):
        y = (i * 311 + t * 900 * speed) % 2400 - 300; x = (i * 173) % 1100 - 80
        cloud(c, x, y, 1.2 + 0.3 * (i % 3))
    for i in range(5):  # birds
        x = (i * 223 + 300) % W; y = (i * 413 + t * 600 * speed) % 2200 - 150; f = math.sin(t * 12 + i) * 18
        c.set_source_rgb(0.2, 0.2, 0.3); c.set_line_width(6)
        c.move_to(x - 30, y + f); c.curve_to(x - 15, y - 10, x - 5, y - 10, x, y); c.curve_to(x + 5, y - 10, x + 15, y - 10, x + 30, y + f); c.stroke()


def flashes(c, t, n=8, a=1.0):
    for i in range(n):
        k = (t * 1.3 + i * 0.37) % 1.0
        if k < 0.18:
            x = (i * 257) % W; y = 1350 + (i * 131) % 350
            glow(c, x, y, 120, (1, 1, 1), a * (1 - k / 0.18)); star(c, x, y, 50, a * (1 - k / 0.18))


def sid_in_bed(c, x, y, s, t, **kw):
    person(c, x, y, s, "sid_sleepy", t=t, **kw)
    c.new_path(); rrect(c, x - 400 * s, y - 300 * s, 800 * s, 440 * s, 50 * s)
    shaded(c, (0.45, 0.62, 0.95), x - 400 * s, y - 300 * s, x + 400 * s, y + 140 * s, 0.15, 0.2)
    c.set_source_rgba(1, 1, 1, 0.35)
    for i in range(6):
        c.arc(x - 300 * s + i * 120 * s, y - 180 * s, 16 * s, 0, 7); c.fill()


def bed_room(c, t, burn=0.0):
    """Sid's room with his bed in the middle of the frame (for wake-up shots)."""
    sid_room(c, t, burn)
    c.new_path(); rrect(c, 120, 1330, 840, 380, 40); shaded(c, (0.62, 0.42, 0.30), 120, 1330, 960, 1710)
    c.new_path(); rrect(c, 360, 1140, 360, 150, 60); shaded(c, (1, 1, 1), 360, 1140, 720, 1290, 0.05, 0.1)


def zzz(c, x, y, t, a=1.0):
    for i in range(3):
        k = (t * 0.5 + i / 3) % 1
        text(c, "Z", x + 60 * k + 30 * i, y - 160 * k, 50 + 30 * i, (0.4, 0.5, 0.95), a * math.sin(math.pi * k), stroke=6)
