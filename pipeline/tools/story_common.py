"""Shared shot helpers for Blue Door episodes."""
import sys
sys.path.insert(0, "/home/claude/tools")
from bluedoor import *


def cu_room(c, t, dim=0.0, shelf=1.0, hz=0.15):
    c.save(); camera(c, 1.3, W / 2, 800); lost_room(c, t, dim=dim, shelf_a=shelf); c.restore(); haze(c, hz)


def cu_night(c, t):
    c.save(); camera(c, 1.2, W / 2, 900); town_night(c, t); c.restore(); haze(c, 0.08)


def cu_bed(c, t, box=True):
    c.save(); camera(c, 1.15, W / 2, 900); bedroom(c, t, box=box); c.restore(); haze(c, 0.08)


def face(c, p, kind, emo="neutral", **kw):
    c.save(); camera(c, 1.0 + 0.05 * p)
    person(c, W / 2 - 20, 2350, 2.0, kind, emotion=emo, talk=mouth(kind), blink_seed=0.3 if kind == "meera" else 0.8, **kw)
    c.restore()


def lumo_cu(c, p, t, emo="happy", y=980, s=2.6):
    c.save(); camera(c, 1.0 + 0.06 * p, W / 2, y)
    lumo(c, W / 2, y, s, t, emo, talk=mouth("lumo"))
    c.restore()


def box_cu(c, p, t, key_k=None, lid=1.0, slow=1.0, dim=0.0):
    c.save(); camera(c, 1.6, W / 2, 760); lost_room(c, t, dim=dim); c.restore()
    c.set_source_rgba(0.3, 0.15, 0.05, 0.22); c.paint()
    c.save(); camera(c, 1.0 + 0.08 * ease(p), W / 2, 1150)
    c.new_path(); c.rectangle(-100, 1160, W + 200, 40); shaded(c, (0.74, 0.50, 0.30), -100, 1160, W + 100, 1200)
    music_box(c, W / 2, 1160, 2.3, t * slow, lid=lid)
    if key_k is not None:
        ky = 1160 - 2.3 * 110 - 330 * key_k
        glow(c, W / 2, ky - 60, 260, (1, 0.85, 0.4), 0.7 * min(1, 0.4 + key_k))
        item(c, "key", W / 2, ky, 2.2, 0)
    c.restore()


def kids_wide(c, t, me="smile", ka="smile", ml=0.6, kl=-0.4, **kw):
    person(c, 360, 1800, 0.75, "meera", emotion=me, look=ml, blink_seed=0.3)
    person(c, 730, 1805, 0.73, "kabir", emotion=ka, look=kl, blink_seed=0.8, **kw)
