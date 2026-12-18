"""AURA I - The One-Second Man. Epic night look, gold aura, Cinzel word-pop captions."""
import sys, math, random
sys.path.insert(0, "/home/claude/tools")
import numpy as np, cairocffi as cairo
import v3kit as K
from v3kit import sm, lerp, W, H
import hd2d

D = "/home/claude/aura1"
K.init(D)
GOLD = (1.0, 0.78, 0.22); GOLD_HI = (1.0, 0.95, 0.70)
NIGHT = (0.50, 0.60, 1.0)

# ---------------------------------------------------------------- helpers
def grad_rect(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *col) if len(col) == 4 else g.add_color_stop_rgb(o, *col)
    c.set_source(g); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()


def stars(c, t, n=90, ymax=1000, seed=3):
    r = random.Random(seed)
    for i in range(n):
        x, y = r.uniform(0, W), r.uniform(0, ymax); a = 0.4 + 0.5 * math.sin(t * r.uniform(1, 3) + i) ** 2
        c.set_source_rgba(1, 1, 1, a * 0.8); c.arc(x, y, r.uniform(1.2, 3.2), 0, 6.3); c.fill()


def night(c, t, moon=(820, 330), h=1300):
    grad_rect(c, -400, -400, W + 400, h, [(0, (0.02, 0.03, 0.10)), (0.6, (0.05, 0.10, 0.28)), (1, (0.10, 0.22, 0.45))])
    stars(c, t)
    if moon:
        K.glow(c, moon[0], moon[1], 260, (0.7, 0.8, 1.0), 0.35)
        c.set_source_rgb(0.92, 0.95, 1.0); c.arc(moon[0], moon[1], 85, 0, 6.3); c.fill()
        c.set_source_rgba(0.75, 0.80, 0.92, 0.6); c.arc(moon[0] - 22, moon[1] + 15, 18, 0, 6.3); c.fill(); c.arc(moon[0] + 25, moon[1] - 25, 11, 0, 6.3); c.fill()


def mountains(c, y=1050, col=(0.06, 0.09, 0.20), seed=1, amp=260):
    r = random.Random(seed); c.move_to(-400, y + 400); x = -400
    while x < W + 400:
        c.line_to(x, y - r.uniform(0.3, 1.0) * amp); x += r.uniform(120, 260)
    c.line_to(W + 400, y + 400); c.close_path(); c.set_source_rgb(*col); c.fill()


def houses(c, y, t, s=1.0, n=9, seed=2, lit=1.0, col=(0.12, 0.13, 0.25)):
    r = random.Random(seed); x = -150
    while x < W + 150:
        w = r.uniform(130, 210) * s; hh = r.uniform(140, 230) * s
        c.set_source_rgb(*col); c.rectangle(x, y - hh, w, hh); c.fill()
        c.move_to(x - 15 * s, y - hh); c.line_to(x + w / 2, y - hh - 90 * s); c.line_to(x + w + 15 * s, y - hh); c.close_path()
        c.set_source_rgb(col[0] * 0.7, col[1] * 0.7, col[2] * 0.8); c.fill()
        for k in range(2):
            wx = x + w * (0.22 + 0.4 * k); wy = y - hh * 0.62
            if lit > 0:
                K.glow(c, wx + 15 * s, wy + 18 * s, 50 * s, (1, 0.75, 0.3), 0.25 * lit)
                c.set_source_rgba(1, 0.82, 0.40, lit); c.rectangle(wx, wy, 30 * s, 36 * s); c.fill()
        x += w + r.uniform(20, 60) * s


def ground(c, y, col=(0.05, 0.08, 0.15)):
    c.set_source_rgb(*col); c.rectangle(-500, y, W + 1000, H + 500); c.fill()


def scene_grade(c, col=NIGHT, a=1.0):
    c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(*col, a); c.paint(); c.set_operator(cairo.OPERATOR_OVER)


def rain(c, t, n=110, a=0.35, frozen=False, seed=4):
    r = random.Random(seed)
    for i in range(n):
        x0, sp = r.uniform(-100, W + 100), r.uniform(900, 1500)
        y = (r.uniform(0, H) + (0 if frozen else t * sp)) % (H + 200) - 100
        x = x0 + (0 if frozen else 0.25 * ((t * sp) % (H + 200)))
        c.set_source_rgba(0.7, 0.85, 1, a)
        if frozen: c.arc(x, y, 3, 0, 6.3); c.fill()
        else: c.set_line_width(2); c.move_to(x, y); c.line_to(x - 10, y - 38); c.stroke()


