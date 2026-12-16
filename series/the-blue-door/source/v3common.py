"""The Blue Door in the v3 style: golden-hour town, glowing room of lost things, acting characters."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
from v3kit import W, H, sm, lerp, cam, keys, shake, vignette, tint, glow, ftext
import bluedoor as B
import cairocffi as cairo

GOLD_L = (1, 0.85, 0.45)
BLUE_L = (0.45, 0.75, 1.0)


def golden_town(c, t, door_open=0.0, glowa=1.0, sign=True):
    """The town at golden hour: the blue door glowing in its stone wall."""
    B.town(c, t, door_open=door_open, glowa=glowa)
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.70, 0.62, 1.0); g.add_color_stop_rgb(0.45, 1.0, 0.82, 0.78); g.add_color_stop_rgb(1, 1.0, 0.80, 0.62)
    c.set_source(g); c.paint(); c.restore()
    glow(c, 860, 260, 520, (1, 0.8, 0.45), 0.35)
    if sign:  # a chalk warning next to the door
        c.save(); c.translate(810, 1150); c.rotate(0.06)
        c.set_source_rgb(0.28, 0.22, 0.25); c.rectangle(-100, -55, 200, 110); c.fill()
        c.set_source_rgb(0.55, 0.40, 0.30); c.set_line_width(6); c.rectangle(-100, -55, 200, 110); c.stroke()
        c.select_font_face("Luckiest Guy"); c.set_font_size(36); c.set_source_rgb(1, 0.95, 0.9)
        for i, s_ in enumerate(("DO NOT", "OPEN!")):
            e = c.text_extents(s_); c.move_to(-e[4] / 2, -8 + i * 42); c.show_text(s_)
        c.restore()


def room(c, t, dim=0.0, shelf=1.0, rays=1.0):
    """The room of lost things, warm and glowing, with drifting dust."""
    B.lost_room(c, t, dim=dim, shelf_a=shelf)
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.85, 0.70, 0.95); g.add_color_stop_rgb(0.6, 1.0, 0.78, 0.55); g.add_color_stop_rgb(1, 0.95, 0.55, 0.45)
    c.set_source(g); c.paint(); c.restore()
    glow(c, W / 2, 500, 900, (1, 0.85, 0.45), 0.25)
    for i in range(6):
        x = 120 + i * 180 + 40 * math.sin(t * 0.3 + i)
        c.set_source_rgba(1, 0.92, 0.6, 0.06 * rays); c.move_to(x, -100); c.line_to(x + 90, -100); c.line_to(x + 300, H); c.line_to(x + 160, H); c.close_path(); c.fill()
    dust(c, t, a=0.7 * (1 - dim))
    if dim > 0: tint(c, (0.08, 0.05, 0.18), 0.5 * dim)


def dust(c, t, a=0.7, col=(1, 0.9, 0.6)):
    for i in range(45):
        x = (i * 157 + 30 * math.sin(t * 0.5 + i)) % W; y = ((i * 263) - t * (18 + i % 25)) % H
        glow(c, x, y, 12, col, a * (0.25 + 0.3 * math.sin(t * 2.5 + i)))


def meera(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="meera", who="meera", **kw)
def kabir(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="kabir", who="kabir", **kw)


def mom_light(c, x, y, s, t, a=1.0, **kw):
    B.light_person(c, x, y, s, "mom", a, t, talk=K.talk("mom", t), **kw)


def lumo(c, x, y, s, t, emotion="happy", a=1.0):
    B.lumo(c, x, y, s, t, emotion=emotion, talk=K.talk("lumo", t), a=a)


def music_box(c, x, y, s, t, lid=1.0, notes=True): B.music_box(c, x, y, s, t, lid=lid, notes=notes)
def item(c, kind, x, y, s, t): B.item(c, kind, x, y, s, t)
def door(c, cx, by, s, t, open_k=0.0, glowa=1.0, inside=False): B.blue_door(c, cx, by, s, t, open_k=open_k, glowa=glowa, inside=inside)


def gold_wash(c, k):
    if k > 0: tint(c, (1, 0.8, 0.4), 0.25 * k)


def end_q(c, t, p, question, big, small, follow="Follow so you don't miss it", art=None, split=0.5):
    """Cliffhanger question over the current shot, then the end card."""
    if p < split:
        c.select_font_face("Luckiest Guy"); c.set_font_size(96); wq = c.text_extents(question)[4]
        size = 96 * min(1.0, 960 / max(1, wq))
        ftext(c, question, W / 2, 330, size, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.15, 0.45), sw=16 * size / 96, a=sm(p * 6))
    else:
        c.push_group(); K.end_card(c, t, (p - split) / (1 - split), big, small, follow=follow, art=art); pat = c.pop_group()
        c.set_source(pat); c.paint_with_alpha(sm((p - split) / 0.12))


def art_door(c, t):
    B.blue_door(c, 0, 520, 0.6, t, open_k=0.25)


SFX = None


def fx():
    import bluedoor as BD
    return BD
