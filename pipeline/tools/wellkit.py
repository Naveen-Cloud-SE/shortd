"""The Well That Answers art kit: village + talking well, school classroom, old photo, glowing water."""
import sys, math
sys.path.insert(0, "/home/claude/tools"); sys.path.insert(0, "/home/claude/thief")
from minutethief import *
from supersid import air_arrows
from shadowkit import shadow_of


def well(c, x, y, s, t, glow_k=0.0):
    """Stone well, base centre (x, y)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if glow_k > 0: glow(c, 0, -330, 420, (0.45, 0.85, 1.0), 0.6 * glow_k)
    for side in (-1, 1):  # wooden posts + roof
        c.new_path(); c.rectangle(side * 230 - 18, -760, 36, 520); shaded(c, (0.62, 0.42, 0.26), side * 230 - 18, -760, side * 230 + 18, -240)
    c.new_path(); c.move_to(-300, -740); c.line_to(0, -880); c.line_to(300, -740); c.close_path(); shaded(c, (0.85, 0.35, 0.28), -300, -880, 300, -740)
    c.set_source_rgb(0.5, 0.33, 0.2); c.set_line_width(14); c.move_to(-230, -640); c.line_to(230, -640); c.stroke()  # crank bar
    c.set_line_width(4); c.set_source_rgb(0.85, 0.75, 0.55); c.move_to(0, -640); c.line_to(0, -470); c.stroke()  # rope
    c.new_path(); rrect(c, -40, -480, 80, 70, 10); shaded(c, (0.62, 0.42, 0.26), -40, -480, 40, -410)  # bucket
    c.new_path(); c.move_to(-260, -330); c.line_to(-240, 0); c.line_to(240, 0); c.line_to(260, -330); c.close_path()
    shaded(c, (0.78, 0.74, 0.70), -260, -330, 260, 0, 0.12, 0.25)
    c.set_source_rgba(0.5, 0.46, 0.42, 0.6); c.set_line_width(4)
    for r in range(5):
        yy = -330 + r * 66; c.move_to(-258, yy); c.line_to(258, yy); c.stroke()
        for k in range(6):
            xx = -240 + k * 96 + (48 if r % 2 else 0); c.move_to(xx, yy); c.line_to(xx, yy + 66); c.stroke()
    c.new_path(); c.save(); c.translate(0, -330); c.scale(1, 0.25); c.arc(0, 0, 262, 0, 7); c.restore()
    shaded(c, (0.86, 0.82, 0.78), -262, -400, 262, -260, 0.1, 0.2)
    c.save(); c.translate(0, -330); c.scale(1, 0.22); c.arc(0, 0, 215, 0, 7); c.restore()
    c.set_source_rgb(*mix((0.10, 0.18, 0.30), (0.45, 0.85, 1.0), glow_k)); c.fill()
    c.restore()


def village(c, t, night=False):
    if night:
        sky(c, (0.20, 0.22, 0.58), (0.62, 0.48, 0.85), h=1350)
        for i in range(50): star(c, (i * 173.3) % W, (i * 97.1) % 900, 7, 0.5 + 0.5 * math.sin(t * 2 + i), (1, 1, 0.9))
        c.set_source_rgb(1, 0.98, 0.86); c.arc(820, 280, 70, 0, 7); c.fill()
    else:
        sky(c, (0.42, 0.76, 1.0), (0.90, 0.97, 1.0), h=1350)
        glow(c, 850, 250, 360, (1, 0.95, 0.6), 0.5); c.set_source_rgb(1, 0.97, 0.75); c.arc(850, 250, 66, 0, 7); c.fill()
        for i, (x, y, s) in enumerate(((150, 320, 1.0), (600, 200, 0.8))): cloud(c, (x + t * 12) % 1400 - 200, y, s)
    for i, (x, w, h, col) in enumerate(((-40, 300, 300, (1, 0.84, 0.62)), (820, 300, 280, (0.95, 0.75, 0.70)))):  # huts
        col = dk(col, 0.35) if night else col
        c.new_path(); c.rectangle(x, 1350 - h, w, h); shaded(c, col, x, 1350 - h, x + w, 1350, 0.1, 0.2)
        c.new_path(); c.move_to(x - 30, 1350 - h); c.line_to(x + w / 2, 1350 - h - 150); c.line_to(x + w + 30, 1350 - h); c.close_path()
        shaded(c, dk((0.80, 0.62, 0.30), 0.35 if night else 0), x - 30, 1350 - h - 150, x + w + 30, 1350 - h)
        c.set_source_rgb(*((1, 0.85, 0.5) if night else (0.55, 0.36, 0.22))); rrect(c, x + w / 2 - 40, 1350 - 150, 80, 150, 10); c.fill()
    for x in (300, 790):  # trees
        c.set_source_rgb(0.5, 0.33, 0.2); c.rectangle(x - 16, 1050, 32, 300); c.fill()
        for dx, dy, r in ((0, 980, 110), (-70, 1030, 80), (70, 1030, 80)):
            c.set_source_rgb(*dk((0.35, 0.72, 0.38), 0.4 if night else 0)); c.arc(x + dx, dy, r, 0, 7); c.fill()
    g = cairo.LinearGradient(0, 1350, 0, H)
    g.add_color_stop_rgb(0, *dk((0.76, 0.88, 0.56), 0.45 if night else 0)); g.add_color_stop_rgb(1, *dk((0.58, 0.78, 0.44), 0.45 if night else 0))
    c.set_source(g); c.rectangle(-300, 1350, W + 600, H); c.fill()


# ---------------- sets ----------------
def set_village(c, t, p, glow_k=0.0, night=False):
    village(c, t, night); well(c, W / 2, 1560, 0.85, t, glow_k)


def set_wellcu(c, t, p, glow_k=0.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.55, 0.80, 1.0); g.add_color_stop_rgb(1, 0.85, 0.94, 1.0)
    c.set_source(g); c.paint()
    well(c, W / 2, 2300, 2.6, t, glow_k)


def set_school(c, t, p, board=""):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 1.0, 0.95, 0.82); g.add_color_stop_rgb(1, 0.95, 0.85, 0.68)
    c.set_source(g); c.paint()
    c.new_path(); rrect(c, 90, 360, 900, 560, 20); shaded(c, (0.55, 0.38, 0.22), 90, 360, 990, 920)
    c.set_source_rgb(0.18, 0.40, 0.30); rrect(c, 120, 390, 840, 500, 12); c.fill()
    if board: text(c, board, 540, 560, 64, (0.95, 0.95, 0.92), 1)
    clock_face(c, 900, 230, 60, 10 * 60 + 15, rim=(0.85, 0.62, 0.25))
    c.set_source_rgb(0.85, 0.70, 0.50); c.rectangle(0, 1380, W, 560); c.fill()
    for x in (180, 540, 900):
        c.new_path(); rrect(c, x - 140, 1560, 280, 60, 10); shaded(c, (0.72, 0.52, 0.32), x - 140, 1560, x + 140, 1620)


def set_photos(c, t, p):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.96, 0.88, 0.74); g.add_color_stop_rgb(1, 0.88, 0.76, 0.60)
    c.set_source(g); c.paint()
    for i, (x, y) in enumerate(((270, 600), (810, 600), (270, 1200), (810, 1200))):
        c.new_path(); rrect(c, x - 200, y - 240, 400, 480, 14); shaded(c, (0.70, 0.50, 0.25), x - 200, y - 240, x + 200, y + 240, 0.3, 0.3)
        c.save(); rrect(c, x - 170, y - 210, 340, 420, 8); c.clip()
        c.set_source_rgb(0.92, 0.86, 0.72); c.paint()
        person(c, x - 20, y + 420, 0.75, "headmaster", t=1.0, emotion="smile", arm_out=1.0, blink_seed=0.2)
        c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.move_to(x + 110, y - 30); c.line_to(x + 160, y - 60); c.stroke()  # chalk in RIGHT hand
        c.set_source_rgba(0.75, 0.55, 0.3, 0.35); c.paint()
        c.restore()
        text(c, ["1998", "2001", "2004", "2006"][i], x, y + 290, 40, (0.45, 0.30, 0.15), 1)


SETS = dict(village=set_village, wellcu=set_wellcu, school=set_school, photos=set_photos,
            night=lambda c, t, p, glow_k=0.0: set_village(c, t, p, glow_k, True))


# ---------------- visual fx ----------------
def fx_echo(c, p, t, s="", x=540, y=1240, size=76, col=(0.35, 0.75, 1.0)):
    """The well's answer rising out of the water in ripples."""
    for i in range(3):
        k = (t * 0.6 + i / 3) % 1
        c.set_source_rgba(*col, 0.6 * (1 - k)); c.set_line_width(6)
        c.save(); c.translate(x, y); c.scale(1, 0.3); c.arc(0, 0, 80 + 300 * k, 0, 7); c.restore(); c.stroke()
    if s:
        k = ease(seg(p, 0.05, 0.4))
        text(c, s, x, y - 560 - 160 * k, size, col, k, stroke=12)