def water_wall(c, t, top, x0=-300, x1=W + 300, frozen=False, a=1.0):
    tt = 0 if frozen else t
    def edge(x): return top + 40 * math.sin(x * 0.012 + tt * 3) + 25 * math.sin(x * 0.031 - tt * 5)
    c.push_group()
    c.move_to(x0, H + 400); x = x0
    while x <= x1: c.line_to(x, edge(x)); x += 20
    c.line_to(x1, H + 400); c.close_path()
    g = cairo.LinearGradient(0, top - 60, 0, top + 900)
    g.add_color_stop_rgb(0, 0.55, 0.90, 1.0); g.add_color_stop_rgb(0.25, 0.12, 0.40, 0.75); g.add_color_stop_rgb(1, 0.02, 0.08, 0.22)
    c.set_source(g); c.fill()
    r = random.Random(9)
    for i in range(70):  # streaks
        sx = r.uniform(x0, x1); sy = top + r.uniform(60, 800) + (0 if frozen else (t * 300 + i * 37) % 200)
        c.set_source_rgba(0.7, 0.9, 1, 0.18); c.set_line_width(r.uniform(3, 8)); c.move_to(sx, sy); c.line_to(sx + 10, sy + r.uniform(60, 160)); c.stroke()
    for i in range(60):  # foam crest
        fx = x0 + (x1 - x0) * i / 60 + r.uniform(-20, 20); fy = edge(fx) + r.uniform(-25, 15)
        c.set_source_rgba(0.92, 0.97, 1, 0.9); c.arc(fx, fy, r.uniform(16, 38), 0, 6.3); c.fill()
    for i in range(90):  # spray droplets
        fx = r.uniform(x0, x1); up = r.uniform(30, 260); ph = (tt * r.uniform(0.6, 1.4) + r.random()) % 1
        fy = edge(fx) - up * (ph if not frozen else r.random())
        c.set_source_rgba(0.85, 0.95, 1, 0.75); c.arc(fx, fy, r.uniform(3, 9), 0, 6.3); c.fill()
    pat = c.pop_group(); c.set_source(pat); c.paint_with_alpha(a)


def aura(c, x, y, s, t, k, col=GOLD, core=GOLD_HI):
    """Gold flame aura around a standing figure (feet at x,y). Draw BEFORE the figure for the back layer, AFTER for embers."""
    if k <= 0: return
    cy = y - 470 * s
    K.glow(c, x, cy, 900 * s * (0.8 + 0.2 * k), col, 0.45 * k)
    c.push_group(); c.set_operator(cairo.OPERATOR_ADD)
    for layer, (n, wmul, hmul, al) in enumerate(((22, 1.0, 1.0, 0.30), (30, 0.55, 1.35, 0.45))):
        for i in range(n):
            u = (i + 0.5) / n; ang = -math.pi / 2 + (u - 0.5) * 3.6
            bx = x + math.cos(ang) * 250 * s; by = cy + math.sin(ang) * 500 * s + 140 * s
            fl = 0.65 + 0.35 * math.sin(t * (6 + i % 5) + i * 2.1) ** 2
            hgt = (300 + 140 * math.sin(i * 1.3) ** 2) * hmul * fl * s * k * (1.25 - 0.5 * abs(u - 0.5))
            wid = (34 + 10 * math.sin(t * 9 + i)) * wmul * s
            sway = 45 * s * math.sin(t * 5 + i * 2.3); tip_x = bx + sway + math.cos(ang) * 30 * s
            c.move_to(bx - wid, by)
            c.curve_to(bx - wid * 1.1, by - hgt * 0.45, tip_x - wid * 0.3, by - hgt * 0.75, tip_x, by - hgt)
            c.curve_to(tip_x + wid * 0.3, by - hgt * 0.75, bx + wid * 1.1, by - hgt * 0.45, bx + wid, by); c.close_path()
            g = cairo.LinearGradient(0, by, 0, by - hgt)
            g.add_color_stop_rgba(0, *core, al * 1.6 * k); g.add_color_stop_rgba(0.45, *col, al * k); g.add_color_stop_rgba(1, col[0], col[1] * 0.5, 0.0, 0)
            c.set_source(g); c.fill()
    c.set_operator(cairo.OPERATOR_OVER); pat = c.pop_group(); c.set_source(pat); c.paint()
    # ground ring
    for j in range(3):
        ph = (t * 0.9 + j / 3) % 1
        c.save(); c.translate(x, y); c.scale(1, 0.22)
        c.set_source_rgba(*core, (1 - ph) * 0.7 * k); c.set_line_width(10); c.arc(0, 0, (150 + 550 * ph) * s, 0, 6.3); c.stroke(); c.restore()


