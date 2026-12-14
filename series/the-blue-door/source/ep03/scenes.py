"""The Blue Door, Part 3: The Golden Key"""
import sys, math
sys.path.insert(0, "/home/claude/bluedoor")
from common import *


def flick(t, p=0.5):
    return 0.45 + 0.55 * abs(math.sin(t * 9 + math.sin(t * 3)))


def hook(c, p, t, d):
    cu_room(c, t, dim=0.15, shelf=flick(t))
    w = 0.85 + 0.15 * math.sin(t * 16)
    face(c, p, "kabir", "shock", arm_out=w, arm_l=1.85 - w)


def key_talk(c, p, t, d):
    cu_room(c, t, shelf=flick(t))
    k = seg(p, 0.4, 0.7)
    glow(c, W / 2, 420, 230, (1, 0.85, 0.4), 0.5 * k)
    c.push_group(); item(c, "key", W / 2, 520, 2.0, t); c.pop_group_to_source(); c.paint_with_alpha(0.6 * k)
    lumo_cu(c, p, t, "soft", y=1080, s=2.3)


def search(c, p, t, d):
    c.save(); camera(c, 1.05)
    lost_room(c, t)
    for i, (kind, x0) in enumerate((("teddy", 300), ("umbrella", 520), ("ball", 760), ("book", 420), ("shoe", 640))):
        k = ((t * 0.9 + i * 0.27) % 1.0)
        x = x0 + (i - 2) * 180 * k; y = 1500 - 900 * k + 1100 * k * k
        c.save(); c.translate(x, y); c.rotate(k * 6); item(c, kind, 0, 0, 1.2, t); c.restore()
    person(c, 330 + 60 * math.sin(t * 3), 1800, 0.75, "meera", emotion="neutral", look=0.5 * math.sin(t * 2), walk=0.8, blink_seed=0.3)
    person(c, 760 + 60 * math.sin(t * 3 + 1), 1805, 0.73, "kabir", emotion="smile", arm_out=0.6 + 0.3 * math.sin(t * 8), walk=0.8, blink_seed=0.8)
    lumo(c, W / 2, 760, 0.7, t, "happy")
    c.restore()


def socks(c, p, t, d):
    cu_room(c, t)
    x, y, s = W / 2 - 60, 2350, 2.0
    face(c, p, "kabir", "smile" if p < 0.6 else "neutral", arm_out=1.0, look=0.4, sweat=seg(p, 0.6, 0.8))
    item(c, "sock", x + 190 * s, y - 520 * s * 0.96, 1.6, 0)
    if p > 0.35:
        c.save(); c.translate(W / 2 - 40, 2350 - 2.0 * 0.96 * 880); c.rotate(-0.4); item(c, "sock", 0, 0, 1.6, 0); c.restore()


def where(c, p, t, d):
    cu_room(c, t)
    face(c, p, "meera", "neutral", look=0.7)
    music_box(c, W / 2 - 20, 1560, 1.25, t, lid=0.7)


def hid(c, p, t, d):
    cu_room(c, t, hz=0.22); glow(c, W / 2, 950, 700, (1, 0.85, 0.55), 0.25)
    lumo_cu(c, p, t, "soft")


def look(c, p, t, d):
    cu_room(c, t)
    c.save(); camera(c, 1.0 + 0.45 * ease(p), W / 2, 1560)
    person(c, W / 2 - 20, 2350, 2.0, "meera", emotion="neutral", look=0, blink_seed=0.3, t=t + 0.5)
    music_box(c, W / 2 - 20, 1560, 1.25, t, lid=0.7)
    c.restore()


def found(c, p, t, d):
    box_cu(c, p, t, key_k=ease(seg(p, 0.25, 0.8)))
    sparkles(c, t, 18, (300, 400, 780, 1000), (1, 0.9, 0.5), 24, seg(p, 0.3, 0.6))


def warn(c, p, t, d):
    cu_room(c, t, shelf=flick(t)); lumo_cu(c, p, t, "sad")


def cry(c, p, t, d):
    cu_room(c, t, shelf=flick(t)); face(c, p, "meera", "cry", tears=seg(p, 0, 0.3))
    glow(c, W / 2 + 160, 1700, 160, (1, 0.85, 0.4), 0.6); item(c, "key", W / 2 + 160, 1760, 1.4, 0)


def end(c, p, t, d):
    box_cu(c, 0.5, t, key_k=1.0)
    end_question(c, p, t, "WHAT WOULD YOU CHOOSE?", sub="Mom's song or the way home?")


episode(sys.argv[1], dict(hook=hook, key_talk=key_talk, search=search, socks=socks, where=where, hid=hid, look=look,
                          found=found, warn=warn, cry=cry, end=end),
        events=[("hook", 0.0, "drone", 0.15, {"dur": 2.5}), ("search", 0.2, "whoosh", 0.12, {}), ("socks", 0.1, "boing", 0.22, {}),
                ("socks", 1.2, "boing", 0.22, {}), ("found", 0.6, "rise", 0.15, {}), ("found", 1.6, "chime", 0.25, {}),
                ("warn", 0.0, "drone", 0.15, {"dur": 6.0})],
        duck=[("warn", "end", 0.4)])
