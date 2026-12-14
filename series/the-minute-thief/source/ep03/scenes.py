"""The Minute Thief, Part 3: The Secret"""
import sys; sys.path.insert(0, "/home/claude/thief")
from common_t import *


def open_(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.15 * ease(p), 800, 1150)
    shop_outside(c, t)
    glow(c, 815, 1150, 300, (1, 0.85, 0.5), 0.6)
    c.set_source_rgb(1, 0.88, 0.6); rrect(c, 730, 960, 170, 380, 20); c.fill()
    c.save(); c.translate(730, 0); c.scale(0.25, 1); c.translate(-730, 0)
    c.new_path(); rrect(c, 730, 960, 170, 380, 20); shaded(c, (0.45, 0.28, 0.18), 730, 960, 900, 1340); c.restore()
    person(c, 380, 1780, 0.66, "meera", emotion="neutral", look=1, walk=0.8 * (1 - p), blink_seed=0.3)
    person(c, 580, 1785, 0.64, "stark", emotion="neutral", look=1, walk=0.8 * (1 - p), blink_seed=0.8)
    c.restore()


def table(c):
    c.new_path(); rrect(c, 80, 1580, 920, 90, 20); shaded(c, (0.62, 0.40, 0.25), 80, 1580, 1000, 1670)
    for x in (300, 780):
        c.set_source_rgb(1, 1, 1); rrect(c, x - 45, 1500, 90, 80, 18); c.fill()
        c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(4)
        for k in range(2):
            c.move_to(x - 10 + 20 * k, 1490); c.curve_to(x - 25 + 20 * k, 1450, x + 5 + 20 * k, 1430, x - 10 + 20 * k, 1390); c.stroke()


def tea(c, p, t, d):
    cu(c, t, "shop"); glow(c, W / 2, 900, 700, (1, 0.85, 0.5), 0.25)
    c.save(); camera(c, 1.0 + 0.04 * p)
    person(c, W / 2, 2150, 1.6, "kaal", emotion="smile", talk=mouth("kaal"), blink_seed=2)
    table(c); c.restore()


def angry(c, p, t, d):
    cu(c, t, "shop"); face(c, p, "stark", "angry", look=0.3)


def photo(c, p, t, d):
    cu(c, t, "shop", dim=0.15)
    k = ease(seg(p, 0, 0.6))
    c.save(); c.translate(W / 2, 1000); c.scale(0.3 + 0.7 * abs(math.cos((1 - k) * math.pi / 2)), 1); c.translate(-W / 2, -1000)
    photo_frame(c, W / 2, 1000, 1.25, t); c.restore()


def tara(c, p, t, d):
    cu(c, t, "shop", dim=0.1)
    face(c, p, "kaal", "sad", look=0.2)
    photo_frame(c, 880, 1500, 0.5, t)


def jars(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.1 * ease(p), W / 2, 1000)
    shop_inside(c, t)
    c.set_source_rgba(0.35, 0.2, 0.1, 0.35); c.paint()
    names = ["MEERA", "STARK", "TEACHER", "BAKER", "MAYOR", "GRANNY"]
    for i, n in enumerate(names):
        x = 220 + (i % 3) * 320; y = 1000 + (i // 3) * 480
        c.new_path(); c.rectangle(40, y, W - 80, 24); shaded(c, (0.62, 0.40, 0.25), 40, y, W - 40, y + 24)
        jar(c, x, y, 2.1, t + i, n[:7], (i % 3) * 0.3)
    c.restore()


def math_(c, p, t, d):
    cu(c, t, "shop"); glow(c, W / 2, 900, 700, (1, 0.85, 0.55), 0.25)
    face(c, p, "kaal", "neutral")
    text(c, "3 MIN x EVERYONE = 1 DAY", W / 2, 360, 58, (1, 0.85, 0.35), seg(p, 0.2, 0.4), stroke=10)


def dying(c, p, t, d):
    cu(c, t, "shop"); face(c, p, "meera", "sad", look=0.4)


def cannot(c, p, t, d):
    cu(c, t, "shop", dim=0.15); face(c, p, "kaal", "cry", tears=seg(p, 0, 0.3))


def bell(c, p, t, d):
    c.save(); camera(c, 1.6 + 0.2 * ease(p), W / 2, 700)
    night_tower_town(c, t, 6 * 60 - 12 - 400 * ease(p), 0)
    c.restore()
    bell_rings(c, W / 2, 600, t, 0.9)
    n = min(13, 1 + int(p * 14))
    text(c, str(n), W / 2, 1220, 150, (1, 0.85, 0.35), 1, stroke=16)


def crack(c, p, t, d):
    c.save(); camera(c, 1.6, W / 2, 1200); shop_inside(c, t, dim=0.15)
    for row, y in enumerate((900, 1180)):
        for k in range(7):
            x = 80 + k * 155 + (row % 2) * 40
            cracks(c, x, y, 0.95, ease(seg(p, 0.1 + 0.08 * ((k + row) % 5), 0.9)), seed=k + row * 7)
    c.restore()
    sh = 6 * math.sin(t * 40) * seg(p, 0.5, 1)
    c.translate(sh, 0)


def end(c, p, t, d):
    c.save(); camera(c, 1.6, W / 2, 1200); shop_inside(c, t, dim=0.2)
    for k in range(7): cracks(c, 80 + k * 155, 1180, 0.95, 1, k)
    c.restore()
    end_question(c, p, t, "VILLAIN OR FATHER?", sub="Comment below")


episode(sys.argv[1], dict(open=open_, tea=tea, angry=angry, photo=photo, tara=tara, jars=jars, math=math_, dying=dying,
                          cannot=cannot, bell=bell, crack=crack, end=end),
        events=[("open", 0.2, "creak", 0.25, {}), ("photo", 0.0, "chime", 0.12, {"base": 1046.5}),
                ("bell", 0.0, "bell", 0.35, {}), ("bell", 1.0, "bell", 0.3, {}), ("bell", 2.0, "bell", 0.3, {}),
                ("crack", 0.3, "crack", 0.5, {}), ("crack", 0.9, "crack", 0.5, {}), ("crack", 1.5, "crack", 0.6, {}),
                ("crack", 1.7, "drone", 0.2, {"dur": 4.0})],
        duck=[("bell", "end", 0.4)], mood="suspense")