def embers(c, x, y, s, t, k, col=GOLD_HI, n=60, seed=7):
    if k <= 0: return
    r = random.Random(seed)
    for i in range(n):
        ph = (t * r.uniform(0.25, 0.6) + r.random()) % 1
        ex = x + r.uniform(-380, 380) * s + 30 * math.sin(t * 3 + i); ey = y - ph * 1300 * s
        c.set_source_rgba(*col, (1 - ph) * k); c.arc(ex, ey, r.uniform(3, 8) * s, 0, 6.3); c.fill()


def eye_glow(c, x, y, s, k):
    if k <= 0: return
    for dx in (-38, 38):
        K.glow(c, x + dx * s, y - 800 * s, 70 * s, GOLD_HI, 0.9 * k)


def clock_ring(c, x, y, r, t, k, spin=0.4, col=GOLD):
    if k <= 0: return
    c.save(); c.translate(x, y)
    K.glow(c, 0, 0, r * 1.4, col, 0.25 * k)
    c.set_source_rgba(*col, 0.85 * k); c.set_line_width(max(3, r * 0.025)); c.arc(0, 0, r, 0, 6.3); c.stroke()
    c.set_line_width(max(2, r * 0.012)); c.arc(0, 0, r * 0.86, 0, 6.3); c.stroke()
    c.rotate(t * spin)
    for i in range(60):
        a = i * math.pi / 30; L_ = r * (0.12 if i % 5 == 0 else 0.05)
        c.set_line_width(max(2, r * (0.02 if i % 5 == 0 else 0.008)))
        c.move_to(math.cos(a) * (r * 0.86), math.sin(a) * (r * 0.86)); c.line_to(math.cos(a) * (r * 0.86 - L_), math.sin(a) * (r * 0.86 - L_)); c.stroke()
    c.restore()


def cinzel(c, s_, x, y, size, a=1.0, font="Cinzel Black", fill=None, glow_a=0.5, center=True):
    c.select_font_face(font, 0, 0); c.set_font_size(size)
    xb, _, ew, _, _, _ = c.text_extents(s_); tx = x - (ew / 2 + xb) if center else x
    if glow_a > 0: K.glow(c, x, y - size * 0.35, size * 1.6, GOLD, glow_a * a * 0.5)
    c.move_to(tx + 5, y + 6); c.text_path(s_); c.set_source_rgba(0, 0, 0, 0.7 * a); c.fill()
    c.move_to(tx, y); c.text_path(s_)
    c.set_source_rgba(0.12, 0.06, 0.02, a); c.set_line_width(size * 0.09); c.set_line_join(1); c.stroke_preserve()
    if fill is None:
        g = cairo.LinearGradient(0, y - size * 0.8, 0, y + size * 0.1)
        g.add_color_stop_rgba(0, 1.0, 0.98, 0.85, a); g.add_color_stop_rgba(0.5, 1.0, 0.80, 0.30, a); g.add_color_stop_rgba(1, 0.75, 0.45, 0.10, a)
        c.set_source(g)
    else: c.set_source_rgba(*fill, a)
    c.fill()


def speed_lines(c, cx, cy, t, a=1.0, col=(0, 0, 0), n=140, inner=260):
    r = random.Random(11)
    for i in range(n):
        ang = r.uniform(0, 6.283) + 0.02 * math.sin(t * 20 + i); w = r.uniform(0.004, 0.018)
        r0 = inner + r.uniform(0, 260) + 30 * math.sin(t * 15 + i)
        c.move_to(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0)
        c.line_to(cx + math.cos(ang - w) * 2400, cy + math.sin(ang - w) * 2400); c.line_to(cx + math.cos(ang + w) * 2400, cy + math.sin(ang + w) * 2400)
        c.close_path(); c.set_source_rgba(*col, a * r.uniform(0.5, 1)); c.fill()


