"""The Blue Door, Part 4: Mom's Song"""
import sys, math
sys.path.insert(0, "/home/claude/bluedoor")
from common import *


def hook(c, p, t, d):
    box_cu(c, p, t, key_k=0.25, slow=1 - 0.6 * p, dim=0.15)


def plead(c, p, t, d):
    cu_room(c, t, dim=0.1); face(c, p, "kabir", "sad", look=-0.5)


def brave(c, p, t, d):
    cu_room(c, t, dim=0.1); face(c, p, "meera", "sad" if p < 0.5 else "smile", tears=0.4, look=0.4)


def pull(c, p, t, d):
    box_cu(c, p, t, key_k=0.25 + 0.75 * ease(seg(p, 0.1, 0.6)), slow=0.3, dim=0.2)
    fl = seg(p, 0.55, 0.7) * (1 - seg(p, 0.7, 1))
    c.set_source_rgba(1, 0.96, 0.85, 0.7 * fl); c.paint()


def mom(c, p, t, d):
    c.save(); camera(c, 1.25, W / 2, 800); lost_room(c, t, dim=0.35); c.restore()
    glow(c, W / 2, 900, 900, (1, 0.8, 0.5), 0.45)
    c.save(); camera(c, 1.0 + 0.05 * p)
    light_person(c, W / 2, 2250, 1.85, "mom", ease(seg(p, 0, 0.3)), t, emotion="smile", talk=mouth("mom"), blink_seed=1.1)
    c.restore(); sparkles(c, t, 30, (100, 300, 980, 1500), (1, 0.92, 0.6), 22)


def love(c, p, t, d):
    cu_room(c, t, dim=0.25); glow(c, W / 2, 700, 800, (1, 0.82, 0.5), 0.4)
    face(c, p, "meera", "smile", tears=0.6)
    sparkles(c, t, 16, (100, 300, 980, 1300), (1, 0.92, 0.6), 18)


def sunrise(c, p, t, d):
    k = ease(seg(p, 0.1, 0.6))
    c.save(); camera(c, 1.1 - 0.06 * p)
    lost_room(c, t, dim=0.3 * (1 - k))
    glow(c, W / 2, 600, 1100, (1, 0.9, 0.6), 0.6 * k)
    kids_wide(c, t, "shock" if k < 0.5 else "smile", "shock" if k < 0.5 else "smile", 0.0, 0.0, arm_out=k, arm_l=k)
    lumo(c, W / 2, 900, 0.9, t, "happy")
    c.restore()
    fl = seg(p, 0.2, 0.45) * (1 - seg(p, 0.45, 0.9))
    c.set_source_rgba(1, 0.97, 0.85, 0.6 * fl); c.paint()
    sparkles(c, t, 30, (0, 200, W, 1500), (1, 0.95, 0.7), 22, k)


def saved(c, p, t, d):
    cu_room(c, t); c.save(); c.translate(0, -40 * abs(math.sin(t * 6))); lumo_cu(c, p, t, "happy"); c.restore()
    sparkles(c, t, 20, (150, 400, 930, 1400), (1, 0.9, 0.6), 22)


def door(c, p, t, d):
    c.save(); camera(c, 1.1 + 0.1 * p, W / 2, 1100)
    lost_room(c, t)
    blue_door(c, W / 2, 1300, 1.0, t, ease(seg(p, 0.1, 0.7)), 1.0, inside=True)
    kids_wide(c, t, "smile", "smile", 0, 0)
    c.restore()


def come(c, p, t, d):
    cu_room(c, t); w = 0.8 + 0.2 * math.sin(t * 10)
    face(c, p, "kabir", "smile", arm_out=w, look=0.6)


def cant(c, p, t, d):
    cu_room(c, t, dim=0.15); lumo_cu(c, p, t, "sad")


def end(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 1000); lost_room(c, t, dim=0.2); blue_door(c, W / 2, 1300, 1.0, t, 1.0, 0.8, inside=True)
    lumo(c, W / 2, 1150, 0.8, t, "sad"); c.restore()
    end_question(c, p, t, "WHO STAYS BEHIND?", sub="Comment your guess below")


episode(sys.argv[1], dict(hook=hook, plead=plead, brave=brave, pull=pull, mom=mom, love=love, sunrise=sunrise, saved=saved,
                          door=door, come=come, cant=cant, end=end),
        events=[("pull", 0.6, "rise", 0.15, {}), ("pull", 1.4, "chime", 0.22, {}), ("mom", 0.0, "chime", 0.12, {"base": 1046.5}),
                ("sunrise", 0.4, "whoosh", 0.15, {}), ("sunrise", 0.8, "chime", 0.25, {"base": 1568}), ("saved", 0.05, "boing", 0.2, {}),
                ("door", 0.2, "creak", 0.25, {}), ("cant", 0.0, "drone", 0.12, {"dur": 5.0})],
        duck=[("hook", "plead", 0.7), ("pull", "sunrise", 0.25), ("cant", "end", 0.5)])
