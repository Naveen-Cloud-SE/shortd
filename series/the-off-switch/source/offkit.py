"""Shared sets/props for The Off Switch."""
import math, random, sys
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
import hd2d
from v3kit import W, H, CYAN, RED, GOLD, sm, lerp, glow, tint
FIRE = (1.0, 0.50, 0.12); PURPLE = (0.72, 0.45, 1.0)
hd2d.PEOPLE["meera_os"] = dict(hd2d.PEOPLE["meera"], shirt=(0.20, 0.72, 0.70), pants=(0.18, 0.20, 0.36))
hd2d.PEOPLE["arjun_kid"] = dict(hd2d.PEOPLE["arjun"], shirt=(0.98, 0.52, 0.16), height=0.82, build=0.9)
hd2d.PEOPLE["hunter"] = dict(hd2d.PEOPLE["stark"], shirt=(0.10, 0.09, 0.13), pants=(0.08, 0.08, 0.10), height=1.05)
hd2d.PEOPLE["flyer"] = dict(hd2d.PEOPLE["tara"], shirt=(0.95, 0.35, 0.60))


def meera(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="meera_os", who="meera", **kw)
def arjun(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="arjun_kid", who="arjun", **kw)


def street(c, t, lamps=1.0, windows=1.0, out_from=None, sky_dim=0.0):
    """Night city street: purple sky, skyline, road, street lamps. lamps/windows 0..1; out_from=(x, k) switches lamps off outward."""
    K.night_sky(c, t, moon=True, h=1300)
    rng = random.Random(4)
    for i in range(12):
        x = -150 + i * 115; h = 300 + rng.random() * 380
        c.set_source_rgb(*[(0.30, 0.16, 0.45), (0.22, 0.13, 0.40), (0.38, 0.18, 0.46)][i % 3]); c.rectangle(x, 1300 - h, 105, h); c.fill()
        for r in range(int(h // 55)):
            for k in range(2):
                on = ((i * 7 + r * 3 + k) % 4 != 0) * windows
                c.set_source_rgba(1, 0.82, 0.42, 0.12 + 0.75 * on); c.rectangle(x + 18 + k * 40, 1300 - h + 22 + r * 55, 24, 28); c.fill()
    c.set_source_rgb(0.16, 0.12, 0.24); c.rectangle(-600, 1300, W + 1200, 900); c.fill()      # road
    c.set_source_rgb(0.24, 0.18, 0.32); c.rectangle(-600, 1300, W + 1200, 90); c.fill()       # pavement
    for i in range(-2, 8):
        c.set_source_rgba(1, 0.9, 0.5, 0.55); c.rectangle(i * 220 + 40, 1620, 120, 16); c.fill()
    for i, lx in enumerate((60, 380, 700, 1020)):
        on = lamps
        if out_from is not None: on = 0.0 if abs(lx - out_from[0]) < out_from[1] * 1400 else lamps
        c.set_source_rgb(0.12, 0.10, 0.16); c.rectangle(lx - 8, 900, 16, 410); c.fill(); c.rectangle(lx - 8, 900, 70, 14); c.fill()
        c.set_source_rgba(1, 0.86, 0.5, 0.25 + 0.75 * on); c.arc(lx + 58, 922, 18, 0, 7); c.fill()
        if on > 0: glow(c, lx + 58, 940, 200, (1, 0.8, 0.45), 0.35 * on)
    if sky_dim: tint(c, (0.02, 0.01, 0.06), sky_dim)


def fire_hand(c, x, y, t, k=1.0, s=1.0):
    if k <= 0: return
    glow(c, x, y - 20 * s, 150 * s, FIRE, 0.6 * k)
    for j in range(7):
        a = t * 9 + j * 1.3; r = (40 + 25 * math.sin(a)) * s
        c.set_source_rgba(1, 0.45 + 0.3 * (j % 2), 0.1, 0.7 * k)
        c.move_to(x - r * 0.5, y); c.curve_to(x - r * 0.4, y - r, x + 10 * math.sin(a) * s, y - r * 1.8, x + 6 * math.sin(a * 1.3) * s, y - r * 2.2)
        c.curve_to(x + r * 0.2, y - r, x + r * 0.5, y - r * 0.5, x + r * 0.5, y); c.close_path(); c.fill()


def smoke(c, x, y, t, k):
    for j in range(6):
        kk = (k + j * 0.12) % 1
        c.set_source_rgba(0.75, 0.72, 0.8, 0.45 * (1 - kk)); c.arc(x + 25 * math.sin(j * 2 + kk * 3), y - 260 * kk, 26 + 40 * kk, 0, 7); c.fill()


def flyer(c, x, y, s, t, kind="flyer", col=CYAN, rot=-0.5, trail=1.0, falling=0.0):
    """A small flying person with a light trail."""
    for j in range(10):
        glow(c, x + j * 26 * s * math.cos(rot + 3.1), y + j * 26 * s * math.sin(rot + 3.1) + j * 4, 40 * s, col, 0.25 * trail * (1 - j / 10))
    c.save(); c.translate(x, y); c.rotate(rot + falling * 1.6); c.translate(-x, -y)
    K.char(c, x, y + 420 * s, s, t, kind=kind, who="x", emotion="shock" if falling else "smile", arm_out=1.0, arm_l=1.0)
    c.restore()


def ripple(c, x, y, age, col=(0.85, 0.95, 1.0)):
    for i in range(3):
        a = age - i * 0.18
        if a <= 0: continue
        r = 140 + a * 1400; al = max(0, 0.7 * (1 - a * 1.1))
        c.set_source_rgba(*col, al); c.set_line_width(10 - i * 2); c.arc(x, y, r, 0, 7); c.stroke()




def crystal(c, x, y, s, t, k=1.0, crack=0.0):
    glow(c, x, y, 160 * s, (1, 0.85, 0.3), 0.6 * k)
    c.save(); c.translate(x, y); c.rotate(0.15 * math.sin(t * 2)); c.scale(s, s)
    c.move_to(0, -70); c.line_to(42, -10); c.line_to(0, 70); c.line_to(-42, -10); c.close_path()
    c.set_source_rgba(1, 0.86, 0.35, 0.95 * k + 0.05); c.fill_preserve(); c.set_source_rgba(1, 1, 0.9, 0.9); c.set_line_width(4); c.stroke()
    if crack > 0:
        c.set_source_rgba(1, 1, 1, crack); c.set_line_width(5); c.move_to(-10, -50); c.line_to(8, -10); c.line_to(-6, 20); c.line_to(10, 55); c.stroke()
    c.restore()
