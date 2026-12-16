"""Shadow Strike in the v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
from v3kit import W, H, sm, lerp, cam, keys, shake, vignette, tint, glow, ftext
import shadowkit as S
import minutethief as M
import hd2d
import cairocffi as cairo

if "mayor" not in hd2d.PEOPLE:
    hd2d.PEOPLE["mayor"] = dict(hd2d.PEOPLE["headmaster"], shirt=(0.25, 0.35, 0.65))
SH = S.SH
GOLD = (1, 0.85, 0.35)


def grade(c, top=(0.95, 0.88, 1.0), mid=(1.0, 0.94, 0.90), low=(1.0, 0.95, 0.85)):
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(0.5, *mid); g.add_color_stop_rgb(1, *low)
    c.set_source(g); c.rectangle(-600, -600, W + 1200, H + 1200); c.fill(); c.restore()


def fill(c, col):
    c.set_source_rgb(*col); c.rectangle(-600, -600, W + 1200, H + 1200); c.fill()


def town(c, t, minutes=8 * 60, wilt=0.0):
    fill(c, (0.6, 0.8, 0.55)); S.set_town(c, t, 0, minutes=minutes, wilt=wilt); grade(c)
    glow(c, 860, 260, 500, (1, 0.8, 0.45), 0.3)


def home(c, t): fill(c, (0.6, 0.8, 0.55)); S.set_home(c, t, 0); grade(c); glow(c, 860, 260, 500, (1, 0.8, 0.45), 0.3)
def bank(c, t, open_k=1.0): fill(c, (0.85, 0.78, 0.66)); S.set_bank(c, t, 0, open_k=open_k); grade(c)
def vault(c, t): S.set_vault(c, t, 0); grade(c, top=(0.85, 0.85, 1.0), mid=(1, 0.95, 0.9), low=(0.95, 0.9, 0.85))
def wall(c, t): fill(c, (0.86, 0.80, 0.70)); S.set_wall(c, t, 0); grade(c)


def night(c, t, lamps=1.0):
    S.set_night(c, t, 0, lamps=lamps); grade(c, top=(0.85, 0.75, 1.0), mid=(1.0, 0.85, 0.95), low=(1.0, 0.85, 0.80))


def alley(c, t, gold=True, light=0.0):
    fill(c, (0.22, 0.18, 0.36)); S.set_alley(c, t, 0, gold=gold, light=0)
    glow(c, 540, 650, 500, (0.7, 0.55, 1.0), 0.25)
    if light > 0:
        glow(c, 540, 1000, 300 + 1300 * light, (1, 0.95, 0.75), 0.85 * light)


def ch(c, x, y, s, t, kind, who=None, **kw): K.char(c, x, y, s, t, kind=kind, who=who or kind, **kw)
def meera(c, x, y, s, t, **kw): ch(c, x, y, s, t, "meera", **kw)
def stark(c, x, y, s, t, **kw): ch(c, x, y, s, t, "stark", **kw)
def mayor(c, x, y, s, t, **kw): ch(c, x, y, s, t, "mayor", **kw)
def oldman(c, x, y, s, t, **kw): ch(c, x, y, s, t, "oldman", **kw)


def stranger(c, x, y, s, t, fade=0.0, **kw):
    glow(c, x, y - 500 * s, 420 * s, (0.6, 0.45, 1.0), 0.35)
    c.push_group(); K.char(c, x, y, s, t, kind="stranger", who="stranger", **kw); pat = c.pop_group()
    c.set_source(pat); c.paint_with_alpha(1 - fade)


def flat_shadow(c, x, y, s, kind, t, a=0.45, **kw): S.shadow_of(c, x, y, s, kind, t, flat=True, a=a, **kw)


def walking_shadow(c, x, y, s, kind, t, a=0.9, walk=0.0, eyes=True, **kw):
    S.standing_shadow(c, x, y, s, kind, t, a=a, walk=walk, eyes=eyes, **kw)


def shadow_crowd(c, t, y=1560, s=0.5, n=8, walk=0.0, drift=0.0, a=0.85, x0=90, dx=125):
    kinds = ["villager", "teacher", "dad", "mom", "arjun", "villager", "kaal", "mom", "teacher", "dad"]
    for i in range(n):
        S.standing_shadow(c, x0 + i * dx + drift, y + (i % 2) * 20, s * (0.95 + 0.05 * (i % 3)), kinds[i % len(kinds)], t + i * 0.4, a=a, walk=walk)


def note(c, x, y, s, lines, a=1.0, rot=-0.04): M.paper_note(c, x, y, s, lines, a=a, rot=rot)


def end_q(c, t, p, question, big, small, follow="Follow so you don't miss it", art=None, split=0.55):
    if p < split:
        c.select_font_face("Luckiest Guy"); c.set_font_size(96); wq = c.text_extents(question)[4]
        size = 96 * min(1.0, 960 / max(1, wq))
        ftext(c, question, W / 2, 330, size, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.1, 0.4), sw=16 * size / 96, a=sm(p * 6))
    else:
        c.push_group(); K.end_card(c, t, (p - split) / (1 - split), big, small, follow=follow, art=art); pat = c.pop_group()
        c.set_source(pat); c.paint_with_alpha(sm((p - split) / 0.12))


def subs_until_card(scene, split):
    l = K.T(scene); st = l["start"] - 0.3
    K.SUBS_UNTIL[scene] = st + split * (K.TOTAL - st)


def art_shadow(c, t):
    S.standing_shadow(c, -120, 560, 0.55, "meera", t, a=0.95)
    S.standing_shadow(c, 150, 560, 0.62, "stranger", t, a=0.95)
