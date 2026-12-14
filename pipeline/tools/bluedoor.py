"""The Blue Door art kit: town, blue door, lost room, items, music box, Lumo, Mom of light, night town, bedroom,
plus a synthesized SFX library. Episodes: from bluedoor import *"""
import sys, math
import numpy as np
sys.path.insert(0, "/home/claude/tools")
import shortkit
from hd2d import *

shortkit.CAPTION.update({"words": 1, "y": 1560, "size": 128})
shortkit.FADE_COL = (1.0, 0.97, 0.90)
shortkit.BRAND_STROKE = 8

SKY = ((0.36, 0.68, 1.0), (0.82, 0.94, 1.0))
BLUE = (0.16, 0.44, 0.96)
GOLD = (1.0, 0.80, 0.35)


def star(c, x, y, r, a, col=(1, 1, 1)):
    c.set_source_rgba(*col, a)
    c.move_to(x, y - r); c.curve_to(x, y, x, y, x + r, y); c.curve_to(x, y, x, y, x, y + r)
    c.curve_to(x, y, x, y, x - r, y); c.curve_to(x, y, x, y, x, y - r); c.fill()


def sparkles(c, t, n=26, box=(0, 0, W, H), col=(1, 1, 1), size=18, a=0.9):
    x0, y0, x1, y1 = box
    for i in range(n):
        k = (t * 0.6 + i * 0.37) % 1.0
        tw = math.sin(k * math.pi)
        x = x0 + ((i * 197.3) % 1000) / 1000 * (x1 - x0)
        y = y0 + ((i * 331.9) % 1000) / 1000 * (y1 - y0) - 40 * k
        star(c, x, y, size * (0.5 + 0.5 * tw) * (0.6 + 0.4 * (i % 3) / 2), a * tw, col)


def arch(c, w=150, h=480, r=None):
    r = r or w
    c.new_path(); c.move_to(-w, 0); c.line_to(-w, -h + r); c.arc(0, -h + r, r, math.pi, 2 * math.pi); c.line_to(w, 0); c.close_path()


def blue_door(c, cx, by, s, t, open_k=0.0, glowa=1.0, inside=False):
    c.save(); c.translate(cx, by); c.scale(s, s)
    glow(c, 0, -240, 460, (0.45, 0.75, 1.0), 0.35 * glowa * (0.85 + 0.15 * math.sin(t * 3)))
    arch(c, 180, 520, 180); shaded(c, (0.80, 0.72, 0.62), -180, -520, 180, 0, 0.12, 0.2)  # stone frame
    arch(c, 150, 480)
    if inside:  # looking out at daylight
        g = cairo.LinearGradient(0, -480, 0, 0); g.add_color_stop_rgb(0, 0.55, 0.80, 1.0); g.add_color_stop_rgb(1, 0.95, 0.98, 1.0)
    else:
        g = cairo.RadialGradient(0, -220, 20, 0, -220, 420); g.add_color_stop_rgb(0, 1, 0.98, 0.85); g.add_color_stop_rgb(1, 1, 0.70, 0.28)
    c.set_source(g); c.fill()
    # door panel hinged on the left, swings open by squashing towards the hinge
    sq = 1 - 0.88 * open_k
    c.save(); c.translate(-150, 0); c.scale(sq, 1); c.translate(150, 0)
    arch(c, 150, 480); shaded(c, mix(BLUE, (0.05, 0.12, 0.35), 0.35 * open_k), -150, -480, 150, 0, 0.22, 0.25)
    c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(8)
    rrect(c, -110, -400, 95, 170, 20); c.stroke(); rrect(c, 15, -400, 95, 170, 20); c.stroke()
    rrect(c, -110, -200, 95, 160, 20); c.stroke(); rrect(c, 15, -200, 95, 160, 20); c.stroke()
    c.new_path(); c.arc(105, -230, 18, 0, 2 * math.pi); shaded(c, GOLD, 87, -248, 123, -212, 0.3, 0.3)
    c.restore()
    if open_k > 0 and not inside:  # light rays
        for i in range(11):
            ang = -math.pi / 2 + (i - 5) * 0.2 + 0.03 * math.sin(t * 2 + i)
            c.set_source_rgba(1, 0.92, 0.6, 0.22 * open_k)
            c.move_to(0, -240); c.line_to(1800 * math.cos(ang - 0.05), -240 + 1800 * math.sin(ang - 0.05))
            c.line_to(1800 * math.cos(ang + 0.05), -240 + 1800 * math.sin(ang + 0.05)); c.close_path(); c.fill()
        for i in range(11):
            ang = math.pi / 2 + (i - 5) * 0.25
            c.set_source_rgba(1, 0.92, 0.6, 0.16 * open_k)
            c.move_to(0, -240); c.line_to(1500 * math.cos(ang - 0.06), -240 + 1500 * math.sin(ang - 0.06))
            c.line_to(1500 * math.cos(ang + 0.06), -240 + 1500 * math.sin(ang + 0.06)); c.close_path(); c.fill()
    for i in range(10):  # twinkles around the frame
        a = math.pi + i * math.pi / 9
        k = (t * 0.8 + i * 0.31) % 1
        star(c, 205 * math.cos(a), -340 + 205 * math.sin(a), 22 * math.sin(k * math.pi), 0.9 * glowa * math.sin(k * math.pi), (0.75, 0.92, 1))
    c.restore()


