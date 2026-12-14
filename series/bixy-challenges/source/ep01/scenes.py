"""Bixy's Odd One Out Challenge #1 (built for retention: instant grid, 3 levels, final answer in comments)."""
import sys, math
sys.path.insert(0, "/home/claude/tools")
from supersid import *

# odd one per level: (cols, rows, cell, odd_col, odd_row, kind)   rows/cols counted from 1, top-left
LEVELS = {1: (5, 6, 180, 2, 4, "antenna"), 2: (6, 7, 150, 5, 2, "smile"), 3: (8, 9, 120, 7, 6, "blush")}
TOP = 380


def mini_bixy(c, x, y, r, odd=None, t=0.0, i=0):
    """Bixy's head only, radius r. odd: antenna (blue bulb), smile (upside down), blush (one cheek missing)."""
    bob = 0.03 * r * math.sin(t * 3 + i * 0.7)
    c.save(); c.translate(x, y + bob)
    c.set_source_rgb(*MAROON); c.set_line_width(r * 0.09); c.move_to(0, -r * 0.95); c.curve_to(0, -r * 1.2, r * 0.15, -r * 1.3, r * 0.28, -r * 1.36); c.stroke()
    if odd == "antenna":
        glow(c, r * 0.32, -r * 1.4, r * 0.7, (0.3, 0.6, 1.0), 0.6)
        c.set_source_rgb(0.2, 0.55, 1.0); c.arc(r * 0.32, -r * 1.4, r * 0.24, 0, 7); c.fill()
    else:
        c.set_source_rgb(1, 0.85, 0.35); c.arc(r * 0.32, -r * 1.4, r * 0.15, 0, 7); c.fill()
    for side in (-1, 1):
        c.set_source_rgb(*MAROON); c.save(); c.translate(side * r * 1.08, 0); c.scale(0.5, 1); c.arc(0, 0, r * 0.42, 0, 7); c.restore(); c.fill()
    c.set_source_rgb(0.97, 0.96, 0.97); c.save(); c.scale(1.12, 1); c.arc(0, 0, r, 0, 7); c.restore(); c.fill()
    c.set_source_rgb(0.22, 0.06, 0.10); c.set_line_width(r * 0.05); c.save(); c.scale(1.12, 1); c.arc(0, 0, r, 0, 7); c.restore(); c.stroke()
    c.set_source_rgb(0.16, 0.07, 0.11); rrect(c, -r * 0.82, -r * 0.55, r * 1.64, r * 1.15, r * 0.45); c.fill()
    for side in (-1, 1):
        c.set_source_rgb(1, 1, 1); c.arc(side * r * 0.33, -r * 0.05, r * 0.19, 0, 7); c.fill()
        c.set_source_rgb(0.1, 0.04, 0.05); c.arc(side * r * 0.33, -r * 0.02, r * 0.14, 0, 7); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(side * r * 0.33 + r * 0.05, -r * 0.08, r * 0.05, 0, 7); c.fill()
        if not (odd == "blush" and side == 1):
            c.set_source_rgba(1, 0.45, 0.55, 0.9); c.arc(side * r * 0.58, r * 0.25, r * 0.1, 0, 7); c.fill()
    c.set_source_rgb(1, 0.45, 0.52)
    if odd == "smile":
        c.move_to(-r * 0.17, r * 0.38); c.curve_to(-r * 0.14, r * 0.18, r * 0.14, r * 0.18, r * 0.17, r * 0.38); c.close_path(); c.fill()
    else:
        c.move_to(-r * 0.17, r * 0.2); c.curve_to(-r * 0.14, r * 0.42, r * 0.14, r * 0.42, r * 0.17, r * 0.2); c.close_path(); c.fill()
    c.restore()


def grid(c, lv, t, reveal=0.0, numbers=False):
    cols, rows, cell, oc, orow, kind = LEVELS[lv]
    x0 = W / 2 - cols * cell / 2 + cell / 2
    c.set_source_rgba(1, 1, 1, 0.75); rrect(c, x0 - cell / 2 - 20, TOP - 20, cols * cell + 40, rows * cell + 40, 30); c.fill()
    if numbers:  # row / column numbers so viewers can comment an answer
        for col in range(cols): text(c, str(col + 1), x0 + col * cell, TOP - 32, 30, (0.55, 0.08, 0.18), 1)
        for r in range(rows): text(c, str(r + 1), x0 - cell / 2 - 2, TOP + cell / 2 + r * cell + 18, 30, (0.55, 0.08, 0.18), 1)
    for r in range(rows):
        for col in range(cols):
            odd = kind if (col + 1 == oc and r + 1 == orow) else None
            mini_bixy(c, x0 + col * cell, TOP + cell / 2 + r * cell + cell * 0.08, cell * 0.33, odd, t, r * cols + col)
    if reveal > 0:
        ox, oy = x0 + (oc - 1) * cell, TOP + cell / 2 + (orow - 1) * cell + cell * 0.08
        c.set_source_rgba(0.1, 0.05, 0.15, 0.45 * reveal); c.rectangle(0, 0, W, H); c.arc_negative(ox, oy, cell * 0.62, 0, -2 * math.pi); c.fill()
        c.set_source_rgba(1, 0.25, 0.3, reveal); c.set_line_width(12); c.arc(ox, oy, cell * 0.62 + 6 * math.sin(t * 8), 0, 7); c.stroke()


def bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.99, 0.90, 0.80); g.add_color_stop_rgb(1, 0.90, 0.86, 1.0)
    c.set_source(g); c.paint()
    for i in range(14):
        k = (t * 0.1 + i * 0.07) % 1
        c.set_source_rgba(1, 1, 1, 0.35); c.arc((i * 173) % W, H - k * H, 10 + (i % 3) * 6, 0, 7); c.fill()


def header(c, s, col=(0.55, 0.08, 0.18)):
    c.set_source_rgba(1, 1, 1, 0.9); rrect(c, 140, 195, 800, 110, 55); c.fill()
    text(c, s, W / 2, 272, 60, col, 1)


def countdown(c, p, n):
    k = min(n - 1, int(p * n)); num = n - k; f = (p * n) % 1
    s = 1.3 - 0.3 * f
    c.save(); c.translate(W / 2, 900); c.scale(s, s)
    c.set_source_rgba(1, 1, 1, 0.55 * (1 - f)); c.arc(0, 0, 160, 0, 7); c.fill()
    text(c, str(num), 0, 70, 220, (0.9, 0.2, 0.3), 1 - 0.6 * f, stroke=16)
    c.restore()
    c.set_source_rgb(0.9, 0.2, 0.3); rrect(c, 140, 330, 800 * (1 - p), 18, 9); c.fill()


def bixy_corner(c, t, **kw):
    bixy(c, 930, 1700, 0.42, t, talk=mouth("bixy"), **kw)


def lv_scene(lv, title, count=0, reveal=False):
    def s(c, p, t, d):
        bg(c, t); grid(c, lv, t, ease(seg(p, 0.05, 0.3)) if reveal else 0.0, numbers=lv == 3)
        header(c, title)
        if count: countdown(c, p, count)
        bixy_corner(c, t, thumb=1.0 if reveal else 0.0)
    return s


def sid_scene(emo, arm=0.0, sub=False):
    def s(c, p, t, d):
        bg(c, t)
        c.save(); camera(c, 1.0 + 0.05 * p)
        person(c, W / 2 - 60, 2350, 2.0, "sid", t=t, emotion=emo, talk=mouth("sid"), arm_out=arm, blink_seed=0.5)
        c.restore()
        bixy(c, 900, 650, 0.8, t, talk=mouth("bixy"), thumb=1.0, wave=1.0 if sub else 0.0)
        if sub:
            k = max(0.02, ease(seg(p, 0.1, 0.35))); press = seg(p, 0.55, 0.62) * (1 - seg(p, 0.62, 0.72))
            c.save(); c.translate(W / 2, 232); c.scale(k * (1 - 0.08 * press), k * (1 - 0.08 * press))
            done = p > 0.62
            c.set_source_rgb(*((0.55, 0.55, 0.6) if done else (0.92, 0.12, 0.15))); rrect(c, -300, -80, 600, 160, 80); c.fill()
            text(c, "SUBSCRIBED" if done else "SUBSCRIBE", 0, 24, 66, (1, 1, 1), 1)
            c.restore()
            if done:
                c.save(); c.translate(W / 2 + 340, 232); c.rotate(0.3 * math.sin(t * 14) * (1 - seg(p, 0.7, 1)))
                c.set_source_rgb(1, 0.8, 0.2); c.move_to(-40, 30); c.curve_to(-40, -50, 40, -50, 40, 30); c.close_path(); c.fill()
                c.arc(0, 40, 12, 0, 7); c.fill(); c.restore()
            hx = W / 2 + 120 + 200 * (1 - seg(p, 0.3, 0.55)); hy = 332 + 220 * (1 - seg(p, 0.3, 0.55)) + 18 * press
            c.set_source_rgb(0.97, 0.80, 0.68); c.arc(hx, hy, 34, 0, 7); c.fill(); rrect(c, hx - 12, hy - 90, 24, 80, 12); c.fill()
    return s


def comment_scene(c, p, t, d):
    bg(c, t); grid(c, 3, t, numbers=True); header(c, "COMMENT: ROW + COLUMN")
    bixy_corner(c, t, wave=1.0)


episode(sys.argv[1], dict(hook=lv_scene(1, "LEVEL 1  -  EASY"), c1=lv_scene(1, "LEVEL 1  -  EASY", count=5),
                          r1=lv_scene(1, "LEVEL 1  -  EASY", reveal=True), easy=sid_scene("smile", 0.8),
                          l2=lv_scene(2, "LEVEL 2  -  HARD"), c2=lv_scene(2, "LEVEL 2  -  HARD", count=3),
                          r2=lv_scene(2, "LEVEL 2  -  HARD", reveal=True), tough=sid_scene("shock"),
                          l3=lv_scene(3, "LEVEL 3  -  GENIUS"), c3=lv_scene(3, "LEVEL 3  -  GENIUS", count=3),
                          comment=comment_scene, sub=sid_scene("smile", 0.9, sub=True)),
        events=[("hook", 0.0, "boing", 0.15, {}), ("r1", 0.1, "chime", 0.22, {"base": 1568}), ("r2", 0.1, "chime", 0.22, {"base": 1568}),
                ("l3", 0.0, "drone", 0.15, {"dur": 3.0}), ("sub", 0.9, "boing", 0.2, {}), ("sub", 1.3, "chime", 0.2, {})],
        duck=[], mood="bouncy")
