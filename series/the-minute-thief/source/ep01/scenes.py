"""The Minute Thief, Part 1"""
import sys, math
sys.path.insert(0, "/home/claude/bluedoor")
sys.path.insert(0, "/home/claude/tools")
from minutethief import *
from common import face, kids_wide


def fx_bell(sr, base=196.0, dur=3.0):
    tt = np.arange(int(dur * sr)) / sr; x = np.zeros_like(tt)
    for f, a, d in ((base, 1, 1.2), (base * 2.0, 0.6, 1.8), (base * 2.4, 0.4, 2.5), (base * 3.0, 0.25, 3.2)):
        x += a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d)
    return x / 2.2


FX["bell"] = fx_bell


def town_cu(c, t, zoom=1.3, fy=900, **kw):
    c.save(); camera(c, zoom, W / 2, fy); clock_town(c, t, **kw); c.restore(); haze(c, 0.12)


def tower(c, p, t, d):
    c.save(); camera(c, 2.6 - 0.5 * ease(p), W / 2, 590)
    clock_town(c, t, minutes=6 * 60 - 3 * ease(seg(p, 0.1, 0.7)), jitter=1.0)
    c.restore()
    text(c, "5:57", W / 2, 1240, 130, (1, 0.3, 0.3), seg(p, 0.5, 0.65), stroke=16)


def noticed(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p, W / 2, 1100)
    clock_town(c, t)
    person(c, 300, 1800, 0.78, "kabir", emotion="neutral", look=1, blink_seed=0.8)
    person(c, 800, 1805, 0.76, "meera", emotion="smile", look=-1, blink_seed=0.3)
    c.restore()


def watch(c, p, t, d):
    c.save(); camera(c, 1.9, W / 2, 560); clock_town(c, t, jitter=0.5); c.restore()
    k = ease(seg(p, 0, 0.3))
    wrist(c, 640 + 400 * (1 - k), 1480, 1.25, t, 6 * 60)
    text(c, "WATCH 6:00", 800, 1180, 64, (0.3, 0.85, 0.4), seg(p, 0.3, 0.45), stroke=12)
    text(c, "TOWER 5:57", W / 2, 960, 64, (1, 0.3, 0.3), seg(p, 0.55, 0.7), stroke=12)


def tired(c, p, t, d):
    town_cu(c, t)
    face(c, p, "meera", "smile", look=-0.4, arm_out=0.35, arm_l=0.35, sweat=0.0)


def next_(c, p, t, d):
    c.save(); camera(c, 2.4 + 0.3 * ease(p), W / 2, 590)
    clock_town(c, t, minutes=6 * 60 - 6, jitter=2.5)
    c.restore()
    k = seg(p, 0.3, 0.45)
    c.set_source_rgba(1, 0.3, 0.3, 0.18 * k * (0.6 + 0.4 * math.sin(t * 10))); c.paint()
    text(c, "-6 MIN", W / 2, 1180, 120, (1, 0.3, 0.3), k, stroke=14)


def flowers_(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p, W / 2, 1100)
    sky(c, (0.40, 0.72, 1.0), (0.86, 0.95, 1.0), h=1200)
    clock_tower(c, 830, 1200, 0.55, t, 6 * 60 - 6, 1.0)
    g = cairo.LinearGradient(0, 1150, 0, H); g.add_color_stop_rgb(0, 0.70, 0.88, 0.55); g.add_color_stop_rgb(1, 0.50, 0.75, 0.40)
    c.set_source(g); c.rectangle(-100, 1150, W + 200, H); c.fill()
    flowers(c, t, ease(seg(p, 0.15, 0.85)), 1750, 3.4, n=4, x0=170, dx=250)
    c.restore()


def know(c, p, t, d):
    town_cu(c, t)
    face(c, p, "kabir", "angry" if p > 0.5 else "neutral", look=0.3)


def shop(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.12 * ease(p), W / 2, 800); shop_outside(c, t); c.restore()


def peek(c, p, t, d):
    c.save(); camera(c, 1.1 + 0.08 * p, 420, 1050)
    shop_outside(c, t)
    person(c, 300, 1650, 0.62, "meera", emotion="neutral", look=0.3, light=0.85, blink_seed=0.3)
    person(c, 540, 1655, 0.6, "kabir", emotion="neutral", look=-0.6, light=0.85, blink_seed=0.8)
    c.restore()


def jars(c, p, t, d):
    c.save(); camera(c, 1.15 - 0.1 * ease(p), W / 2, 900); shop_inside(c, t); c.restore()
    sparkles(c, t, 26, (0, 300, W, 1300), (1, 0.92, 0.6), 18)


def minutes(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); shop_inside(c, t); c.restore(); haze(c, 0.15)
    glow(c, W / 2, 800, 700, (1, 0.8, 0.4), 0.3)
    face(c, p, "meera", "shock", look=0.0)


def turn(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); shop_inside(c, t, dim=0.3); c.restore()
    c.save(); camera(c, 1.0 + 0.12 * ease(p), W / 2, 900)
    person(c, W / 2, 2350, 2.0, "kaal", emotion="neutral", look=0, light=0.4 + 0.6 * ease(seg(p, 0.1, 0.5)), blink_seed=2.0)
    g = seg(p, 0.45, 0.55) * (1 - seg(p, 0.55, 0.75))
    for side in (-1, 1):
        star(c, W / 2 + side * 80 - 25, 2350 - 2.0 * 0.95 * 735, 60, g)
    c.restore()


def end(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 900); shop_inside(c, t, dim=0.25)
    person(c, W / 2, 1900, 0.9, "kaal", emotion="neutral", light=0.8, blink_seed=2.0); c.restore()
    end_question(c, p, t, "IS HE A THIEF?", sub="Comment your guess below")


episode(sys.argv[1], dict(tower=tower, noticed=noticed, watch=watch, tired=tired, next=next_, flowers=flowers_, know=know,
                          shop=shop, peek=peek, jars=jars, minutes=minutes, turn=turn, end=end),
        events=[("tower", 0.0, "bell", 0.35, {}), ("watch", 0.0, "whoosh", 0.1, {}), ("tired", 0.6, "boing", 0.15, {}),
                ("next", 0.0, "bell", 0.35, {"base": 174.6}), ("next", 0.8, "drone", 0.15, {"dur": 2.5}),
                ("jars", 0.1, "chime", 0.22, {}), ("turn", 0.4, "thud", 0.5, {}), ("turn", 0.5, "drone", 0.2, {"dur": 4.5})],
        duck=[("turn", "end", 0.35)], mood="suspense")