def cloud(c, x, y, s):
    c.set_source_rgba(1, 1, 1, 0.95)
    for dx, dy, r in ((0, 0, 60), (60, -25, 70), (125, 0, 55), (60, 15, 60)):
        c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.fill()


def town(c, t, door_open=0.0, glowa=1.0):
    sky(c, *SKY, h=1320)
    glow(c, 860, 260, 380, (1, 0.95, 0.6), 0.55); c.set_source_rgb(1, 0.97, 0.75); c.arc(860, 260, 70, 0, 2 * math.pi); c.fill()
    for i, (x, y, s) in enumerate(((120, 330, 1.0), (520, 220, 0.8), (980, 480, 0.9), (-200, 560, 0.7))):
        cloud(c, (x + t * (14 + 4 * i)) % 1500 - 250, y, s)
    cols = [(1.0, 0.72, 0.72), (0.66, 0.90, 0.78), (1.0, 0.84, 0.60), (0.80, 0.74, 0.98), (0.62, 0.84, 1.0)]
    for i in range(8):  # pastel houses behind the wall
        x = -120 + i * 175; h = 330 + (i * 61) % 140; col = cols[i % 5]
        c.new_path(); c.rectangle(x, 1320 - h, 160, h); shaded(c, col, x, 1320 - h, x + 160, 1320, 0.15, 0.15)
        c.new_path(); c.move_to(x - 15, 1320 - h); c.line_to(x + 80, 1320 - h - 90); c.line_to(x + 175, 1320 - h); c.close_path()
        shaded(c, (0.92, 0.42, 0.35) if i % 2 else (0.45, 0.55, 0.85), x - 15, 1320 - h - 90, x + 175, 1320 - h)
        for wy in (1320 - h + 60, 1320 - h + 170):
            c.set_source_rgb(1, 0.98, 0.88); rrect(c, x + 30, wy, 40, 55, 8); c.fill(); rrect(c, x + 92, wy, 40, 55, 8); c.fill()
    # old stone wall that holds the door
    c.new_path(); c.rectangle(160, 650, 760, 680); shaded(c, (0.90, 0.82, 0.70), 160, 650, 920, 1330, 0.12, 0.18)
    c.set_source_rgba(0.6, 0.5, 0.4, 0.35); c.set_line_width(4)
    for r in range(12):
        y = 650 + r * 57; c.move_to(160, y); c.line_to(920, y); c.stroke()
        for k in range(8):
            x = 160 + k * 100 + (50 if r % 2 else 0); c.move_to(x, y); c.line_to(x, y + 57); c.stroke()
    for i in range(16):  # ivy
        x = 170 + (i * 47) % 740 if i < 8 else (175 if i < 12 else 905); y = 660 + (i * 83) % 300
        c.set_source_rgb(0.25 + 0.1 * (i % 2), 0.70, 0.35); c.save(); c.translate(x, y); c.rotate(i); c.scale(1, 0.6)
        c.arc(0, 0, 26, 0, 2 * math.pi); c.restore(); c.fill()
    # ground
    g = cairo.LinearGradient(0, 1320, 0, H); g.add_color_stop_rgb(0, 0.96, 0.86, 0.70); g.add_color_stop_rgb(1, 0.88, 0.72, 0.55)
    c.set_source(g); c.rectangle(-300, 1320, W + 600, H); c.fill()
    for i in range(40):
        x = (i * 137) % 1300 - 100; y = 1360 + (i * 71) % 560
        c.set_source_rgba(1, 1, 1, 0.25); c.save(); c.translate(x, y); c.scale(1, 0.45); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore(); c.fill()
    for i in range(12):  # flowers along the wall
        x = 180 + i * 66; y = 1335 + 6 * math.sin(i)
        c.set_source_rgb(0.3, 0.7, 0.3); c.set_line_width(5); c.move_to(x, y + 10); c.line_to(x, y - 18); c.stroke()
        c.set_source_rgb(*[(1, 0.4, 0.55), (1, 0.85, 0.2), (0.6, 0.5, 1)][i % 3]); c.arc(x, y - 22, 11, 0, 2 * math.pi); c.fill()
    blue_door(c, W / 2, 1320, 1.0, t, door_open, glowa)


