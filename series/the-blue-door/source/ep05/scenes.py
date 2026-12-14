"""The Blue Door, Part 5: The New Keeper (finale)"""
import sys, math
sys.path.insert(0, "/home/claude/bluedoor")
from common import *


def hook(c, p, t, d):
    cu_room(c, t); face(c, p, "meera", "neutral", look=0.5)


def no(c, p, t, d):
    cu_room(c, t); lumo_cu(c, p, t, "scared")


def idea(c, p, t, d):
    cu_room(c, t); face(c, p, "meera", "smile", look=0.3, arm_out=0.5 * seg(p, 0.3, 0.6))
    sparkles(c, t, 12, (100, 300, 980, 1000), (1, 0.95, 0.7), 20)


def glow_(c, p, t, d):
    cu_room(c, t)
    k = ease(seg(p, 0.3, 0.9))
    glow(c, W / 2, 980, 500 + 600 * k, (1, 0.85, 0.4), 0.4 + 0.4 * k)
    lumo_cu(c, p, t, "sad" if p < 0.3 else "happy", s=2.4 + 0.5 * k)


def love(c, p, t, d):
    cu_room(c, t); c.save(); c.translate(0, -50 * abs(math.sin(t * 7))); lumo_cu(c, p, t, "happy"); c.restore()
    sparkles(c, t, 30, (50, 300, 1030, 1500), (1, 0.9, 0.6), 24)


FLY = [("glasses", 260, 860), ("teddy", 790, 860), ("umbrella", 440, 960), ("ball", 960, 900), ("kite", 120, 980), ("clock", 640, 900)]


def flying(c, t, k0):
    for i, (kind, tx, ty) in enumerate(FLY):
        k = ((t * 0.35 + i * 0.17 + k0) % 1.0)
        x = W / 2 + (tx - W / 2) * k; y = 1500 + (ty - 1500) * k - 260 * math.sin(math.pi * k)
        glow(c, x, y - 40, 110, (1, 0.85, 0.45), 0.6 * math.sin(math.pi * k) + 0.2)
        item(c, kind, x, y, 1.1, t)


def night(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.06 * p)
    town_night(c, t)
    flying(c, t, 0)
    person(c, 300, 1760, 0.75, "meera", emotion="smile", look=0.5, blink_seed=0.3)
    person(c, 780, 1765, 0.73, "kabir", emotion="smile", look=-0.5, blink_seed=0.8)
    lumo(c, W / 2, 1300, 0.6, t, "happy")
    c.restore()


def grandpa(c, p, t, d):
    c.save(); camera(c, 1.05)
    town_night(c, t)
    k = ease(seg(p, 0, 0.45))
    person(c, 330, 1780, 0.85, "dad", emotion="smile" if k > 0.9 else "neutral", look=0.6, blink_seed=1.3)
    if k < 1:
        item(c, "glasses", 900 - 570 * k, 900 + 200 * k, 1.3, t)
    item(c, "teddy", 1000 - 230 * ease(seg(p, 0.45, 0.9)), 1400 - 500 * ease(seg(p, 0.45, 0.9)), 1.3, t)
    glow(c, 770, 900, 220, (1, 0.85, 0.5), 0.5 * seg(p, 0.8, 1))
    c.restore(); sparkles(c, t, 16, (100, 600, 980, 1500), (1, 0.9, 0.6), 18)


def ball(c, p, t, d):
    cu_night(c, t)
    x, y, s = W / 2 - 60, 2350 - 30 * abs(math.sin(t * 6)), 2.0
    face(c, p, "kabir", "smile", arm_out=1.0, look=0.4)
    glow(c, x + 190 * s, y - 560 * s * 0.96, 140, (1, 0.85, 0.5), 0.6)
    item(c, "ball", x + 190 * s, y - 525 * s * 0.96, 1.9, 0)


def window(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p)
    bedroom(c, t)
    stop = ease(min(1, p / 0.5))
    person(c, 1150 - 380 * stop, 1780, 0.8, "meera", walk=1.6 * (1 - stop), emotion="shock" if p > 0.55 else "smile", look=-1, blink_seed=0.3)
    c.restore()


def song(c, p, t, d):
    c.save(); camera(c, 2.1 + 0.25 * ease(p), 300, 780); bedroom(c, t); c.restore()
    glow(c, W / 2, 800, 700, (1, 0.85, 0.5), 0.3)


def thanks(c, p, t, d):
    cu_bed(c, t); glow(c, W / 2, 800, 700, (1, 0.85, 0.55), 0.25)
    face(c, p, "meera", "smile", tears=0.45, look=-0.3)


def wall(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.2 * ease(p), 800, 1100)
    bedroom(c, t, door_k=ease(seg(p, 0.2, 0.7)))
    person(c, 360, 1780, 0.8, "meera", emotion="shock" if p > 0.5 else "smile", look=1 if p > 0.4 else -0.5, blink_seed=0.3)
    c.restore(); sparkles(c, t, 18, (620, 800, 980, 1250), (0.8, 0.93, 1), 20, seg(p, 0.2, 0.6))


def partner(c, p, t, d):
    c.save(); camera(c, 2.0, 800, 1050)
    bedroom(c, t)
    blue_door(c, 800, 1180, 0.42, t, ease(seg(p, 0, 0.3)), 1.2)
    lumo(c, 800 + 30 * ease(seg(p, 0.2, 0.5)), 1070, 0.42, t, "happy", talk=mouth("lumo"), a=seg(p, 0.15, 0.35))
    c.restore()


def end(c, p, t, d):
    c.save(); camera(c, 1.3, 800, 1050); bedroom(c, t); blue_door(c, 800, 1180, 0.42, t, 1.0, 1.2)
    lumo(c, 830, 1070, 0.42, t, "happy"); c.restore()
    end_question(c, p, t, "WHAT WOULD YOU GET BACK?", sub="Comment below  -  The End")


episode(sys.argv[1], dict(hook=hook, no=no, idea=idea, glow=glow_, love=love, night=night, grandpa=grandpa, ball=ball,
                          window=window, song=song, thanks=thanks, wall=wall, partner=partner, end=end),
        events=[("no", 0.05, "boing", 0.15, {}), ("glow", 0.5, "rise", 0.15, {}), ("glow", 1.6, "chime", 0.22, {"base": 1568}),
                ("night", 0.1, "whoosh", 0.12, {}), ("night", 0.6, "chime", 0.15, {}), ("grandpa", 1.0, "chime", 0.12, {"base": 2093}),
                ("ball", 0.05, "boing", 0.2, {}), ("song", 0.0, "chime", 0.15, {"base": 1046.5}), ("wall", 0.8, "chime", 0.25, {"base": 1318.5}),
                ("partner", 0.2, "creak", 0.2, {}), ("partner", 0.6, "boing", 0.18, {})],
        duck=[("song", "thanks", 0.6)])
