"""The Blue Door, Part 1: bright HD 2D story Short (quality-upgrade test).
usage: python3 scenes.py <folder> render | snap t1 t2 ..."""
import sys, math
import numpy as np
sys.path.insert(0, "/home/claude/tools")
import shortkit
from hd2d import *

shortkit.CAPTION.update({"words": 1, "y": 1560, "size": 128})
shortkit.FADE_COL = (1.0, 0.97, 0.90)
shortkit.BRAND_STROKE = 8  # soft cream flash between scenes, not dark navy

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
    elif kind == "glasses":
        c.set_source_rgb(0.15, 0.12, 0.1); c.set_line_width(6)
        c.arc(-28, -30, 22, 0, 7); c.stroke(); c.arc(28, -30, 22, 0, 7); c.stroke(); c.move_to(-6, -32); c.line_to(6, -32); c.stroke()
    c.restore()


def lost_room(c, t, dim=0.0, pan=0.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 1.0, 0.94, 0.78); g.add_color_stop_rgb(1, 0.99, 0.80, 0.52)
    c.set_source(g); c.paint()
    for i in range(7):  # soft light shafts from a high window
        c.set_source_rgba(1, 1, 0.9, 0.18 + 0.05 * math.sin(t + i))
        x = -200 + i * 220 + 30 * math.sin(t * 0.4)
        c.move_to(x, -50); c.line_to(x + 120, -50); c.line_to(x + 520, 1400); c.line_to(x + 300, 1400); c.close_path(); c.fill()
    c.save(); c.translate(-pan, 0)
    for row, y in enumerate((430, 720, 1010)):
        c.new_path(); c.rectangle(-400, y, 2100, 26); shaded(c, (0.74, 0.50, 0.30), -400, y, 1700, y + 26, 0.2, 0.2)
        c.set_source_rgba(0.4, 0.25, 0.12, 0.25); c.rectangle(-400, y + 26, 2100, 12); c.fill()
        for i in range(13):
            k = ITEMS[(i * 5 + row * 3) % len(ITEMS)]
            item(c, k, -320 + i * 160 + (row % 2) * 70, y, 1.0, t + row)
    c.restore()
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


# ---------------- scenes ----------------
def hook(c, p, t, d):
    c.save(); camera(c, 1.55 - 0.25 * ease(p), W / 2, 1060)
    town(c, t, 0, 1.3)
    c.restore(); sparkles(c, t, 18, (250, 500, 830, 1300), (0.8, 0.93, 1), 20)


def intro(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.04 * p)
    town(c, t)
    stop = seg(p, 0.45, 0.6)
    person(c, 120 + 190 * ease(min(1, p / 0.6)), 1720, 0.8, "meera", walk=1.6 * (1 - stop), emotion="smile" if p > 0.5 else "neutral", look=1, blink_seed=0.3)
    c.restore()


def kabir(c, p, t, d):
    c.save(); camera(c, 1.03)
    town(c, t)
    person(c, 300, 1720, 0.8, "meera", emotion="neutral", look=1, blink_seed=0.3)
    wave = 0.75 + 0.25 * math.sin(t * 14)
    run_k = ease(min(1, p / 0.35))
    person(c, 1150 - 330 * run_k, 1730, 0.78, "kabir", walk=2.2 * (1 - run_k), emotion="shock", look=-1, arm_out=wave, arm_l=1.75 - wave,
           talk=mouth("kabir"), blink_seed=0.8)
    c.restore()


def doors(c, p, t, d):
    c.save(); camera(c, 1.25, W / 2, 1000); town(c, t); c.restore(); haze(c, 0.2)
    c.save(); camera(c, 1.0 + 0.04 * p)
    person(c, W / 2 - 30, 2350, 2.0, "meera", emotion="smile", talk=mouth("meera"), look=0.3, blink_seed=0.3)
    c.restore()


def probably(c, p, t, d):
    c.save(); camera(c, 1.25, W / 2, 1000); town(c, t); c.restore(); haze(c, 0.2)
    c.save(); camera(c, 1.04 + 0.12 * ease(seg(p, 0, 0.3)), W / 2, 900)
    person(c, W / 2 - 30, 2350, 2.0, "meera", emotion="neutral", talk=mouth("meera"), look=-1, sweat=seg(p, 0.1, 0.3), blink_seed=0.3)
    c.restore()


