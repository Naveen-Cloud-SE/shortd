"""The Minute Thief, Part 2: Run!"""
import sys; sys.path.insert(0, "/home/claude/thief")
from common_t import *


def door(c, p, t, d):
    c.save(); camera(c, 1.1 + 0.1 * ease(p), 700, 1150)
    shop_outside(c, t)
    c.set_source_rgb(1, 0.85, 0.55); rrect(c, 730, 960, 170, 380, 20); c.fill()
    person(c, 815, 1340, 0.42, "kaal", emotion="neutral", talk=mouth("kaal"), light=0.85, blink_seed=2)
    lantern(c, 880, 1150, 0.6)
    person(c, 260, 1800, 0.7, "meera", emotion="shock", look=1, blink_seed=0.3)
    person(c, 480, 1805, 0.68, "stark", emotion="shock", look=1, blink_seed=0.8)
    c.restore()


def run(c, p, t, d):
    c.save(); c.translate(-260 * p, 0); camera(c, 1.05)
    town_night(c, t)
    for x in (150, 650, 1150): street_lamp(c, x, 1500, 1.0, t)
    c.restore()
    for i in range(10):
        y = 1450 + i * 40; x = (i * 211 - t * 1400) % 1300 - 100
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(6); c.move_to(x, y); c.line_to(x + 140, y); c.stroke()
    k = ease(p)
    person(c, 260 + 420 * k, 1800, 0.72, "meera", walk=2.6, emotion="shock", look=-0.8, blink_seed=0.3)
    person(c, 120 + 420 * k, 1805, 0.70, "stark", walk=2.6, emotion="shock", look=-0.8, blink_seed=0.8)


def run2(c, p, t, d):
    cu(c, t, "night")
    c.save(); c.translate(0, -25 * abs(math.sin(t * 7)))
    face(c, p, "meera", "shock", look=-0.8)
    c.restore()


def ticks(c, p, t, d):
    c.save(); camera(c, 1.05)
    town_night(c, t)
    for i, (x, y) in enumerate(((150, 900), (420, 1010), (700, 880), (960, 980), (300, 1180), (820, 1170))):
        sh = 8 * math.sin(t * 30 + i)
        clock_face(c, x + sh, y, 70 + 10 * (i % 2), 6 * 60 - 12, jitter=3, t=t + i)
        if ((t * 2 + i * 0.3) % 1) < 0.35:
            text(c, "TICK", x, y - 120, 46, (1, 0.9, 0.4), 1, stroke=8)
    c.restore()


def home(c, p, t, d):
    town_night(c, t)
    c.new_path(); c.rectangle(200, 700, 680, 640); shaded(c, (0.62, 0.84, 0.78), 200, 700, 880, 1340, 0.1, 0.2)
    c.new_path(); c.move_to(170, 710); c.line_to(540, 480); c.line_to(910, 710); c.close_path(); shaded(c, (0.92, 0.42, 0.35), 170, 480, 910, 710)
    sq = 1 - 0.85 * (1 - ease(seg(p, 0.4, 0.7)))
    c.set_source_rgb(1, 0.88, 0.6); rrect(c, 450, 1000, 180, 340, 16); c.fill()
    c.save(); c.translate(450, 0); c.scale(sq, 1); c.translate(-450, 0)
    c.new_path(); rrect(c, 450, 1000, 180, 340, 16); shaded(c, (0.45, 0.28, 0.18), 450, 1000, 630, 1340); c.restore()
    if p < 0.45:
        person(c, 380 + 120 * ease(p / 0.45), 1700, 0.62, "meera", walk=2.4, emotion="shock", blink_seed=0.3)
        person(c, 260 + 150 * ease(p / 0.45), 1705, 0.6, "stark", walk=2.4, emotion="shock", blink_seed=0.8)


def safe(c, p, t, d):
    cu(c, t, "room")
    face(c, p, "stark", "smile", sweat=0.9, look=-0.3)


def gone(c, p, t, d):
    c.save(); camera(c, 1.3, W / 2, 900); bedroom(c, t, box=False); c.restore()
    c.set_source_rgba(1, 0.95, 0.7, 0.2); c.paint()
    wrist(c, 600, 1480, 1.25, t, 0, watch=False)
    text(c, "?", 820, 1150, 200, (1, 0.3, 0.3), seg(p, 0.3, 0.5), stroke=16)


def door2(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p); wood_door(c, t, ["Come back", "tonight.", "Alone.  - K"], 1, 0.55)
    person(c, 900, 2250, 1.4, "stark", emotion="shock", look=-1, blink_seed=0.8)
    c.restore()


def note(c, p, t, d):
    c.save(); camera(c, 1.6 + 0.15 * ease(p), 540, 620); wood_door(c, t, ["Come back", "tonight.", "Alone.  - K"], 1, 0.55); c.restore()


def together(c, p, t, d):
    cu(c, t, "room"); face(c, p, "meera", "angry", look=0.3)


def tower(c, p, t, d):
    tower_cu(c, p, t, 6 * 60 - 12, 2.0, label="-12 MIN")


def end(c, p, t, d):
    c.save(); camera(c, 1.1, W / 2, 900); shop_outside(c, t); c.restore()
    end_question(c, p, t, "SHOULD THEY GO BACK?", sub="Comment below")


episode(sys.argv[1], dict(door=door, run=run, run2=run2, ticks=ticks, home=home, safe=safe, gone=gone, door2=door2, note=note,
                          together=together, tower=tower, end=end),
        events=[("door", 0.0, "creak", 0.25, {}), ("run", 0.0, "whoosh", 0.15, {}), ("home", 0.9, "thud", 0.5, {}),
                ("gone", 0.2, "drone", 0.15, {"dur": 2.5}), ("note", 0.0, "drone", 0.15, {"dur": 3.0}), ("tower", 0.0, "bell", 0.35, {"base": 164.8})],
        duck=[("note", "together", 0.5)], mood="suspense")