def title_card(c, t, a=1.0, big="TOWN...", top="AURA I", mid="In this"):
    c.push_group()
    c.set_source_rgb(0.94, 0.94, 0.92); c.paint()
    # ink sketch of the town + dam in grey
    c.save(); c.translate(0, -120); mountains(c, 1100, (0.62, 0.64, 0.68), seed=5, amp=320); houses(c, 1330, 0, 1.0, lit=0, col=(0.50, 0.52, 0.56)); c.restore()
    c.set_source_rgba(0.42, 0.44, 0.48, 1); c.rectangle(0, 1210, W, 800); c.fill()
    r = random.Random(2)
    for i in range(500):  # hatching
        x = r.uniform(0, W); y = r.uniform(1210, H); c.set_source_rgba(0.2, 0.2, 0.22, 0.25); c.set_line_width(2); c.move_to(x, y); c.line_to(x + 40, y - 25); c.stroke()
    speed_lines(c, W / 2, 760, t, a=0.85, inner=330)
    pop = sm((t - 0.05) / 0.35)
    c.save(); c.translate(W / 2, 1450); c.scale(lerp(1.3, 1.0, pop), lerp(1.3, 1.0, pop)); c.translate(-W / 2, -1450)
    cinzel(c, "\u2014  " + top + "  \u2014", W / 2, 1290, 62, a=pop, font="Cinzel Decorative", glow_a=0)
    cinzel(c, mid, W / 2, 1420, 120, a=pop, font="Cinzel Decorative", glow_a=0)
    cinzel(c, big, W / 2, 1600, 190, a=pop, glow_a=0.2)
    c.restore()
    pat = c.pop_group(); c.set_source(pat); c.paint_with_alpha(a)


# ---------------------------------------------------------------- characters
def who_char(c, x, y, s, t, kind, who, **kw): K.char(c, x, y, s, t, kind=kind, who=who, **kw)
def ravi(c, x, y, s, t, **kw): who_char(c, x, y, s, t, "oldman", "ravi", **kw)
def kid(c, x, y, s, t, **kw): who_char(c, x, y, s, t, "kabir", "kid", **kw)


def stick(c, x, y, s, a=1.0):
    c.set_source_rgba(0.35, 0.22, 0.12, a); c.set_line_width(14 * s); c.set_line_cap(1)
    c.move_to(x, y); c.line_to(x - 10 * s, y - 380 * s); c.stroke()
    c.arc(x - 10 * s, y - 395 * s, 22 * s, 3.3, 6.1); c.stroke()


# ---------------------------------------------------------------- shots
def shot_town(c, t, p):
    l = K.T("town")
    c.save(); z = lerp(1.0, 1.12, p); K.cam(c, z, W / 2, 1150)
    night(c, t); mountains(c, 1080, seed=3); houses(c, 1350, t); ground(c, 1350)
    r = random.Random(4)
    cols = [(1, 0.4, 0.3), (0.4, 1, 0.6), (0.5, 0.7, 1), (1, 0.9, 0.3), (0.9, 0.5, 1)]
    for i in range(14):  # tiny people with small coloured power glows
        x = 60 + i * 72 + r.uniform(-15, 15); y = 1480 + r.uniform(0, 160); col = cols[i % 5]
        K.glow(c, x, y - 60, 60 + 15 * math.sin(t * 3 + i), col, 0.55)
        c.set_source_rgb(0.08, 0.08, 0.15); c.arc(x, y - 75, 14, 0, 6.3); c.fill(); c.rectangle(x - 13, y - 62, 26, 60); c.fill()
    c.restore()
    K.vignette(c, 0.55)
    if t < 2.1: title_card(c, t, a=1 - sm((t - 1.6) / 0.45))


def shot_useless(c, t, p):
    c.save(); K.cam(c, 1.0, lerp(470, 610, p), 1100)
    night(c, t, moon=(900, 260)); houses(c, 1240, t, seed=6); ground(c, 1240, (0.10, 0.12, 0.22))
    xs = [230, 540, 850]
    # 1: glowing nose (lamp guy)
    who_char(c, xs[0], 1700, 0.78, t, "arjun", "x1", emotion="smile")
    K.glow(c, xs[0] + 4, 1700 - 0.78 * 745, 55 + 10 * math.sin(t * 8), (1, 0.4, 0.3), 0.9)
    # 2: tiny flame on a finger
    who_char(c, xs[1], 1700, 0.78, t, "villager", "x2", emotion="neutral", arm_out=0.8)
    hx, hy = K.hand_r(xs[1], 1700, 0.78, 0.8); fl = 0.8 + 0.2 * math.sin(t * 20)
    K.glow(c, hx, hy - 25, 45, (1, 0.6, 0.2), 0.8); c.set_source_rgba(1, 0.75, 0.25, 0.95)
    c.move_to(hx - 9, hy - 6); c.curve_to(hx - 10, hy - 30 * fl, hx, hy - 40 * fl, hx, hy - 48 * fl); c.curve_to(hx, hy - 40 * fl, hx + 10, hy - 30 * fl, hx + 9, hy - 6); c.fill()
    # 3: floats 2 cm
    f = 18 + 6 * math.sin(t * 3)
    c.set_source_rgba(0, 0, 0, 0.35); c.save(); c.translate(xs[2], 1705); c.scale(1, 0.2); c.arc(0, 0, 110, 0, 6.3); c.restore(); c.fill()
    who_char(c, xs[2], 1700 - f, 0.78, t, "meera", "x3", emotion="smile")
    K.sparkles(c, xs[2], 1700 - f, t, n=10, rad=90, col=(0.7, 0.8, 1), a=0.7)
    c.restore(); scene_grade(c, (0.75, 0.80, 1.0)); K.vignette(c, 0.5)