def fx_shout(c, p, t, x=540, y=900):
    for i in range(3):
        rr = 40 + ((t * 220 + i * 60) % 200)
        c.set_source_rgba(1, 0.85, 0.3, 0.9 * (1 - (rr - 40) / 200)); c.set_line_width(8); c.arc(x, y, rr, 0.6, 2.5); c.stroke()


def fx_chalk(c, p, t, s="HONESTY", x=540, y=600, size=96, k0=0.1, k1=0.8):
    n = max(1, int(len(s) * seg(p, k0, k1) + 0.999))
    text(c, s[:n], x, y, size, (0.97, 0.97, 0.92), 1)


def fx_leftq(c, p, t, x=300, y=1000):
    k = seg(p, 0.35, 0.5)
    text(c, "LEFT HAND?", x, y, 70, (1, 0.85, 0.3), k, stroke=12)
    c.set_source_rgba(1, 0.85, 0.3, k); c.set_line_width(8); c.arc(x + 20, y + 160, 90, 0, 7); c.stroke()


def fx_orbs_in(c, p, t, y=1800, n=6, x0=110, dx=172, tx=540, ty=1270):
    pts = [(x0 + i * dx, y - 300, tx, ty) for i in range(n)]
    orbs(c, t, pts, (t * 0.45) % 1.0, r=20); orbs(c, t + 1, pts, (t * 0.45 + 0.5) % 1.0, r=20)