# ---------------- lost room ----------------
ITEMS = ["ball", "teddy", "umbrella", "clock", "kite", "car", "book", "keys", "shoe", "teddy", "ball", "glasses"]


def item(c, kind, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    bob = 4 * math.sin(t * 2 + x)
    c.translate(0, bob)
    if kind == "ball":
        c.new_path(); c.arc(0, -34, 34, 0, 2 * math.pi); shaded(c, (0.92, 0.22, 0.2), -34, -68, 34, 0)
        c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3); c.arc(-10, -34, 30, -0.9, 0.9); c.stroke()
    elif kind == "teddy":
        col = (0.78, 0.52, 0.30)
        for ex in (-28, 28):
            c.new_path(); c.arc(ex, -118, 16, 0, 2 * math.pi); shaded(c, col, ex - 16, -134, ex + 16, -102)
        c.new_path(); c.arc(0, -40, 40, 0, 2 * math.pi); shaded(c, col, -40, -80, 40, 0)
        c.new_path(); c.arc(0, -98, 34, 0, 2 * math.pi); shaded(c, col, -34, -132, 34, -64)
        c.set_source_rgb(0.1, 0.06, 0.04); c.arc(-12, -102, 5, 0, 7); c.fill(); c.arc(12, -102, 5, 0, 7); c.fill(); c.arc(0, -88, 6, 0, 7); c.fill()
    elif kind == "umbrella":
        for i in range(4):
            c.set_source_rgb(*[(1, 0.4, 0.5), (1, 0.85, 0.3), (0.4, 0.75, 1), (0.5, 0.85, 0.5)][i])
            c.move_to(0, -120); c.arc(0, -70, 70, math.pi + i * math.pi / 4, math.pi + (i + 1) * math.pi / 4); c.close_path(); c.fill()
        c.set_source_rgb(0.3, 0.2, 0.15); c.set_line_width(6); c.move_to(0, -70); c.line_to(0, -5); c.arc_negative(-12, -5, 12, 0, math.pi); c.stroke()
    elif kind == "clock":
        c.new_path(); c.arc(0, -50, 48, 0, 2 * math.pi); shaded(c, (0.98, 0.75, 0.25), -48, -98, 48, -2)
        c.set_source_rgb(1, 0.98, 0.9); c.arc(0, -50, 36, 0, 7); c.fill()
        c.set_source_rgb(0.2, 0.15, 0.1); c.set_line_width(5); c.move_to(0, -50); c.line_to(0, -76); c.stroke()
        c.move_to(0, -50); c.line_to(18 * math.cos(t), -50 + 18 * math.sin(t)); c.stroke()
    elif kind == "kite":
        c.move_to(0, -140); c.line_to(45, -80); c.line_to(0, -10); c.line_to(-45, -80); c.close_path()
        shaded(c, (0.55, 0.45, 1.0), -45, -140, 45, -10)
        c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(3); c.move_to(0, -140); c.line_to(0, -10); c.move_to(-45, -80); c.line_to(45, -80); c.stroke()
    elif kind == "car":
        c.new_path(); rrect(c, -55, -55, 110, 38, 14); shaded(c, (0.2, 0.7, 0.9), -55, -55, 55, -17)
        c.new_path(); rrect(c, -30, -80, 60, 30, 10); shaded(c, (0.2, 0.7, 0.9), -30, -80, 30, -50)
        c.set_source_rgb(0.15, 0.15, 0.18); c.arc(-30, -15, 14, 0, 7); c.fill(); c.arc(30, -15, 14, 0, 7); c.fill()
    elif kind == "book":
        for i, col in enumerate(((0.9, 0.35, 0.35), (0.35, 0.6, 0.9), (0.95, 0.8, 0.3))):
            c.new_path(); rrect(c, -50 + 6 * i, -26 - 26 * i, 100, 24, 5); shaded(c, col, -50, -26 - 26 * i, 50, -2 - 26 * i)
    elif kind == "keys":
        c.set_source_rgb(0.95, 0.78, 0.25); c.set_line_width(7); c.arc(0, -70, 22, 0, 7); c.stroke()
        for a in (-0.4, 0.4):
            c.save(); c.translate(0, -50); c.rotate(a); rrect(c, -6, 0, 12, 50, 4); c.fill(); c.rectangle(0, 34, 14, 8); c.fill(); c.restore()
    elif kind == "shoe":
        c.new_path(); c.move_to(-55, -10); c.curve_to(-55, -60, -20, -70, -5, -55); c.curve_to(10, -35, 50, -40, 60, -20)
        c.line_to(60, -5); c.line_to(-55, -5); c.close_path(); shaded(c, (0.98, 0.5, 0.2), -55, -70, 60, -5)
        c.set_source_rgb(1, 1, 1); c.rectangle(-55, -12, 115, 8); c.fill()
    elif kind == "key":
        c.set_source_rgb(1, 0.82, 0.25); c.set_line_width(12); c.arc(0, -70, 28, 0, 7); c.stroke()
        c.new_path(); rrect(c, -8, -44, 16, 80, 6); shaded(c, (1, 0.82, 0.25), -8, -44, 8, 36, 0.3, 0.3)
        c.rectangle(8, 10, 24, 10); c.fill(); c.rectangle(8, 26, 16, 10); c.fill()
    elif kind == "sock":
        c.new_path(); c.move_to(-20, -110); c.line_to(20, -110); c.line_to(20, -30); c.curve_to(20, -5, 60, -10, 60, -25)
        c.curve_to(65, 5, 40, 10, 10, 8); c.curve_to(-20, 8, -20, -10, -20, -30); c.close_path()
        shaded(c, (0.3, 0.75, 0.6), -20, -110, 60, 10)
        c.set_source_rgb(1, 1, 1); c.rectangle(-20, -100, 40, 10); c.fill(); c.rectangle(-20, -80, 40, 10); c.fill()
    elif kind == "glasses":
        c.set_source_rgb(0.15, 0.12, 0.1); c.set_line_width(6)
        c.arc(-28, -30, 22, 0, 7); c.stroke(); c.arc(28, -30, 22, 0, 7); c.stroke(); c.move_to(-6, -32); c.line_to(6, -32); c.stroke()
    c.restore()