def shot_ravi(c, t, p):
    l = K.T("ravi"); k1 = sm((t - (l["start"] + 1.9)) / 0.4)
    c.save(); K.cam(c, lerp(1.25, 1.5, p), 540, 1080)
    night(c, t, moon=(300, 360)); houses(c, 1300, t, seed=8, lit=0.8); ground(c, 1300, (0.08, 0.10, 0.18))
    clock_ring(c, 540, 1000, 360, t, 0.6 * k1 * (0.7 + 0.3 * math.sin(t * 4)), spin=0.2)
    ravi(c, 540, 1700, 0.95, t, emotion="neutral", look=-0.2)
    stick(c, 540 + 175, 1700, 0.95)
    # a falling leaf that freezes for one second
    lt = t - l["start"]; lf = 0 if 2.4 < lt < 3.4 else 1
    ly = 650 + 160 * ((lt if lt < 2.4 else lt - 1.0) % 4)
    c.set_source_rgba(0.95, 0.6, 0.2, 0.9); c.save(); c.translate(380 + 30 * math.sin(lt * 2), ly); c.rotate(lt * 2 * lf); c.scale(1, 0.5); c.arc(0, 0, 22, 0, 6.3); c.restore(); c.fill()
    c.restore(); scene_grade(c, (0.70, 0.78, 1.0)); K.vignette(c, 0.6)


def shot_laugh(c, t, p):
    c.save(); K.cam(c, lerp(1.0, 1.08, p), 540, 1150)
    night(c, t, moon=(160, 300)); houses(c, 1250, t, seed=9); ground(c, 1250, (0.10, 0.12, 0.22))
    ravi(c, 880, 1560, 0.62, t, emotion="sad", look=-0.5); stick(c, 880 + 115, 1560, 0.62)
    bob = lambda i: 10 * abs(math.sin(t * 9 + i))
    who_char(c, 170, 1820 - bob(0), 0.85, t, "dad", "crowd", emotion="smile", arm_out=0.9, look=0.6)
    who_char(c, 420, 1850 - bob(1), 0.9, t, "villager", "crowd2", emotion="smile", look=0.6)
    who_char(c, 640, 1880 - bob(2), 0.8, t, "teacher", "crowd3", emotion="smile", arm_l=0.7, look=0.5)
    for i, (hx, hy) in enumerate([(120, 1000), (430, 950), (690, 1050)]):  # "HA" bubbles
        k = sm((t - K.T("laugh")["start"] - 0.4 - i * 0.2) / 0.2)
        if k > 0: cinzel(c, "HA!", hx, hy - 10 * math.sin(t * 9 + i), 70 * k, a=k, fill=(1, 1, 1), glow_a=0)
    c.restore(); scene_grade(c, (0.78, 0.82, 1.0)); K.vignette(c, 0.5)


