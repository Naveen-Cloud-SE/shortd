"""Super Sid, Part 1"""
import sys, math
sys.path.insert(0, "/home/claude/tools")
from supersid import *


def float_(c, p, t, d):
    c.save(); camera(c, 1.05, W / 2, 1000); bed_room(c, t)
    bob = 25 * math.sin(t * 2)
    person(c, W / 2, 1150 + bob, 0.78, "sid_sleepy", t=t, emotion="sleep" if p < 0.55 else "shock", look=0.0, blink_seed=0.5)
    c.restore(); sparkles(c, t, 14, (250, 300, 830, 1200), (0.85, 0.93, 1), 18)


def ceiling(c, p, t, d):
    c.save(); camera(c, 1.25, W / 2, 700); bed_room(c, t)
    w = 0.7 + 0.3 * math.sin(t * 12)
    person(c, W / 2, 1080 + 15 * math.sin(t * 3), 0.95, "sid_sleepy", t=t, emotion="shock", talk=mouth("sid"), arm_out=w, arm_l=1.7 - w, blink_seed=0.5)
    c.restore()
    c.set_source_rgb(0.92, 0.94, 1); c.rectangle(0, 0, W, 60); c.fill()


def laser(c, p, t, d):
    k = seg(p, 0.25, 0.35) * (1 - seg(p, 0.7, 0.85))
    c.save(); camera(c, 1.0)
    sid_room(c, t, burn=seg(p, 0.35, 0.5))
    person(c, 300, 1800, 0.8, "sid_sleepy", t=t, emotion="shock" if p > 0.25 else "neutral", look=1, blink_seed=0.5)
    lasers(c, 300 + 6 * 0.8 * 1, 1800, 0.8, 790, 500, k, t)
    c.restore()
    if 0.18 < p < 0.28: text(c, "ACHOO!", 300, 820, 110, (1, 0.85, 0.3), 1, stroke=14)


def poster_(c, p, t, d):
    c.save(); camera(c, 1.35, 700, 900); sid_room(c, t, burn=1.0); c.restore(); haze(c, 0.08)
    c.save(); camera(c, 1.0 + 0.04 * p)
    person(c, 300, 2350, 1.9, "sid_sleepy", t=t, emotion="smile", talk=mouth("sid"), sweat=1.0, look=0.8, blink_seed=0.5)
    c.restore()


def mom(c, p, t, d):
    c.save(); camera(c, 1.05)
    sid_room(c, t, burn=1.0)
    c.set_source_rgb(0.98, 0.94, 0.86); c.rectangle(0, 700, 160, 1100); c.fill()
    person(c, 90, 1820, 0.82, "mom", t=t, emotion="angry", talk=mouth("mom"), look=1, blink_seed=1.1)
    person(c, 650, 1830, 0.8, "sid_sleepy", t=t, emotion="shock", look=-1, sweat=1.0, blink_seed=0.5)
    c.restore()


def toast(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); sid_room(c, t, burn=1.0); c.restore(); haze(c, 0.12)
    c.save(); camera(c, 1.0 + 0.04 * p)
    person(c, W / 2 - 20, 2350, 2.0, "sid_sleepy", t=t, emotion="smile", talk=mouth("sid"), sweat=1.0, look=-0.6, arm_out=0.5, blink_seed=0.5)
    c.restore()


def bus_(c, p, t, d):
    c.save(); c.translate(-200 * p, 0); camera(c, 1.05); clock_town(c, t, minutes=8 * 60); c.restore()
    speed_lines(c, t, 1350, 1800, 0.45)
    bus(c, 180 + 300 * p, 1820, 0.9)
    k = ease(p)
    person(c, 520 + 420 * k, 1800, 0.7, "sid", t=t, walk=3.0, emotion="smile", look=-0.6, blink_seed=0.5)


def car(c, p, t, d):
    c.save(); camera(c, 1.05, W / 2, 1100); clock_town(c, t, minutes=8 * 60)
    k = ease(seg(p, 0.1, 0.45))
    person(c, W / 2, 1820, 0.8, "sid", t=t, emotion="smile", arm_out=1.4 * k, arm_l=1.4 * k, look=0.2, blink_seed=0.5)
    cy = 1720 - 520 * k - 12 * math.sin(t * 4) * k
    glow(c, W / 2, cy - 120, 260, (1, 0.95, 0.6), 0.4 * k)
    item(c, "car", W / 2, cy, 4.2, 0)
    c.restore(); sparkles(c, t, 10, (250, 700, 830, 1100), (1, 0.95, 0.6), 18, k)


def hero_(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); clock_town(c, t, minutes=8 * 60); c.restore(); haze(c, 0.1)
    c.save(); camera(c, 1.0 + 0.04 * p)
    person(c, W / 2 - 20, 2350, 2.0, "sid", t=t, emotion="smile", talk=mouth("sid"), arm_out=0.9, look=0.2, blink_seed=0.5)
    c.restore(); sparkles(c, t, 12, (100, 300, 980, 1000), (1, 0.95, 0.6), 20)


def scream(c, p, t, d):
    c.save(); camera(c, 1.2 + 0.2 * ease(p), W / 2, 950)
    clock_town(c, t, minutes=8 * 60); kite_on_tower(c, t)
    person(c, 330, 1700, 0.5, "tara", t=t, emotion="shock", arm_out=1.0, look=1, blink_seed=0.1)
    c.restore()
    for i in range(3):
        rr = 40 + ((t * 200 + i * 60) % 180)
        c.set_source_rgba(1, 0.3, 0.3, 0.8 * (1 - (rr - 40) / 180)); c.set_line_width(8); c.arc(330 * 1.2 - 100, 1100, rr, -0.8, 0.8); c.stroke()


def help_(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); clock_town(c, t, minutes=8 * 60); kite_on_tower(c, t); c.restore(); haze(c, 0.12)
    face(c, p, "tara", "cry", tears=0.6, arm_out=1.0, look=0.4)


def end(c, p, t, d):
    c.save(); camera(c, 1.05); clock_town(c, t, minutes=8 * 60); kite_on_tower(c, t)
    hero(c, W / 2, 1820, 0.7, t, emotion="smile", arm_out=1.0, blink_seed=0.5); c.restore()
    end_question(c, p, t, "WHICH POWER WOULD YOU PICK?", sub="Flying, lasers or super strength?")


episode(sys.argv[1], dict(float=float_, ceiling=ceiling, laser=laser, poster=poster_, mom=mom, toast=toast, bus=bus_, car=car,
                          hero=hero_, scream=scream, help=help_, end=end),
        events=[("float", 0.0, "chime", 0.18, {"base": 1568}), ("ceiling", 0.0, "boing", 0.2, {}), ("laser", 0.7, "rise", 0.2, {"dur": 0.8}),
                ("laser", 1.0, "thud", 0.3, {}), ("bus", 0.0, "whoosh", 0.18, {}), ("car", 0.4, "boing", 0.2, {}),
                ("car", 0.9, "chime", 0.2, {}), ("scream", 0.0, "drone", 0.15, {"dur": 3.0})],
        duck=[("scream", "end", 0.5)], mood="bouncy")
