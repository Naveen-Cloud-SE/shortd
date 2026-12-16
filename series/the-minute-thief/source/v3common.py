"""The Minute Thief in the v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
from v3kit import W, H, sm, lerp, cam, keys, shake, vignette, tint, glow, ftext
import minutethief as M
import bluedoor as B
import cairocffi as cairo

JAR = (1, 0.85, 0.45)
STARK_WHO = ["stark"]


def grade(c, top=(0.75, 0.72, 1.0), mid=(1.0, 0.88, 0.85), low=(1.0, 0.85, 0.70)):
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(0.5, *mid); g.add_color_stop_rgb(1, *low)
    c.set_source(g); c.rectangle(-600, -600, W + 1200, H + 1200); c.fill(); c.restore()


def town_day(c, t, minutes=5 * 60 + 57, jitter=0.0, wilt=0.0, gold=1.0):
    M.clock_town(c, t, minutes=minutes, jitter=jitter, wilt=wilt)
    if gold: grade(c, top=(0.80, 0.70, 1.0), mid=(1.0, 0.86, 0.80), low=(1.0, 0.92, 0.75))
    glow(c, 860, 260, 520, (1, 0.8, 0.45), 0.3 * gold)


def town_night(c, t, minutes=6 * 60 - 12, jitter=1.0):
    M.night_tower_town(c, t, minutes, jitter)
    grade(c, top=(0.85, 0.75, 1.0), mid=(1.0, 0.85, 0.95), low=(1.0, 0.85, 0.80))


def shop_out(c, t, window_glow=1.0):
    M.shop_outside(c, t, window_glow=window_glow)
    grade(c, top=(0.85, 0.75, 1.0), mid=(1.0, 0.88, 0.9), low=(1.0, 0.85, 0.8))
    glow(c, 420, 950, 500, JAR, 0.3 * window_glow)


def shop_in(c, t, dim=0.0):
    M.shop_inside(c, t, dim=0)
    grade(c, top=(0.95, 0.78, 0.85), mid=(1.0, 0.85, 0.70), low=(0.95, 0.75, 0.60))
    for row, y in enumerate((620, 900, 1180)):
        glow(c, W / 2, y - 60, 700, JAR, 0.12)
    if dim > 0: tint(c, (0.10, 0.06, 0.22), dim)


def tara_room(c, t):
    c.set_source_rgb(0.80, 0.84, 1.0); c.rectangle(-600, -600, W + 1200, 1950); c.fill()
    c.set_source_rgb(0.90, 0.70, 0.52); c.rectangle(-600, 1340, W + 1200, 1200); c.fill()
    M.tara_room(c, t); grade(c, top=(0.80, 0.72, 1.0), mid=(1.0, 0.88, 0.95), low=(1.0, 0.85, 0.75))


def stark(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="stark", who=STARK_WHO[0], **kw)
def meera(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="meera", who="meera", **kw)
def kaal(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="kaal", who="kaal", **kw)
def tara(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="tara", who="tara", **kw)
def teacher(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="teacher", who="teacher", **kw)


def tower_cu(c, t, p, minutes, jitter=1.5, night=False, z0=2.4, z1=2.8):
    c.save(); cam(c, lerp(z0, z1, sm(p)), W / 2, 590, slack=0)
    (town_night if night else town_day)(c, t, minutes=minutes, jitter=jitter)
    c.restore()


def big_label(c, s_, y, p, col=(1, 0.35, 0.35), size=110, t0=0.2):
    k = sm((p - t0) * 5)
    ftext(c, s_, W / 2, y, size, font="Luckiest Guy", fill=col, stroke=(0.25, 0.05, 0.1), sw=16, a=k)


def jar_burst(c, t, x, y, k, n=30):
    for i in range(n):
        a = i * 2.399; r = 600 * k * (0.4 + 0.6 * ((i * 37) % 10) / 10)
        px, py = x + math.cos(a) * r, y + math.sin(a) * r - 300 * k * k
        glow(c, px, py, 26, JAR, (1 - k) * 0.9 + 0.1)


def end_q(c, t, p, question, big, small, follow="Follow so you don't miss it", art=None, split=0.55):
    if p < split:
        c.select_font_face("Luckiest Guy"); c.set_font_size(96); wq = c.text_extents(question)[4]
        size = 96 * min(1.0, 960 / max(1, wq))
        ftext(c, question, W / 2, 330, size, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.15, 0.45), sw=16 * size / 96, a=sm(p * 6))
    else:
        c.push_group(); K.end_card(c, t, (p - split) / (1 - split), big, small, follow=follow, art=art); pat = c.pop_group()
        c.set_source(pat); c.paint_with_alpha(sm((p - split) / 0.12))


def art_clock(c, t):
    glow(c, 0, 300, 300, JAR, 0.5)
    M.clock_face(c, 0, 300, 150, 6 * 60 - 3 + t * 2, t=t)
    M.jar(c, 220, 560, 0.9, t, "3 MIN")
    M.jar(c, -220, 560, 0.9, t + 1, "1 MIN")


def subs_until_card(scene, split):
    l = K.T(scene); st = l["start"] - 0.3
    K.SUBS_UNTIL[scene] = st + split * (K.TOTAL - st)