def dam_scene(c, t, crack, burst, z=1.0, fy=900):
    c.save(); K.cam(c, z, 540, fy)
    night(c, t, moon=(860, 250), h=1100)
    K.glow(c, 540, 700, 500, (0.6, 0.7, 1), 0.2 * (1 if (t * 3) % 2.3 < 0.08 else 0))
    mountains(c, 980, (0.07, 0.10, 0.22), seed=12, amp=380)
    # dam wall
    c.move_to(330, 700); c.line_to(750, 700); c.line_to(800, 1010); c.line_to(280, 1010); c.close_path()
    g = cairo.LinearGradient(0, 700, 0, 1010); g.add_color_stop_rgb(0, 0.55, 0.58, 0.65); g.add_color_stop_rgb(1, 0.30, 0.32, 0.40); c.set_source(g); c.fill()
    c.set_source_rgba(0.2, 0.22, 0.3, 0.8); c.set_line_width(3)
    for yy in range(730, 1010, 40): c.move_to(320, yy); c.line_to(770, yy); c.stroke()
    if crack > 0:
        r = random.Random(21); c.set_source_rgb(0.05, 0.05, 0.08); c.set_line_width(7)
        for j in range(4):
            x, y = 540 + r.uniform(-80, 80), 720; c.move_to(x, y)
            for s_ in range(int(8 * crack)): x += r.uniform(-45, 45); y += 36; c.line_to(x, y)
            c.stroke()
    if burst > 0:
        r = random.Random(5)
        for i in range(160):
            ph = (t * 1.3 + r.random()) % 1; ang = r.uniform(-0.6, 0.6) + math.pi / 2
            sp = r.uniform(200, 700) * burst
            x = 540 + r.uniform(-140, 140) + math.cos(ang) * sp * ph; y = 820 + math.sin(ang) * sp * ph * 0.6 - 260 * ph * (1 - ph) * 2
            c.set_source_rgba(0.8, 0.92, 1, 0.85 * (1 - ph)); c.arc(x, y, r.uniform(5, 16), 0, 6.3); c.fill()
        water_wall(c, t, lerp(1050, 820, burst), x0=200, x1=880, a=burst)
    houses(c, 1500, t, s=1.1, seed=13); ground(c, 1500)
    c.restore()


def shot_dam(c, t, p):
    l = K.T("dam"); k = sm((t - (l["start"] + 1.1)) / 0.6)
    K.shake(c, t, l["start"] + 1.1, amp=22 * k)
    dam_scene(c, t, crack=sm((t - l["start"] - 0.5) / 0.8), burst=k, z=lerp(1.0, 1.15, p))
    scene_grade(c, (0.80, 0.85, 1.0)); rain(c, t, a=0.3); K.vignette(c, 0.55)
    if (t - l["start"]) % 1.7 < 0.06: K.flash(c, t, t, col=(0.8, 0.9, 1), dur=0.1, a=0.6)


def shot_kid(c, t, p):
    c.save(); K.cam(c, lerp(1.0, 1.15, p), 540, 1150)
    night(c, t, moon=None); houses(c, 1420, t, seed=14, s=1.0)
    water_wall(c, t, lerp(700, 420, p))
    ground(c, 1420, (0.08, 0.10, 0.18))
    kid(c, 540, 1880, 1.05, t, emotion="shock", walk=1.0, arm_out=0.0, sweat=1.0)
    c.restore(); scene_grade(c, (0.75, 0.82, 1.0)); rain(c, t, a=0.4); K.shake(c, t, t - 0.1, amp=6); K.vignette(c, 0.6)


def aura_k(t):
    l = K.T("aura"); return sm((t - 18.95) / 1.0) * 0.7 + 0.3 * sm((t - (l["end"] - 0.6)) / 0.4)


def shot_aura(c, t, p):
    l = K.T("aura"); k = aura_k(t)
    z = lerp(1.0, 1.45, sm(p)); fy = lerp(1150, 860, sm(p))
    c.save(); K.shake(c, t, l["end"] - 0.6, amp=26 * sm((t - (l["end"] - 0.6)) / 0.1) * (1 - sm((t - l["end"]) / 0.5)))
    K.cam(c, z, 540, fy)
    night(c, t, moon=None); water_wall(c, t, 300, a=0.9)
    ground(c, 1600, (0.05, 0.07, 0.13))
    scene_grade(c, (0.55, 0.62, 0.95))
    speed_lines(c, 540, 900, t, a=0.18 * k, col=GOLD_HI, n=80, inner=500)
    aura(c, 540, 1720, 1.0, t, k)
    st = sm((t - 19.0) / 0.4)
    if st < 1: stick(c, 540 + 185 + 120 * st, 1720 - 60 * st, 1.0, a=1 - st)  # the stick drops
    ravi(c, 540, 1720, 1.0, t, emotion="angry" if t > l["start"] - 0.2 else "neutral", light=1.0)
    # gold rim on Ravi
    c.set_operator(cairo.OPERATOR_ADD); K.glow(c, 540, 1100, 420, GOLD, 0.18 * k); c.set_operator(cairo.OPERATOR_OVER)
    eye_glow(c, 540, 1720, 1.0, sm((t - (l["end"] - 0.7)) / 0.3))
    embers(c, 540, 1720, 1.0, t, k)
    c.restore(); K.vignette(c, 0.6)
    K.flash(c, t, l["end"] - 0.6, col=(1, 0.95, 0.8), dur=0.25, a=0.9)


