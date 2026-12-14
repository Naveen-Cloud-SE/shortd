"""Super Sid, Part 2"""
import sys, math
sys.path.insert(0, "/home/claude/tools")
from supersid import *


def kite(c, p, t, d):
    c.save(); camera(c, 2.0 - 0.8 * ease(p), W / 2, 160 + 840 * ease(p))
    clock_town(c, t, minutes=8 * 60); kite_on_tower(c, t)
    person(c, 330, 1700, 0.5, "tara", t=t, emotion="sad", arm_out=1.0, look=1, blink_seed=0.1)
    c.restore()


def cry(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); clock_town(c, t, minutes=8 * 60); kite_on_tower(c, t); c.restore(); haze(c, 0.12)
    face(c, p, "tara", "cry", tears=0.8, look=0.3)


def pose(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); clock_town(c, t, minutes=8 * 60); c.restore(); haze(c, 0.1)
    c.save(); camera(c, 1.0 + 0.04 * p)
    hero(c, W / 2 - 20, 2350, 1.85, t, emotion="smile", talk=mouth("sid"), arm_out=1.0, look=-0.3, blink_seed=0.5)
    c.restore(); sparkles(c, t, 14, (100, 300, 980, 1100), (1, 0.95, 0.6), 22)


def fly(c, p, t, d):
    sky_fly(c, t, 1.2)
    hero(c, W / 2, 1500 + 20 * math.sin(t * 3), 0.95, t, fly=0.6, emotion="smile", arm_out=1.5, arm_l=1.5, blink_seed=0.5)
    speed_lines(c, t * 0.3, 1550, 1900, 0.35)


def flip(c, p, t, d):
    c.save(); camera(c, 2.0, W / 2, 380); clock_town(c, t, minutes=8 * 60)
    k = ease(seg(p, 0.15, 0.85))
    if k < 0.2: kite_on_tower(c, t)
    cx, cy = W / 2 + 40, 330
    c.save(); c.translate(cx, cy); c.rotate(2 * math.pi * k); c.translate(-cx, -cy)
    hero(c, cx, cy + 260, 0.38, t, emotion="smile", arm_out=1.0, blink_seed=0.5)
    if k >= 0.2: item(c, "kite", cx + 110, cy - 40, 0.9, 0)
    c.restore(); c.restore()
    sparkles(c, t, 14, (300, 300, 980, 1100), (1, 0.95, 0.6), 22, k)


def who(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); clock_town(c, t, minutes=8 * 60); c.restore(); haze(c, 0.12)
    face(c, p, "tara", "smile", look=0.6)
    c.save(); c.translate(W / 2 + 250, 1150); c.rotate(0.3); item(c, "kite", 0, 0, 2.2, 0); c.restore()


def super_(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); clock_town(c, t, minutes=8 * 60); c.restore(); haze(c, 0.1)
    glow(c, W / 2, 900, 800, (1, 0.9, 0.5), 0.35)
    c.save(); camera(c, 1.0 + 0.05 * p)
    hero(c, W / 2 - 20, 2350, 1.85, t, emotion="smile", talk=mouth("sid"), arm_out=1.0, arm_l=0.2, blink_seed=0.5)
    c.restore(); sparkles(c, t, 20, (50, 200, 1030, 1200), (1, 0.95, 0.6), 24)


def cheer(c, p, t, d):
    c.save(); camera(c, 1.05, W / 2, 1150)
    clock_town(c, t, minutes=8 * 60)
    hero(c, W / 2, 1640, 0.72, t, emotion="smile", arm_out=1.0, arm_l=1.0, blink_seed=0.5)
    person(c, W / 2 + 190, 1660, 0.45, "tara", t=t, emotion="smile", arm_out=1, blink_seed=0.1)
    crowd(c, t, 1900, 0.55, kinds=("villager", "teacher", "dad", "mom", "arjun", "villager", "meera"), x0=80, dx=155, emo="smile")
    c.restore()
    flashes(c, t, 10)
    for i in range(30):
        k = (t * 0.5 + i * 0.033) % 1
        c.set_source_rgb(*[(1, 0.4, 0.5), (1, 0.85, 0.2), (0.4, 0.75, 1), (0.5, 0.9, 0.5)][i % 4])
        c.save(); c.translate((i * 173) % W + 30 * math.sin(t * 2 + i), -50 + 1400 * k); c.rotate(t * 3 + i); c.rectangle(-10, -5, 20, 10); c.fill(); c.restore()


