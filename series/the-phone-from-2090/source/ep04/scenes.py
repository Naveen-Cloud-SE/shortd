import sys, math
sys.path.insert(0, "/home/claude/tools")
from cartoon import *
LBL = "THE PHONE FROM 2090 · EP 4"


def appear(c, p, t, d):
    hut(c, t); c.set_source_rgba(*CYAN, 0.18); c.paint()
    k = seg(p, 0.05, 0.6)
    riya(c, 720, 1600 - 120 * (1 - k), 1.1, hologram=True, streak=True, alpha=k)
    riya(c, 280, 1650, 1.05, holding=True, shock=0.6, blink_seed=0.4)
    ep_label(c, LBL)


def hello(c, p, t, d):
    hut(c, t); c.set_source_rgba(*CYAN, 0.15); c.paint()
    riya(c, W / 2, 1650, 1.35, hologram=True, streak=True, talk=mouth("future"), smile=0.5)
    text(c, "RIYA · 2090", W / 2, 330, 48, CYAN, 1, stroke=8)


def versus(c, p, t, d):
    hut(c, t); c.set_source_rgba(*CYAN, 0.12); c.paint()
    riya(c, 760, 1600, 1.0, hologram=True, streak=True)
    riya(c, 300, 1680, 1.25, holding=True, talk=mouth("riya"), shock=0.2, blink_seed=1.1)


def truth(c, p, t, d):
    hut(c, t); c.set_source_rgba(*CYAN, 0.15); c.paint()
    riya(c, W / 2, 1650, 1.35, hologram=True, streak=True, talk=mouth("future"))
    # flashback bubble: a red ship taking the phone
    k = seg(p, 0.35, 0.5)
    if k > 0:
        c.set_source_rgba(0.05, 0.03, 0.08, 0.9 * k); c.arc(800, 420, 210, 0, 2 * math.pi); c.fill()
        c.save(); c.arc(800, 420, 205, 0, 2 * math.pi); c.clip()
        red_ship(c, 800, 360, 0.55, t, beam=k)
        c.restore()
        c.set_source_rgba(1, 1, 1, k); c.set_line_width(8); c.arc(800, 420, 210, 0, 2 * math.pi); c.stroke()


def order(c, p, t, d):
    hut(c, t, window_glow=0.6); c.set_source_rgba(*CYAN, 0.12); c.paint()
    bolt(c, 540, 520, 0.62, mood="happy")
    riya(c, 760, 1650, 1.15, hologram=True, streak=True, talk=mouth("future"), arm_up=0.6)
    riya(c, 280, 1680, 1.1, holding=True, blink_seed=0.7)


def promise(c, p, t, d):
    night_beach(c, t)
    bolt(c, W / 2, 760, 1.0, talk=mouth("bolt"), mood="happy", wave=0.5)
    riya(c, 230, 1600, 0.95, holding=True, smile=1.0)


def redship(c, p, t, d):
    night_beach(c, t, star_ring=0.0)
    k = seg(p, 0, 0.7)
    red_ship(c, W / 2, -150 + 450 * k, 1.1, t)
    for i, (x, y) in enumerate([(220, 620), (860, 560), (380, 760), (720, 820)]):
        if p > 0.3 + 0.1 * i:
            drone(c, x, y, 0.8, t)
    riya(c, W / 2, 1500, 0.8, holding=True, look_up=1.0, shock=k)


def villain(c, p, t, d):
    night_beach(c, t, star_ring=0.0)
    red_ship(c, W / 2, 380, 1.6, t, beam=0.7)
    c.set_source_rgba(1, 0, 0, 0.12 + 0.1 * math.sin(t * 10)); c.paint()


def end(c, p, t, d):
    night_beach(c, t, star_ring=0.0); red_ship(c, W / 2, 330, 1.3, t, beam=0.9)
    riya(c, W / 2, 1500, 0.8, holding=True, look_up=1.0, shock=0.6)
    end_card(c, p, t, "TO BE CONTINUED...", "FINAL EPISODE TOMORROW")


run(sys.argv[1], dict(appear=appear, hello=hello, versus=versus, truth=truth, order=order, promise=promise, redship=redship, villain=villain, end=end))