def lost_room(c, t, dim=0.0, pan=0.0, shelf_a=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 1.0, 0.94, 0.78); g.add_color_stop_rgb(1, 0.99, 0.80, 0.52)
    c.set_source(g); c.paint()
    for i in range(7):  # soft light shafts from a high window
        c.set_source_rgba(1, 1, 0.9, 0.18 + 0.05 * math.sin(t + i))
        x = -200 + i * 220 + 30 * math.sin(t * 0.4)
        c.move_to(x, -50); c.line_to(x + 120, -50); c.line_to(x + 520, 1400); c.line_to(x + 300, 1400); c.close_path(); c.fill()
    c.push_group(); c.save(); c.translate(-pan, 0)
    for row, y in enumerate((430, 720, 1010)):
        c.new_path(); c.rectangle(-400, y, 2100, 26); shaded(c, (0.74, 0.50, 0.30), -400, y, 1700, y + 26, 0.2, 0.2)
        c.set_source_rgba(0.4, 0.25, 0.12, 0.25); c.rectangle(-400, y + 26, 2100, 12); c.fill()
        for i in range(13):
            k = ITEMS[(i * 5 + row * 3) % len(ITEMS)]
            item(c, k, -320 + i * 160 + (row % 2) * 70, y, 1.0, t + row)
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(shelf_a)
    g = cairo.LinearGradient(0, 1300, 0, H); g.add_color_stop_rgb(0, 0.90, 0.64, 0.40); g.add_color_stop_rgb(1, 0.76, 0.50, 0.30)
    c.set_source(g); c.rectangle(-300, 1300, W + 600, H); c.fill()
    c.set_source_rgba(0.92, 0.35, 0.40, 0.85); c.save(); c.translate(W / 2, 1640); c.scale(1, 0.28); c.arc(0, 0, 520, 0, 7); c.restore(); c.fill()
    c.set_source_rgba(1, 0.85, 0.4, 0.8); c.set_line_width(10); c.save(); c.translate(W / 2, 1640); c.scale(1, 0.28); c.arc(0, 0, 470, 0, 7); c.restore(); c.stroke()
    dust(c, t, 45, (1, 0.95, 0.7), 0.6)
    if dim > 0:
        c.set_source_rgba(0.16, 0.12, 0.38, dim); c.paint()