def open_(c, p, t, d):
    ok = ease(seg(p, 0.08, 0.55))
    c.save(); camera(c, 1.0 + 0.35 * ease(p), W / 2, 1080)
    town(c, t, ok, 1.2)
    person(c, 420, 1500, 0.5, "meera", emotion="shock" if ok > 0.3 else "neutral", look=1, blink_seed=0.3)
    person(c, 680, 1505, 0.48, "kabir", emotion="shock" if ok > 0.3 else "neutral", look=-1, blink_seed=0.8)
    c.restore()
    fl = seg(p, 0.35, 0.55) * (1 - seg(p, 0.55, 0.95))
    c.set_source_rgba(1, 0.96, 0.82, 0.55 * fl); c.paint()
    sparkles(c, t, 30, (100, 500, 980, 1500), (1, 0.92, 0.6), 24, ok)


def room(c, p, t, d):
    c.save(); camera(c, 1.08 - 0.05 * p)
    lost_room(c, t, pan=-150 + 300 * ease(p))
    person(c, 360, 1800, 0.75, "meera", emotion="shock" if p < 0.4 else "smile", look=0.6, blink_seed=0.3)
    person(c, 730, 1805, 0.73, "kabir", emotion="smile", look=-0.4, arm_out=0.5, blink_seed=0.8)
    c.restore(); sparkles(c, t, 22, (0, 200, W, 1300), (1, 0.95, 0.7), 18)


def ball(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 800); lost_room(c, t); c.restore(); haze(c, 0.15)
    hop = -40 * abs(math.sin(t * 6)) * (1 - seg(p, 0.7, 1))
    x, y, s = W / 2 - 60, 2350 + hop, 2.0
    c.save(); camera(c, 1.0 + 0.03 * p)
    person(c, x, y, s, "kabir", emotion="smile", talk=mouth("kabir"), arm_out=1.0, look=0.4, blink_seed=0.8)
    glow(c, x + 190 * s, y - 560 * s * 0.96, 140, (1, 0.85, 0.5), 0.6)
    item(c, "ball", x + 190 * s, y - 525 * s * 0.96, 1.9, 0)
    c.restore(); sparkles(c, t, 10, (x + 250, y - 1250, x + 520, y - 950), (1, 0.95, 0.6), 22)


def musicbox(c, p, t, d):
    c.save(); camera(c, 1.6 + 0.25 * ease(p), W / 2, 760); lost_room(c, t); c.restore()
    c.set_source_rgba(0.3, 0.15, 0.05, 0.25); c.paint()
    c.save(); camera(c, 1.0 + 0.1 * ease(p), W / 2, 1150)
    c.new_path(); c.rectangle(-100, 1160, W + 200, 40); shaded(c, (0.74, 0.50, 0.30), -100, 1160, W + 100, 1200)
    music_box(c, W / 2, 1160, 2.3, t, lid=ease(seg(p, 0.1, 0.5)))
    c.restore(); sparkles(c, t, 16, (200, 500, 880, 1200), (1, 0.9, 0.6), 22)


def cry(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 800); lost_room(c, t); c.restore(); haze(c, 0.12)
    glow(c, W / 2, 900, 700, (1, 0.8, 0.5), 0.3)
    c.save(); camera(c, 1.0 + 0.06 * p)
    person(c, W / 2 - 20, 2350, 2.0, "meera", emotion="sad", tears=seg(p, 0.0, 0.3), talk=mouth("meera"), blink_seed=0.3)
    music_box(c, W / 2 - 20, 1560, 1.25, t, lid=0.7, notes=True)
    c.restore()


def closing(c, p, t, d):
    ck = ease(seg(p, 0.15, 0.85))
    c.save(); camera(c, 1.05)
    lost_room(c, t, dim=0.18 * ck)
    blue_door(c, W / 2, 1300, 1.0, t, 1 - ck, 0.6, inside=True)
    turn = p > 0.4
    person(c, 330, 1800, 0.8, "meera", emotion="shock" if turn else "smile", look=0.6 if turn else -0.6, blink_seed=0.3)
    person(c, 760, 1805, 0.78, "kabir", emotion="shock" if turn else "smile", look=-0.6 if turn else 0.6, blink_seed=0.8)
    c.restore()


def locked(c, p, t, d):
    shake = 10 * math.sin(t * 40) * (1 - seg(p, 0, 0.4))
    c.save(); c.translate(shake, 0); camera(c, 1.3, W / 2, 900); lost_room(c, t, dim=0.25)
    blue_door(c, W / 2, 1300, 1.0, t, 0, 0.3, inside=True); c.restore()
    c.save(); c.translate(shake, 0)
    wave = 0.85 + 0.15 * math.sin(t * 16)
    person(c, W / 2, 2350, 2.0, "kabir", emotion="shock", talk=mouth("kabir"), arm_out=wave, arm_l=1.85 - wave, blink_seed=0.8)
    c.restore()


