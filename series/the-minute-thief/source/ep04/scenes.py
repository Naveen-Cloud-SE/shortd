"""The Minute Thief, Part 4: Frozen"""
import sys; sys.path.insert(0, "/home/claude/thief")
from common_t import *

BURST = [(80 + k * 155, 1110, (k * 397) % 1080, -100 + (k * 131) % 300) for k in range(7)] + \
        [(120 + k * 155, 830, (k * 233 + 400) % 1080, -50 + (k * 71) % 200) for k in range(7)]


def burst(c, p, t, d):
    c.save(); camera(c, 1.2, W / 2, 1000); shop_inside(c, t, dim=0.1); c.restore()
    orbs(c, t, BURST, ease(seg(p, 0.05, 0.9)))
    fl = seg(p, 0.0, 0.1) * (1 - seg(p, 0.1, 0.4)); c.set_source_rgba(1, 0.95, 0.8, 0.6 * fl); c.paint()


def frozen_street(c, t, a=1.0):
    town_night(c, 0)
    for x in (150, 930): street_lamp(c, x, 1500, 1.0, 0)
    crowd(c, 0, 1790, 0.62, frozen=1, kinds=("villager", "teacher", "dad", "mom", "arjun", "villager"), x0=110, dx=172)
    for i in range(14):
        x = (i * 151) % W; y = 500 + (i * 97) % 700
        glow(c, x, y, 60, (1, 0.85, 0.4), 0.5); c.set_source_rgb(1, 0.95, 0.75); c.arc(x, y, 14, 0, 7); c.fill()
    freeze(c, a)


def frozen(c, p, t, d):
    c.save(); camera(c, 1.08 - 0.05 * p); frozen_street(c, t, ease(seg(p, 0, 0.4))); c.restore()


def stopped(c, p, t, d):
    c.save(); camera(c, 1.25, W / 2, 1000); frozen_street(c, t); c.restore(); haze(c, 0.1)
    w = 0.85 + 0.15 * math.sin(t * 16)
    face(c, p, "stark", "shock", arm_out=w, arm_l=1.85 - w)


def light(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.25 * ease(p), 540, 450)
    shop_outside(c, t); freeze(c, 0.6)
    glow(c, 540, 450, 230, (1, 0.85, 0.5), 0.8)
    c.set_source_rgb(1, 0.88, 0.55); rrect(c, 470, 400, 140, 110, 10); c.fill()
    c.set_source_rgb(0.4, 0.26, 0.18); c.set_line_width(8); rrect(c, 470, 400, 140, 110, 10); c.stroke()
    c.restore()


def bed(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p, W / 2, 1200)
    tara_room(c, t)
    tara_in_bed(c, 540, 1560, 0.85, t, emotion="neutral", look=-0.4, blink_seed=0.1)
    person(c, 950, 1830, 0.62, "meera", emotion="shock", look=-1, blink_seed=0.3)
    c.restore()


def tara_cu(c, p, t, emo, **kw):
    c.save(); camera(c, 1.35, W / 2, 1150); tara_room(c, t); c.restore(); haze(c, 0.08)
    glow(c, W / 2, 900, 700, (1, 0.85, 0.6), 0.25)
    c.save(); camera(c, 1.0 + 0.05 * p)
    tara_in_bed(c, W / 2, 2050, 1.7, t, emotion=emo, talk=mouth("tara"), blink_seed=0.1, **kw)
    c.restore()


def quiet(c, p, t, d):
    tara_cu(c, p, t, "neutral", look=0.3)


def sorry(c, p, t, d):
    cu(c, t, "tara"); face(c, p, "kaal", "cry", tears=0.7)


def real(c, p, t, d):
    tara_cu(c, p, t, "smile", tears=0.35)


def cried(c, p, t, d):
    c.save(); camera(c, 1.15, W / 2, 1300)
    tara_room(c, t)
    tara_in_bed(c, 470, 1560, 0.85, t, emotion="smile", look=1, blink_seed=0.1)
    person(c, 830, 1900, 0.95, "kaal", emotion="cry", tears=0.8, look=-1, blink_seed=2)
    c.restore(); glow(c, 620, 1100, 600, (1, 0.85, 0.55), 0.3)


def idea(c, p, t, d):
    cu(c, t, "tara"); face(c, p, "stark", "smile", look=0.2)
    k = seg(p, 0.15, 0.35)
    bulb(c, 820, 520, 1.3, k); sparkles(c, t, 10, (650, 350, 1000, 700), (1, 0.95, 0.5), 20, k)


def town_(c, p, t, d):
    cu(c, t, "tara"); face(c, p, "meera", "angry", look=0.2)


def end(c, p, t, d):
    c.save(); camera(c, 1.2, W / 2, 1300); tara_room(c, t); tara_in_bed(c, 540, 1560, 0.85, t, emotion="smile", blink_seed=0.1); c.restore()
    end_question(c, p, t, "WOULD YOU GIVE 1 MINUTE?", sub="Comment below")


episode(sys.argv[1], dict(burst=burst, frozen=frozen, stopped=stopped, light=light, bed=bed, quiet=quiet, sorry=sorry,
                          real=real, cried=cried, idea=idea, town=town_, end=end),
        events=[("burst", 0.0, "crack", 0.6, {}), ("burst", 0.1, "whoosh", 0.2, {}), ("burst", 0.4, "chime", 0.2, {}),
                ("frozen", 0.0, "drone", 0.2, {"dur": 5.0}), ("light", 0.3, "chime", 0.12, {"base": 1046.5}),
                ("idea", 0.4, "chime", 0.2, {"base": 1568})],
        duck=[("frozen", "light", 0.3), ("sorry", "idea", 0.55)], mood="suspense")