def music_box(c, x, y, s, t, lid=1.0, notes=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    glow(c, 0, -90, 260, (1, 0.85, 0.5), 0.5)
    if lid > 0:  # open lid stands up behind the box: inner face with a little mirror
        lh = 150 * lid
        c.new_path(); c.move_to(-110, -90); c.line_to(-100, -90 - lh); c.line_to(100, -90 - lh); c.line_to(110, -90); c.close_path()
        shaded(c, (0.80, 0.45, 0.32), -110, -90 - lh, 110, -90, 0.15, 0.2)
        c.set_source_rgba(0.85, 0.95, 1, 0.85); c.save(); c.translate(0, -90 - lh / 2); c.scale(1, lh / 150); c.scale(1.6, 1); c.arc(0, 0, 40, 0, 7); c.restore(); c.fill()
        c.set_source_rgb(1, 0.82, 0.35); c.set_line_width(5); c.move_to(-100, -90 - lh); c.line_to(100, -90 - lh); c.stroke()
    else:
        c.new_path(); rrect(c, -116, -104, 232, 24, 10); shaded(c, (0.76, 0.40, 0.28), -116, -104, 116, -80)
    c.new_path(); rrect(c, -110, -90, 220, 90, 14); shaded(c, (0.72, 0.36, 0.26), -110, -90, 110, 0)
    c.set_source_rgb(1, 0.82, 0.35); c.set_line_width(6); rrect(c, -100, -80, 200, 70, 10); c.stroke()
    c.set_source_rgb(1, 0.82, 0.35); c.arc(0, -45, 12, 0, 7); c.fill()
    # tiny spinning dancer
    sp = math.cos(t * 3)
    c.save(); c.translate(0, -95); c.scale(0.3 + 0.7 * abs(sp), 1)
    c.set_source_rgb(1, 0.6, 0.75); c.move_to(0, -40); c.line_to(28, 0); c.line_to(-28, 0); c.close_path(); c.fill()
    c.set_source_rgb(0.98, 0.82, 0.68); c.arc(0, -52, 12, 0, 7); c.fill()
    c.restore()
    if notes:
        for i in range(5):
            k = (t * 0.4 + i * 0.2) % 1
            nx, ny = -60 + 40 * i + 30 * math.sin(k * 6 + i), -140 - 260 * k
            c.set_source_rgba(0.95, 0.45, 0.25, math.sin(k * math.pi))
            c.save(); c.translate(nx, ny); c.scale(1.2, 0.9); c.arc(0, 0, 10, 0, 7); c.restore(); c.fill()
            c.set_line_width(4); c.move_to(nx + 11, ny); c.line_to(nx + 11, ny - 38); c.stroke()
    c.restore()


def haze(c, a=0.18):  # lifts the background behind a close-up
    c.set_source_rgba(1, 0.97, 0.92, a); c.paint()


def eyes(c, x, y, s, a, t):
    blink = 1.0 if (t % 2.6) > 0.15 else 0.1
    for side in (-1, 1):
        glow(c, x + side * 70 * s, y, 150 * s, (1, 0.85, 0.4), 0.5 * a)
        c.save(); c.translate(x + side * 70 * s, y); c.scale(1, blink)
        c.set_source_rgba(1, 0.95, 0.65, a); c.save(); c.scale(1.3, 1); c.arc(0, 0, 26 * s, 0, 7); c.restore(); c.fill()
        c.restore()




def town_night(c, t, glowa=1.0, door=True):
    """Vibrant evening: indigo-violet sky, moon, stars, warm lit windows (still bright, never murky)."""
    sky(c, (0.20, 0.22, 0.58), (0.62, 0.48, 0.85), h=1320)
    for i in range(60):
        x = (i * 173.3) % W; y = (i * 97.1) % 1000; tw = 0.5 + 0.5 * math.sin(t * 2 + i)
        star(c, x, y, 6 + (i % 3) * 3, 0.8 * tw, (1, 1, 0.9))
    glow(c, 820, 300, 300, (1, 0.97, 0.8), 0.45); c.set_source_rgb(1, 0.98, 0.86); c.arc(820, 300, 80, 0, 7); c.fill()
    cols = [(1.0, 0.72, 0.72), (0.66, 0.90, 0.78), (1.0, 0.84, 0.60), (0.80, 0.74, 0.98), (0.62, 0.84, 1.0)]
    for i in range(8):
        x = -120 + i * 175; h = 330 + (i * 61) % 140; col = dk(cols[i % 5], 0.3)
        c.new_path(); c.rectangle(x, 1320 - h, 160, h); shaded(c, col, x, 1320 - h, x + 160, 1320, 0.1, 0.15)
        c.new_path(); c.move_to(x - 15, 1320 - h); c.line_to(x + 80, 1320 - h - 90); c.line_to(x + 175, 1320 - h); c.close_path()
        shaded(c, dk((0.92, 0.42, 0.35) if i % 2 else (0.45, 0.55, 0.85), 0.25), x - 15, 1320 - h - 90, x + 175, 1320 - h)
        for wy in (1320 - h + 60, 1320 - h + 170):
            for wx in (30, 92):
                glow(c, x + wx + 20, wy + 27, 60, (1, 0.8, 0.4), 0.35)
                c.set_source_rgb(1, 0.86, 0.5); rrect(c, x + wx, wy, 40, 55, 8); c.fill()
    g = cairo.LinearGradient(0, 1320, 0, H); g.add_color_stop_rgb(0, 0.55, 0.48, 0.68); g.add_color_stop_rgb(1, 0.38, 0.32, 0.52)
    c.set_source(g); c.rectangle(-300, 1320, W + 600, H); c.fill()


def lumo(c, x, y, s, t, emotion="happy", talk=0.0, a=1.0):
    """Lumo, the keeper of lost things: a teacup-sized lantern spirit with a flame tuft and big eyes."""
    c.save(); c.translate(x, y + 18 * math.sin(t * 2.4)); c.scale(s, s)
    c.push_group()
    col = {"happy": (1, 0.82, 0.35), "scared": (1, 0.75, 0.45), "sad": (0.75, 0.82, 1.0), "soft": (1, 0.88, 0.6)}.get(emotion, (1, 0.82, 0.35))
    glow(c, 0, 0, 260, col, 0.55)
    for side in (-1, 1):  # tiny arms
        c.set_source_rgb(*dk(col, 0.15)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        wv = 0.4 * math.sin(t * 5 + side) if emotion == "happy" else (-0.6 if emotion == "scared" else 0.3)
        c.move_to(side * 78, 10); c.line_to(side * (110 + 10 * wv), 30 - 40 * wv); c.stroke()
    # flame tuft
    fl = 1 + 0.08 * math.sin(t * 9)
    c.new_path(); c.move_to(-34, -70); c.curve_to(-40, -120 * fl, -5, -130 * fl, 0, -165 * fl); c.curve_to(15, -130 * fl, 45, -115 * fl, 34, -70); c.close_path()
    g = cairo.LinearGradient(0, -165, 0, -70); g.add_color_stop_rgb(0, 1, 0.55, 0.25); g.add_color_stop_rgb(1, 1, 0.85, 0.4)
    c.set_source(g); c.fill()
    # body
    c.new_path(); c.save(); c.scale(1, 0.92); c.arc(0, 0, 90, 0, 7); c.restore()
    g = cairo.RadialGradient(-25, -30, 8, 0, 0, 100); g.add_color_stop_rgb(0, 1, 1, 0.92); g.add_color_stop_rgb(0.6, *lit(col, 0.3)); g.add_color_stop_rgb(1, *col)
    c.set_source(g); c.fill()
    # eyes
    blink = 1.0 if (t % 3.1) > 0.12 else 0.1
    big = 1.25 if emotion == "scared" else 1.0
    for side in (-1, 1):
        c.save(); c.translate(side * 32, -8); c.scale(1, blink)
        c.set_source_rgb(0.18, 0.10, 0.05); c.save(); c.scale(0.85, 1); c.arc(0, 0, 22 * big, 0, 7); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(6, -8, 7, 0, 7); c.fill(); c.arc(-5, 6, 3.5, 0, 7); c.fill()
        c.restore()
        if emotion == "sad":
            c.set_source_rgb(0.3, 0.2, 0.1); c.set_line_width(5); c.move_to(side * 18, -42); c.line_to(side * 46, -34); c.stroke()
    c.set_source_rgba(1, 0.5, 0.45, 0.5); c.arc(-56, 22, 12, 0, 7); c.fill(); c.arc(56, 22, 12, 0, 7); c.fill()
    c.set_source_rgb(0.45, 0.12, 0.10)
    if talk > 0.12 or emotion == "scared":
        mo = max(talk, 0.5 if emotion == "scared" else 0)
        c.save(); c.translate(0, 34); c.scale(1, 0.25 + 0.8 * mo); c.arc(0, 0, 13, 0, 7); c.restore(); c.fill()
    else:
        c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if emotion == "sad": c.arc(0, 50, 12, 1.2 * math.pi, 1.8 * math.pi)
        else: c.arc(0, 26, 14, 0.15 * math.pi, 0.85 * math.pi)
        c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def light_person(c, x, y, s, kind, a, t, **kw):
    """A character drawn as warm light (memories, Mom's farewell)."""
    c.push_group()
    person(c, x, y, s, kind, t=t, **kw)
    c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(1, 0.86, 0.55, 0.3); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint_with_alpha(a)
    glow(c, x, y - 450 * s, 520 * s, (1, 0.85, 0.5), 0.3 * a)


def sepia(c, a=0.35):
    c.set_source_rgba(1, 0.80, 0.50, a); c.paint()


def bedroom(c, t, door_k=0.0, box=True):
    g = cairo.LinearGradient(0, 0, 0, 1350); g.add_color_stop_rgb(0, 0.82, 0.88, 1.0); g.add_color_stop_rgb(1, 0.70, 0.78, 0.98)
    c.set_source(g); c.rectangle(0, 0, W, 1350); c.fill()
    for i in range(9):  # wallpaper dots
        for j in range(12):
            c.set_source_rgba(1, 1, 1, 0.35); c.arc(60 + i * 120 + (j % 2) * 60, 60 + j * 110, 8, 0, 7); c.fill()
    # window with night sky
    c.new_path(); rrect(c, 90, 330, 420, 520, 30); shaded(c, (0.98, 0.95, 0.9), 90, 330, 510, 850, 0.1, 0.1)
    g = cairo.LinearGradient(0, 360, 0, 820); g.add_color_stop_rgb(0, 0.22, 0.25, 0.62); g.add_color_stop_rgb(1, 0.58, 0.45, 0.82)
    c.set_source(g); rrect(c, 118, 358, 364, 464, 18); c.fill()
    c.set_source_rgb(1, 0.98, 0.85); c.arc(380, 450, 45, 0, 7); c.fill()
    for i in range(10):
        star(c, 140 + (i * 67) % 320, 380 + (i * 53) % 400, 9, 0.5 + 0.5 * math.sin(t * 2 + i), (1, 1, 0.9))
    c.set_source_rgb(0.98, 0.95, 0.9); c.rectangle(296, 358, 8, 464); c.fill(); c.rectangle(118, 586, 364, 8); c.fill()
    c.new_path(); c.rectangle(70, 850, 460, 36); shaded(c, (0.92, 0.78, 0.62), 70, 850, 530, 886)  # sill
    if box:
        music_box(c, 300, 852, 0.9, t, lid=1.0, notes=True)
    # little blue door on the wall
    if door_k > 0:
        c.push_group(); blue_door(c, 800, 1180, 0.42, t, 0.0, 1.2); c.pop_group_to_source(); c.paint_with_alpha(door_k)
    # bed + floor
    g = cairo.LinearGradient(0, 1350, 0, H); g.add_color_stop_rgb(0, 0.92, 0.72, 0.52); g.add_color_stop_rgb(1, 0.80, 0.58, 0.40)
    c.set_source(g); c.rectangle(0, 1350, W, H); c.fill()
    c.new_path(); rrect(c, -80, 1250, 520, 260, 40); shaded(c, (1.0, 0.62, 0.70), -80, 1250, 440, 1510)
    c.new_path(); rrect(c, -60, 1200, 200, 90, 40); shaded(c, (1, 1, 1), -60, 1200, 140, 1290, 0.05, 0.12)


def eyes_glow_room(c, t, dim, eyes_a):
    lost_room(c, t, dim=dim); eyes(c, W / 2, 720, 1.0, eyes_a, t)


# ---------------- sound effects (original, synthesized) ----------------
_RNG = np.random.default_rng(7)


def fx_chime(sr, dur=1.6, base=1318.5):
    tt = np.arange(int(dur * sr)) / sr; x = np.zeros_like(tt)
    for k, f in enumerate((base, base * 1.26, base * 1.5, base * 2)):
        x += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3) * (tt > k * 0.07)
    return x / 4


def fx_creak(sr, dur=1.0):
    tt = np.arange(int(dur * sr)) / sr
    f = 140 + 60 * np.sin(2 * np.pi * 1.3 * tt)
    saw = 2 * ((np.cumsum(f) / sr) % 1) - 1
    return saw * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * tt)) * np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.2) * 0.4