def eyes(c, x, y, s, a, t):
    blink = 1.0 if (t % 2.6) > 0.15 else 0.1
    for side in (-1, 1):
        glow(c, x + side * 70 * s, y, 150 * s, (1, 0.85, 0.4), 0.5 * a)
        c.save(); c.translate(x + side * 70 * s, y); c.scale(1, blink)
        c.set_source_rgba(1, 0.95, 0.65, a); c.save(); c.scale(1.3, 1); c.arc(0, 0, 26 * s, 0, 7); c.restore(); c.fill()
        c.restore()


def twist(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.18 * ease(p), W / 2, 760)
    lost_room(c, t, dim=0.52)
    eyes(c, W / 2, 720, 1.0, ease(seg(p, 0.15, 0.5)), t)
    glow(c, W / 2, 1650, 600, (0.6, 0.7, 1), 0.25)
    person(c, 380, 1820, 0.78, "meera", emotion="shock", look=0.4, light=0.8, blink_seed=0.3)
    person(c, 700, 1825, 0.76, "kabir", emotion="shock", look=-0.4, light=0.8, arm_out=0.4, blink_seed=0.8)
    c.restore()


def end(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 760); lost_room(c, t, dim=0.4); eyes(c, W / 2, 720, 1.0, 0.8, t); c.restore()
    end_question(c, p, t, "WHO SAID IT?", sub="Comment your guess below")


def sfx(sr, n, tm):
    """Original synthesized effects, kept under the dialogue."""
    out = np.zeros(n); L = {ln["scene"]: ln for ln in tm["lines"]}
    rng = np.random.default_rng(7)

    def put(x, at, g):
        i = int(at * sr)
        if 0 <= i < n:
            j = min(n, i + len(x)); out[i:j] += g * x[:j - i]

    def chime(dur=1.6, base=1318.5):
        tt = np.arange(int(dur * sr)) / sr; x = np.zeros_like(tt)
        for k, f in enumerate((base, base * 1.26, base * 1.5, base * 2)):
            x += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3) * (tt > k * 0.07)
        return x / 4

    def creak(dur=1.0):
        tt = np.arange(int(dur * sr)) / sr
        f = 140 + 60 * np.sin(2 * np.pi * 1.3 * tt)
        saw = 2 * ((np.cumsum(f) / sr) % 1) - 1
        return saw * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * tt)) * np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.2) * 0.4

    def whoosh(dur=1.2):
        x = rng.standard_normal(int(dur * sr)); tt = np.arange(len(x)) / sr
        x = np.convolve(x, np.ones(40) / 40, "same")
        return x * np.sin(np.pi * tt / dur) ** 2 * 3

    def thud():
        tt = np.arange(int(0.6 * sr)) / sr
        return (np.sin(2 * np.pi * (90 * np.exp(-tt * 6) + 40) * tt) + 0.3 * rng.standard_normal(len(tt)) * np.exp(-tt * 30)) * np.exp(-tt * 7)

    def drone(dur):
        tt = np.arange(int(dur * sr)) / sr
        return (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)) * np.minimum(1, tt / 1.5) * np.minimum(1, (dur - tt) / 0.5) * 0.5

    put(chime(2.0, 1568), 0.05, 0.18)
    o = L["open"]["start"] - 0.15 + 0.08 * (L["room"]["start"] - L["open"]["start"])
    put(creak(0.9), o, 0.25); put(whoosh(1.4), o + 0.6, 0.12); put(chime(2.2), o + 0.9, 0.22)
    put(chime(1.0, 2093), L["ball"]["start"] - 0.1, 0.12)
    put(chime(1.8, 1046.5), L["musicbox"]["start"], 0.15)
    cl = L["closing"]; put(creak(1.4), cl["start"] + 0.3, 0.25)
    put(thud(), L["locked"]["start"] - 0.2, 0.6)
    put(drone(L["end"]["start"] - L["twist"]["start"] + 1.0), L["twist"]["start"] - 0.3, 0.2)
    return out


def music_gain(sr, n, tm):
    L = {ln["scene"]: ln for ln in tm["lines"]}
    tt = np.arange(n) / sr
    a, b = L["closing"]["start"], L["end"]["start"]
    g = 1 - 0.75 * np.clip((tt - a) / 1.0, 0, 1) * (1 - np.clip((tt - b) / 0.8, 0, 1))
    return g


run(sys.argv[1], dict(hook=hook, intro=intro, kabir=kabir, doors=doors, probably=probably, open=open_, room=room,
                      ball=ball, musicbox=musicbox, cry=cry, closing=closing, locked=locked, twist=twist, end=end),
    mood="magic", extra_sfx=sfx, music_gain=music_gain)
