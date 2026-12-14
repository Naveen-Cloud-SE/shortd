"""The Blue Door, Part 2: The Keeper"""
import sys, math
sys.path.insert(0, "/home/claude/bluedoor")
from common import *


def dark(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.15 * ease(p), W / 2, 900)
    lost_room(c, t, dim=0.52)
    k = ease(seg(p, 0.2, 0.9))
    eyes(c, W / 2, 720, 1.0, 1 - k, t)
    lumo(c, W / 2, 720 + 300 * k, 0.35 + 0.65 * k, t, "scared", a=k)
    kids_wide(c, t, "shock", "shock", 0.4, -0.4)
    c.restore()


def hello(c, p, t, d):
    cu_room(c, t, dim=0.45 * (1 - ease(seg(p, 0.2, 0.7))))
    lumo_cu(c, p, t, "scared" if p < 0.25 else "happy")
    sparkles(c, t, 16, (150, 500, 930, 1400), (1, 0.9, 0.6), 22)


def point(c, p, t, d):
    cu_room(c, t)
    lumo(c, 880, 620, 0.75, t, "happy")
    face(c, p, "kabir", "shock", arm_out=1.0, look=0.8)


def intro(c, p, t, d):
    c.save(); camera(c, 1.05 - 0.04 * p)
    lost_room(c, t)
    lumo(c, W / 2, 1000 + 20 * math.sin(t * 6), 1.15, t, "happy", talk=mouth("lumo"))
    kids_wide(c, t, "smile", "shock" if p < 0.5 else "smile", 0.5, -0.5)
    c.restore(); sparkles(c, t, 24, (0, 300, W, 1400), (1, 0.95, 0.7), 20)


def close(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 1000); lost_room(c, t); c.restore(); haze(c, 0.1)
    k = ease(seg(p, 0, 0.8))
    person(c, W / 2 - 170, 2200, 1.55, "meera", emotion="neutral", look=0.8, blink_seed=0.3)
    lumo(c, 980 - 220 * k, 900, 1.2, t, "soft")


def eyes_(c, p, t, d):
    cu_room(c, t, hz=0.22); glow(c, W / 2, 950, 700, (1, 0.85, 0.55), 0.3)
    lumo_cu(c, p, t, "soft")


def ask(c, p, t, d):
    cu_room(c, t); face(c, p, "meera", "shock" if p < 0.3 else "neutral", look=0.6)


def memory(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.06 * p)
    town(c, t, 0.7, 1.2)
    person(c, 420, 1640, 0.62, "mom", emotion="smile", look=1, blink_seed=0.5)
    lumo(c, 600, 1050, 0.45, t, "happy")
    c.restore(); sepia(c, 0.3)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 1, 0.96, 0.88, 0.85); c.set_source(g); c.paint()
    text(c, "YEARS AGO...", W / 2, 300, 64, (0.55, 0.35, 0.2), seg(p, 0, 0.15))


def smile(c, p, t, d):
    cu_room(c, t); glow(c, W / 2, 900, 700, (1, 0.8, 0.5), 0.25)
    face(c, p, "meera", "smile", tears=0.45)


def flick(t, p):
    return 0.35 + 0.65 * abs(math.sin(t * 11 + math.sin(t * 3))) * (1 - 0.4 * p)


def flicker(c, p, t, d):
    c.save(); camera(c, 1.05)
    lost_room(c, t, dim=0.15 * p, shelf_a=flick(t, p) if p > 0.15 else 1)
    kids_wide(c, t, "shock" if p > 0.2 else "smile", "shock" if p > 0.25 else "smile", 0.0, 0.0)
    lumo(c, W / 2, 900, 0.9, t, "scared" if p > 0.3 else "happy")
    c.restore()


def panic(c, p, t, d):
    cu_room(c, t, dim=0.2, shelf=flick(t, 0.6))
    lumo_cu(c, p, t, "scared")


def end(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 760); lost_room(c, t, dim=0.3, shelf_a=flick(t, 0.8)); c.restore()
    end_question(c, p, t, "HOW DO THEY SAVE IT?", sub="Comment your idea below")


episode(sys.argv[1], dict(dark=dark, hello=hello, point=point, intro=intro, close=close, eyes=eyes_, ask=ask,
                          memory=memory, smile=smile, flicker=flicker, panic=panic, end=end),
        events=[("dark", 0.0, "drone", 0.18, {"dur": 3.0}), ("hello", 0.05, "boing", 0.25, {}), ("intro", 0.2, "chime", 0.2, {}),
                ("memory", 0.0, "chime", 0.18, {"base": 1046.5}), ("flicker", 0.3, "whoosh", 0.15, {}),
                ("flicker", 0.6, "drone", 0.2, {"dur": 5.0})],
        duck=[("dark", "hello", 0.4), ("flicker", "end", 0.35)])