def fx_whoosh(sr, dur=1.2):
    x = _RNG.standard_normal(int(dur * sr)); tt = np.arange(len(x)) / sr
    x = np.convolve(x, np.ones(40) / 40, "same")
    return x * np.sin(np.pi * tt / dur) ** 2 * 3


def fx_thud(sr):
    tt = np.arange(int(0.6 * sr)) / sr
    return (np.sin(2 * np.pi * (90 * np.exp(-tt * 6) + 40) * tt) + 0.3 * _RNG.standard_normal(len(tt)) * np.exp(-tt * 30)) * np.exp(-tt * 7)


def fx_drone(sr, dur):
    tt = np.arange(int(dur * sr)) / sr
    return (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)) * np.minimum(1, tt / 1.5) * np.minimum(1, (dur - tt) / 0.5) * 0.5


def fx_boing(sr):
    tt = np.arange(int(0.45 * sr)) / sr
    return np.sin(2 * np.pi * (300 + 500 * tt + 80 * np.sin(2 * np.pi * 14 * tt)) * tt) * np.exp(-tt * 6)


def fx_rise(sr, dur=1.5):
    tt = np.arange(int(dur * sr)) / sr
    f = 400 * 2 ** (2 * tt / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.2) * np.minimum(1, (dur - tt) / 0.3) * 0.5


