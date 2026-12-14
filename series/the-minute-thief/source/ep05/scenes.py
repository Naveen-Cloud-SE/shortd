"""The Minute Thief, Part 5: The Gift of Time (finale)"""
import sys; sys.path.insert(0, "/home/claude/thief")
from common_t import *


def bell(c, p, t, d):
    c.save(); camera(c, 1.25 + 0.15 * ease(p), W / 2, 700)
    night_tower_town(c, t, 6 * 60 - 12, 0.5)
    person(c, W / 2 + 120, 495, 0.24, "stark", emotion="smile", arm_out=0.8 + 0.2 * math.sin(t * 9), blink_seed=0.8)
    c.restore(); bell_rings(c, W / 2, 560, t, seg(p, 0.4, 0.6))


def wake(c, p, t, d):
    k = ease(seg(p, 0.1, 0.7))
    c.save(); camera(c, 1.05)
    town_night(c, t)
    crowd(c, t if k > 0.5 else 0, 1790, 0.62, frozen=1 - k, kinds=("villager", "teacher", "dad", "mom", "arjun", "villager"), x0=110, dx=172,
          emo="shock" if k > 0.5 else "neutral")
    c.restore(); freeze(c, 1 - k)


def confess(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 1200)
    night_tower_town(c, t, 6 * 60 - 12, 0.3)
    person(c, W / 2, 1560, 0.7, "kaal", emotion="sad", talk=mouth("kaal"), blink_seed=2)
    crowd(c, t, 1880, 0.55, kinds=("villager", "teacher", "dad", "mom", "arjun", "villager", "meera"), x0=80, dx=155, emo="neutral")
    c.restore()


def silence(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 1200)
    night_tower_town(c, t, 6 * 60 - 12, 0.3)
    person(c, W / 2 + 180, 1560, 0.7, "kaal", emotion="sad", look=-0.5, blink_seed=2)
    person(c, 230 + 150 * ease(seg(p, 0.4, 0.9)), 1720, 0.72, "teacher", emotion="smile", walk=1.2 * seg(p, 0.4, 0.9), look=1, blink_seed=1)
    crowd(c, t, 1900, 0.55, kinds=("villager", "dad", "mom", "arjun", "villager", "meera", "stark"), x0=80, dx=155, emo="neutral")
    c.restore()


def give(c, p, t, d):
    cu(c, t, "night"); face(c, p, "teacher", "smile", arm_out=0.6)
    k = ease(seg(p, 0.3, 1))
    orbs(c, t, [(W / 2 + 300, 1290, W / 2 + 200, 500)], k, r=34)


def another(c, p, t, d):
    c.save(); camera(c, 1.05, W / 2, 1100)
    night_tower_town(c, t, 6 * 60 - 12, 0.3)
    crowd(c, t, 1820, 0.62, kinds=("villager", "teacher", "dad", "mom", "arjun", "meera"), x0=110, dx=172, emo="smile", look=0.01)
    pts = [(110 + i * 172, 1450, W / 2 + 30 * (i - 3), 560) for i in range(6)]
    orbs(c, t, pts, (t * 0.45) % 1.0); orbs(c, t + 1, pts, (t * 0.45 + 0.5) % 1.0)
    c.restore()


def sky_(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p)
    night_tower_town(c, t, 6 * 60 - 12 + 12 * ease(p), 0)
    c.set_source_rgba(1, 0.75, 0.5, 0.25 * p); c.paint()
    for i in range(40):
        k = ((t * 0.15 + i * 0.07) % 1)
        x = (i * 137) % W + 30 * math.sin(t + i); y = 1500 - 1400 * k
        glow(c, x, y, 50, (1, 0.85, 0.4), 0.6 * math.sin(math.pi * k)); c.set_source_rgba(1, 0.95, 0.7, math.sin(math.pi * k)); c.arc(x, y, 10, 0, 7); c.fill()
    c.restore()


def fixed(c, p, t, d):
    c.save(); camera(c, 1.3 - 0.25 * ease(p), W / 2, 700)
    clock_town(c, t, minutes=6 * 60 - 12 + 12 * ease(seg(p, 0, 0.5)), jitter=0, wilt=1 - ease(seg(p, 0.4, 0.9)))
    c.restore(); sparkles(c, t, 20, (0, 1200, W, 1500), (1, 0.95, 0.6), 18, seg(p, 0.4, 0.8))


def sun(c, p, t, d):
    c.save(); camera(c, 1.05)
    clock_town(c, t, minutes=6 * 60)
    k = ease(p)
    person(c, 260 + 260 * k, 1790, 0.78, "kaal", walk=1.2, emotion="smile", look=1, blink_seed=2)
    person(c, 430 + 260 * k, 1800, 0.6, "tara", walk=1.5, emotion="smile", look=-0.6, blink_seed=0.1)
    c.restore(); glow(c, 860, 260, 500, (1, 0.95, 0.6), 0.3)


def thanks(c, p, t, d):
    cu(c, t, "day", minutes=6 * 60)
    face(c, p, "tara", "smile", arm_out=0.8 + 0.2 * math.sin(t * 8), arm_l=0.8)
    sparkles(c, t, 16, (100, 300, 980, 1000), (1, 0.95, 0.6), 20)


def watch(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.06 * p); table_watch(c, t); c.restore()


def note(c, p, t, d):
    c.save(); camera(c, 1.8 + 0.1 * ease(p), 760, 1320); table_watch(c, t); c.restore()


def end(c, p, t, d):
    c.save(); camera(c, 1.0, W / 2, 900); clock_town(c, t, minutes=6 * 60); c.restore()
    end_question(c, p, t, "WHO GETS YOUR MINUTE?", sub="Comment below  -  The End")


episode(sys.argv[1], dict(bell=bell, wake=wake, confess=confess, silence=silence, give=give, another=another, sky=sky_,
                          fixed=fixed, sun=sun, thanks=thanks, watch=watch, note=note, end=end),
        events=[("bell", 0.6, "bell", 0.4, {}), ("bell", 1.6, "bell", 0.35, {}), ("wake", 0.5, "whoosh", 0.12, {}),
                ("give", 0.6, "chime", 0.2, {}), ("another", 0.3, "chime", 0.15, {"base": 1568}), ("sky", 0.2, "rise", 0.15, {}),
                ("fixed", 0.5, "chime", 0.25, {"base": 1318.5}), ("watch", 0.2, "chime", 0.12, {"base": 2093})],
        duck=[("confess", "give", 0.5)], mood="magic")
