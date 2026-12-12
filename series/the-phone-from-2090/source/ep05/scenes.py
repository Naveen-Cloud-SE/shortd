import sys, math
sys.path.insert(0, "/home/claude/tools")
from cartoon import *
LBL = "THE PHONE FROM 2090 · FINALE"
DRONES = [(200, 600), (880, 560), (360, 760), (720, 820), (540, 640)]


def recap(c, p, t, d):
    night_beach(c, t, star_ring=0.0); red_ship(c, W / 2, 300, 1.2, t, beam=0.5)
    for x, y in DRONES: drone(c, x, y, 0.7, t)
    riya(c, W / 2, 1500, 0.85, holding=True, look_up=1.0, shock=0.4)
    ep_label(c, LBL)


def villain(c, p, t, d):
    night_beach(c, t, star_ring=0.0); red_ship(c, W / 2, 400, 1.7, t, beam=0.8)
    c.set_source_rgba(1, 0, 0, 0.12 + 0.1 * math.sin(t * 10)); c.paint()
    text(c, "0:10", W / 2, 1000, 120, RED, 1, stroke=12)


def throw(c, p, t, d):
    night_beach(c, t, star_ring=0.0); red_ship(c, W / 2, 290, 0.9, t)
    riya(c, 260, 1550, 1.0, arm_up=1.0, talk=mouth("riya"))
    bolt(c, 830, 800, 0.75, mood="happy")
    k = seg(p, 0.15, 0.95)  # the phone flies in an arc
    px, py = 300 + (790 - 300) * k, 840 + (800 - 840) * k - 420 * math.sin(math.pi * k)
    c.save(); c.translate(px, py); c.rotate(t * 10)
    c.set_source_rgb(0.12, 0.12, 0.16); rrect(c, -28, -48, 56, 96, 10); c.fill()
    c.set_source_rgba(*CYAN, 0.95); rrect(c, -22, -41, 44, 82, 7); c.fill(); c.restore()
    for i in range(1, 6):
        kk = max(0, k - i * 0.04)
        x, y = 300 + 490 * kk, 840 - 40 * kk - 420 * math.sin(math.pi * kk)
        c.set_source_rgba(*CYAN, 0.35 - i * 0.06); c.arc(x, y, 18 - 2 * i, 0, 2 * math.pi); c.fill()


def portal_(c, p, t, d):
    night_beach(c, t, star_ring=0.0); red_ship(c, W / 2, 290, 0.9, t)
    portal(c, W / 2, 520, 380 * seg(p, 0.2, 0.9), t, k=seg(p, 0.2, 0.5))
    bolt(c, W / 2, 980, 0.85, talk=mouth("bolt"), mood="serious", wave=1.0)


def suck(c, p, t, d):
    night_beach(c, t, star_ring=0.0)
    portal(c, W / 2, 520, 380, t)
    k = seg(p, 0.1, 0.85)
    red_ship(c, W / 2, 230 + 290 * k, 0.9 * (1 - k) + 0.02, t)
    for i, (x, y) in enumerate(DRONES):
        kk = seg(p, 0.05 + 0.08 * i, 0.6 + 0.08 * i)
        drone(c, x + (W / 2 - x) * kk, y + (520 - y) * kk, 0.7 * (1 - kk) + 0.01, t)
    bolt(c, 250, 1050, 0.6, mood="serious")
    riya(c, 830, 1600, 0.9, look_up=0.6, shock=0.4)


def quiet(c, p, t, d):
    k = seg(p, 0, 0.6)
    night_beach(c, t, star_ring=1 - k)
    portal(c, W / 2, 520, 380 * (1 - k), t, k=1 - k)
    text(c, "12:00", W / 2, 360, 120, ACCENT, seg(p, 0.4, 0.6), stroke=12)
    bolt(c, 330, 1000, 0.7, mood="happy")
    riya(c, 780, 1600, 0.95, smile=1.0)


def final(c, p, t, d):
    phone_screen(c, t, "12:00", ["You did it.", "Thank you.", "Love, Riya"], 0.3 + 3.2 * seg(p, 0.05, 0.85))


def goodbye(c, p, t, d):
    night_beach(c, t, star_ring=0.0); ship(c, W / 2, 290, 1.0, t, beam=1.0)
    bolt(c, W / 2, 900 - 450 * seg(p, 0.5, 1), 0.8, talk=mouth("bolt"), mood="happy", wave=1.0)
    riya(c, 250, 1600, 0.9, smile=1.0, look_up=0.6)


def riyabye(c, p, t, d):
    night_beach(c, t, star_ring=0.0); ship(c, W / 2, 280 - 300 * seg(p, 0.4, 1), 0.7, t)
    riya(c, W / 2, 1650, 1.3, arm_up=1.0, talk=mouth("riya"), smile=1.0, look_up=0.5)


def end(c, p, t, d):
    sky(c, (0.42, 0.30, 0.62), (1.0, 0.62, 0.42)); sun(c, 760, 760, 90); sea_and_sand(c, t)
    riya(c, 330, 1450, 0.8, smile=1.0, blink_seed=0.4)
    end_card(c, p, t, "THE END", "NEW STORY TOMORROW", dim=True)


run(sys.argv[1], dict(recap=recap, villain=villain, throw=throw, portal=portal_, suck=suck, quiet=quiet, final=final, goodbye=goodbye, riyabye=riyabye, end=end))