def frozen_world(c, t, z=1.0, fx=540, fy=1150):
    c.save(); K.cam(c, z, fx, fy)
    night(c, 0, moon=None); houses(c, 1420, 0, seed=14, lit=0.6)
    water_wall(c, 0, 420, frozen=True)
    ground(c, 1420, (0.08, 0.10, 0.18))
    kid(c, 300, 1800, 0.85, 17.5, emotion="shock", walk=0.8, sweat=1.0)
    c.restore()
    # desaturate everything frozen
    c.set_operator(cairo.OPERATOR_HSL_SATURATION); c.set_source_rgb(0.5, 0.5, 0.5); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    scene_grade(c, (0.72, 0.80, 0.95)); rain(c, 3.0, a=0.6, frozen=True)


def shot_frozen(c, t, p):
    l = K.T("frozen")
    frozen_world(c, t, z=lerp(1.05, 1.0, p))
    clock_ring(c, 540, 620, 380, 0, 0.9)
    c.save(); K.cam(c, lerp(1.05, 1.0, p), 540, 1150)
    x = lerp(900, 660, p)
    aura(c, x, 1860, 0.8, t, 0.35); ravi(c, x, 1860, 0.8, t, emotion="neutral", walk=0.7, look=-0.6); embers(c, x, 1860, 0.8, t, 0.4, n=25)
    c.restore(); K.vignette(c, 0.6)
    K.flash(c, t, K.BOUNDS[[b[0] for b in K.BOUNDS].index("frozen")][1], col=(1, 1, 1), dur=0.2, a=0.9)


def shot_stack(c, t, p):
    l = K.T("stack"); q = sm((t - l["start"]) / (l["end"] - l["start"] + 0.3))
    frozen_world(c, t, z=1.0)
    clock_ring(c, 540, 600, 380, t, 0.95, spin=2 + 20 * q)
    n = int(1 + 2999 * q ** 2.2)
    cinzel(c, f"{n:,}", 540, 660, 150, glow_a=0.6)
    for i in range(5):  # afterimage Ravis carrying people out
        ph = ((t * 0.7) + i / 5) % 1; x = lerp(1150, -150, ph); s = 0.7
        c.save(); c.push_group()
        ravi(c, x, 1850, s, t, walk=1.0, emotion="angry", arm_out=0.3)
        who_char(c, x + 90, 1700, 0.45, t, ["villager", "meera", "dad", "teacher", "arjun"][i], f"c{i}", emotion="shock")
        pat = c.pop_group(); c.set_source(pat); c.paint_with_alpha(0.25 + 0.75 * (1 - abs(ph - 0.5) * 2))
        c.restore()
        aura(c, x, 1850, s * 0.6, t, 0.25)
    K.vignette(c, 0.6)


def shot_hill(c, t, p):
    l = K.T("hill")
    c.save(); K.cam(c, lerp(1.35, 1.0, sm(p)), 540, lerp(1250, 1100, p))
    night(c, t, moon=(820, 260)); mountains(c, 1000, seed=30)
    houses(c, 1350, t, seed=31, lit=0.3); water_wall(c, t, lerp(1150, 1020, p), a=0.95)
    # hill
    c.move_to(-200, 1500); c.curve_to(200, 1250, 700, 1200, W + 200, 1380); c.line_to(W + 200, H + 200); c.line_to(-200, H + 200); c.close_path()
    c.set_source_rgb(0.06, 0.12, 0.14); c.fill()
    r = random.Random(40); kinds = ["villager", "meera", "dad", "teacher", "arjun", "tara", "kabir"]
    for i in range(16):  # the whole town, safe
        x = 80 + i * 60 + r.uniform(-15, 15); y = 1440 - 0.12 * (x - 500) + r.uniform(0, 40)
        who_char(c, x, y, 0.22, t, kinds[i % 7], f"h{i}", emotion=["shock", "smile"][i % 2], look=-0.4)
    aura(c, 840, 1900, 0.62, t, 0.25 * (1 - p)); ravi(c, 840, 1900, 0.62, t, emotion="smile", look=-0.5); stick(c, 840 + 110, 1900, 0.62)
    c.restore(); scene_grade(c, (0.80, 0.85, 1.0)); K.vignette(c, 0.55)


def shot_who(c, t, p):
    c.save(); K.cam(c, lerp(1.6, 1.75, p), 540, 1000)
    night(c, t, moon=(860, 380)); ground(c, 1500, (0.06, 0.12, 0.14))
    K.glow(c, 900, 800, 700, GOLD, 0.35)
    kid(c, 460, 1700, 1.0, t, emotion="shock" if p < 0.5 else "smile", look=0.8)
    c.restore(); scene_grade(c, (0.85, 0.85, 1.0)); K.vignette(c, 0.6)