def wake(c, p, t, d):
    k = seg(p, 0.15, 0.3)
    if k < 1:
        c.save(); camera(c, 1.05, W / 2, 1150); clock_town(c, t, minutes=8 * 60)
        hero(c, W / 2, 1640, 0.72, t, emotion="smile", arm_out=1.0, arm_l=1.0, blink_seed=0.5); c.restore()
    else:
        sh = 12 * math.sin(t * 40) * (1 - seg(p, 0.3, 0.6))
        c.save(); c.translate(sh, 0); camera(c, 1.05, W / 2, 1150); bed_room(c, t)
        sid_in_bed(c, 540, 1560, 0.85, t, emotion="sleep" if p < 0.55 else "shock", blink_seed=0.5)
        c.set_source_rgb(0.98, 0.94, 0.86); c.rectangle(0, 700, 160, 1100); c.fill()
        person(c, 80, 1820, 0.82, "mom", t=t, emotion="angry", talk=mouth("mom"), look=1, blink_seed=1.1)
        c.restore()
    fl = seg(p, 0.1, 0.28) * (1 - seg(p, 0.28, 0.5))
    c.set_source_rgba(1, 1, 1, fl); c.paint()


def bed_cu(c, p, t, **kw):
    c.save(); camera(c, 1.35, W / 2, 1150); bed_room(c, t); c.restore(); haze(c, 0.08)
    c.save(); camera(c, 1.0 + 0.05 * p)
    sid_in_bed(c, W / 2, 2050, 1.7, t, blink_seed=0.5, **kw)
    c.restore()


def what(c, p, t, d):
    bed_cu(c, p, t, emotion="shock", talk=mouth("sid"), look=0.3)


def nopower(c, p, t, d):
    w = ease(seg(p, 0.1, 0.4))
    bed_cu(c, p, t, emotion="sad" if p > 0.5 else "neutral", arm_out=1.4 * w, arm_l=1.4 * w, sweat=seg(p, 0.5, 0.7))
    if p > 0.45: text(c, "...nothing.", W / 2, 420, 80, (0.4, 0.5, 0.9), seg(p, 0.45, 0.6), stroke=10)


def maybe(c, p, t, d):
    bed_cu(c, p, t, emotion="smile", talk=mouth("sid"), look=-0.4)


def sleep(c, p, t, d):
    bed_cu(c, p, t, emotion="sleep" if p > 0.2 else "smile", talk=mouth("sid"))
    zzz(c, 760, 700, t, seg(p, 0.4, 0.6))


def end(c, p, t, d):
    c.save(); camera(c, 1.15, W / 2, 1200); bed_room(c, t)
    sid_in_bed(c, 540, 1560, 0.85, t, emotion="sleep", blink_seed=0.5); c.restore()
    zzz(c, 700, 900, t)
    end_question(c, p, t, "EVER HAD THIS DREAM?", sub="Comment below")


episode(sys.argv[1], dict(kite=kite, cry=cry, pose=pose, fly=fly, flip=flip, who=who, super=super_, cheer=cheer,
                          wake=wake, what=what, nopower=nopower, maybe=maybe, sleep=sleep, end=end),
        events=[("pose", 0.1, "chime", 0.18, {"base": 1568}), ("fly", 0.0, "whoosh", 0.22, {"dur": 2.0}), ("fly", 0.3, "rise", 0.15, {}),
                ("flip", 0.4, "boing", 0.2, {}), ("flip", 1.2, "chime", 0.22, {}), ("cheer", 0.0, "chime", 0.2, {"base": 1046.5}),
                ("wake", 0.3, "thud", 0.5, {}), ("sleep", 1.0, "boing", 0.08, {})],
        duck=[("wake", "end", 0.4)], mood="bouncy")