FX = {"chime": fx_chime, "creak": fx_creak, "whoosh": fx_whoosh, "thud": fx_thud, "drone": fx_drone, "boing": fx_boing, "rise": fx_rise}


def episode(folder, scenes, events=(), duck=None, mood="magic"):
    """events: (scene, seconds after its line starts, fx name, gain, kwargs). duck: (from_scene, to_scene, level) music dips."""
    def sfx(sr, n, tm):
        out = np.zeros(n); L = {ln["scene"]: ln for ln in tm["lines"]}
        for sc, off, name, g, kw in events:
            if name == "drone" and "dur" not in kw: kw = dict(kw, dur=4.0)
            x = FX[name](sr, **kw); i = int((L[sc]["start"] + off) * sr)
            if 0 <= i < n:
                j = min(n, i + len(x)); out[i:j] += g * x[:j - i]
        return out

    def gain(sr, n, tm):
        L = {ln["scene"]: ln for ln in tm["lines"]}; tt = np.arange(n) / sr; g = np.ones(n)
        for a, b, lv in (duck or []):
            ta, tb = L[a]["start"], L[b]["start"]
            g *= 1 - (1 - lv) * np.clip((tt - ta) / 0.8, 0, 1) * (1 - np.clip((tt - tb) / 0.8, 0, 1))
        return g
    run(folder, scenes, mood=mood, extra_sfx=sfx, music_gain=gain)