def fx_glowup(c, p, t, k0=0.2, k1=0.8):
    k = seg(p, k0, k1); glow(c, 540, 1300, 300 + 700 * k, (0.5, 0.9, 1.0), 0.7 * k)
    f = seg(p, k1 - 0.1, k1) * (1 - seg(p, k1, 1)); c.set_source_rgba(1, 1, 1, 0.8 * f); c.paint()


def fx_sparkles(c, p, t, box=(0, 300, 1080, 1400), col=(1, 0.95, 0.6), n=20):
    sparkles(c, t, n, tuple(box), tuple(col), 20)


def fx_txt(c, p, t, s, x=540, y=400, size=80, col=(1, 0.85, 0.3), k0=0.1):
    text(c, s, x, y, size, tuple(col), seg(p, k0, k0 + 0.15), stroke=12)


def fx_swap(c, p, t, x=540, y=1500, s=0.8):
    """Flashback: a younger headmaster at the well; his face lifts away as a glowing copy."""
    k = ease(seg(p, 0.2, 0.8))
    person(c, x - 150, y, s, "headmaster", t=t, emotion="shock" if k > 0.2 else "neutral", look=1, blink_seed=0.3)
    c.push_group(); person(c, x - 150 + 300 * k, y - 60 * math.sin(math.pi * k), s, "headmaster", t=t, emotion="smile", blink_seed=0.3)
    c.pop_group_to_source(); c.paint_with_alpha(0.55 * k)
    sparkles(c, t, 12, (x - 300, y - 900, x + 300, y - 200), (0.6, 0.9, 1), 20, k)


def fx_sepia(c, p, t, a=0.3):
    c.set_source_rgba(1, 0.82, 0.55, a); c.paint()


VFX = dict(echo=fx_echo, shout=fx_shout, chalk=fx_chalk, leftq=fx_leftq, orbs_in=fx_orbs_in, glowup=fx_glowup,
           sparkles=fx_sparkles, txt=fx_txt, swap=fx_swap, sepia=fx_sepia)
DRAW = {}


def shadow_of_(*a, **k): return shadow_of(*a, **k)


def register_fx():
    sys.path.insert(0, "/home/claude/thief")
    import common_t