def shot_end(c, t, p):
    l = K.T("end"); te = l["end"] + 0.35; k_end = sm((t - te) / 0.5)
    c.save(); K.cam(c, lerp(1.55, 1.75, p), 540, 960)
    night(c, t, moon=(200, 420)); ground(c, 1500, (0.06, 0.12, 0.14))
    k = 0.45 + 0.55 * sm((t - (l["end"] - 0.5)) / 0.5)
    aura(c, 540, 1750, 1.0, t, k); ravi(c, 540, 1750, 1.0, t, emotion="smile" if t < l["end"] - 0.4 else "angry", look=0.15)
    eye_glow(c, 540, 1750, 1.0, sm((t - (l["end"] - 0.3)) / 0.2)); embers(c, 540, 1750, 1.0, t, k)
    c.restore(); K.vignette(c, 0.6)
    K.flash(c, t, l["end"] - 0.3, col=(1, 0.95, 0.8), dur=0.25, a=0.8)
    if k_end > 0:  # end card
        c.set_source_rgba(0.02, 0.02, 0.06, 0.82 * k_end); c.paint()
        speed_lines(c, W / 2, 820, t, a=0.35 * k_end, col=GOLD, n=90, inner=380)
        s = lerp(1.25, 1.0, sm((t - te) / 0.35))
        c.save(); c.translate(W / 2, 860); c.scale(s, s); c.translate(-W / 2, -860)
        cinzel(c, "AURA  I", W / 2, 860, 200, a=k_end, glow_a=0.9)
        c.restore()
        cinzel(c, "THE ONE-SECOND MAN", W / 2, 1010, 62, a=sm((t - te - 0.3) / 0.4), font="Cinzel Decorative", glow_a=0.2)
        cinzel(c, "Follow for AURA II", W / 2, 1360, 70, a=sm((t - te - 0.7) / 0.4), fill=(1, 1, 1), glow_a=0)


# ---------------------------------------------------------------- captions: 1-2 gold words at a time
KEYW = {"ONE", "POWER.", "USELESS.", "STOP", "TIME.", "SECOND.", "SECOND?", "DAM", "BROKE.", "NEED.", "THOUSAND", "TIMES.", "HILL.", "YOU?", "AGAIN."}
GROUPS = []
for l in K.L:
    words = l["text"].replace("...", "\u2026 ").split()
    dur = l["end"] - l["start"]; wts = [len(w) + (4 if w[-1] in ".,?!\u2026" else 1) for w in words]; tot = sum(wts); acc = l["start"]
    cur = []; c0 = acc
    for w, wt in zip(words, wts):
        if not cur: c0 = acc
        cur.append(w); acc += dur * wt / tot
        if len(cur) == 2 or w[-1] in ".,?!\u2026" or len(w) > 6:
            GROUPS.append((c0, acc, " ".join(cur))); cur = []
    if cur: GROUPS.append((c0, acc, " ".join(cur)))


def captions(c, t):
    for i, (a0, a1, txt) in enumerate(GROUPS):
        nxt = GROUPS[i + 1][0] if i + 1 < len(GROUPS) else a1 + 0.4
        if a0 <= t < min(nxt, a1 + 0.5):
            u = txt.upper().replace("\u2026", "...")
            key = any(w.strip("…") in KEYW or w in KEYW for w in u.split())
            pop = sm((t - a0) / 0.12); s = lerp(1.35, 1.0, pop)
            size = 128 if key else 104
            c.save(); c.translate(W / 2, 1480); c.scale(s, s); c.translate(-W / 2, -1480)
            c.select_font_face("Cinzel Black", 0, 0); c.set_font_size(size)
            while c.text_extents(u)[2] > 760: size -= 6; c.set_font_size(size)
            cinzel(c, u, W / 2, 1480, size, a=pop, glow_a=0.55 if key else 0.25)
            c.restore()


def subs(c, t):
    if t < 1.9: return
    if t > K.T("end")["end"] + 0.3: return
    captions(c, t)


K.subtitles = subs
K.SHOTS.update(town=shot_town, useless=shot_useless, ravi=shot_ravi, laugh=shot_laugh, dam=shot_dam, kid=shot_kid,
               aura=shot_aura, frozen=shot_frozen, stack=shot_stack, hill=shot_hill, who=shot_who, end=shot_end)
K.HARD_CUTS |= {"dam", "aura", "frozen", "who"}
K.bounds({"aura": 18.9})
K.TOTAL = K.TOTAL

if __name__ == "__main__":
    K.main()
