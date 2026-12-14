import sys, math
sys.path.insert(0, "/home/claude/bluedoor"); sys.path.insert(0, "/home/claude/tools")
from minutethief import *
from common import face


def fx_bell(sr, base=196.0, dur=3.0):
    tt = np.arange(int(dur * sr)) / sr; x = np.zeros_like(tt)
    for f, a, d in ((base, 1, 1.2), (base * 2.0, 0.6, 1.8), (base * 2.4, 0.4, 2.5), (base * 3.0, 0.25, 3.2)):
        x += a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d)
    return x / 2.2


def fx_crack(sr):
    tt = np.arange(int(0.35 * sr)) / sr
    rng = np.random.default_rng(3)
    return rng.standard_normal(len(tt)) * np.exp(-tt * 18) * (1 + 0.5 * np.sin(2 * np.pi * 3000 * tt))


FX["bell"] = fx_bell; FX["crack"] = fx_crack


def cu(c, t, scene="shop", **kw):
    c.save()
    if scene == "shop": camera(c, 1.3, W / 2, 900); shop_inside(c, t, **kw)
    elif scene == "night": camera(c, 1.25, W / 2, 1000); town_night(c, t)
    elif scene == "day": camera(c, 1.3, W / 2, 900); clock_town(c, t, **kw)
    elif scene == "room": camera(c, 1.2, W / 2, 900); bedroom(c, t, box=False)
    elif scene == "tara": camera(c, 1.25, W / 2, 1000); tara_room(c, t)
    c.restore(); haze(c, 0.12)


def tower_cu(c, p, t, minutes, jitter=1.5, night=False, label=None):
    c.save(); camera(c, 2.4 + 0.3 * ease(p), W / 2, 590)
    if night: night_tower_town(c, t, minutes, jitter)
    else: clock_town(c, t, minutes=minutes, jitter=jitter)
    c.restore()
    if label:
        k = seg(p, 0.3, 0.45)
        text(c, label, W / 2, 1180, 120, (1, 0.3, 0.3), k, stroke=14)
