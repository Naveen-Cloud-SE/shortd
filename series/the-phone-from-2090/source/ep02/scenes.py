import sys, math
sys.path.insert(0, "/home/claude/tools")
from cartoon import *
LBL = "THE PHONE FROM 2090 · EP 2"


def recap(c, p, t, d):
    night_beach(c, t); ship(c, W / 2, 260, 1.0, t, beam=0.4)
    riya(c, W / 2, 1450, 1.0, holding=True, look_up=0.6, blink_seed=0.3)
    text(c, "PREVIOUSLY...", W / 2, 330 + 0, 0.1, WHITE, 0)
    ep_label(c, LBL)


def beamdown(c, p, t, d):
    night_beach(c, t); ship(c, W / 2, 290, 1.1, t, beam=1.0)
    bolt(c, W / 2, 380 + 420 * seg(p, 0.1, 0.95), 0.75, mood="happy")
    riya(c, 230, 1450, 0.8, look_up=1.0, shock=0.3, holding=True)
    ep_label(c, LBL)


def hello(c, p, t, d):
    night_beach(c, t); ship(c, W / 2, 270, 0.8, t, beam=0.5)
    bolt(c, 760, 760, 0.85, talk=mouth("bolt"), mood="happy", wave=1.0)
    riya(c, 300, 1500, 1.05, holding=True, shock=0.2)


def hide(c, p, t, d):
    night_beach(c, t)
    bolt(c, 800, 700, 0.7, mood="worried")
    riya(c, 400, 1600, 1.3, hide_phone=True, talk=mouth("riya"), blink_seed=1.3)
    # the hidden phone buzzes behind her back
    if p > 0.5:
        for k in range(3):
            c.set_source_rgba(*CYAN, 0.6); c.set_line_width(6)
            c.arc(530, 1220, 30 + 22 * k + 8 * math.sin(t * 20), -0.6, 0.6); c.stroke()


def msg(c, p, t, d):
    phone_screen(c, t, "12:00", ["New message!", "Don't trust", "the robot. RUN!"], 0.3 + 3.2 * seg(p, 0.05, 0.75), alert=True)


def run_(c, p, t, d):
    night_beach(c, t)
    x = 150 + 800 * seg(p, 0, 1)
    riya(c, x, 1450, 0.9, walk=1.6, shock=0.3, holding=True)
    for i in range(4):  # speed lines
        c.set_source_rgba(1, 1, 1, 0.4); c.set_line_width(6)
        c.move_to(x - 160 - 60 * i, 1000 + 70 * i); c.line_to(x - 320 - 60 * i, 1000 + 70 * i); c.stroke()


def chase(c, p, t, d):
    night_beach(c, t); ship(c, W / 2, 270, 0.7, t)
    bolt(c, 220 + 500 * seg(p, 0, 1), 760, 0.9, talk=mouth("bolt"), mood="worried", wave=0.7, tilt=0.15)
    riya(c, 960, 1450, 0.75, walk=1.6, holding=True)


def end(c, p, t, d):
    night_beach(c, t); ship(c, W / 2, 300, 1.0, t, beam=0.6); bolt(c, W / 2, 900, 0.6, mood="worried")
    end_card(c, p, t, "TO BE CONTINUED...", "EPISODE 3 TOMORROW")


run(sys.argv[1], dict(recap=recap, beamdown=beamdown, hello=hello, hide=hide, msg=msg, run=run_, chase=chase, end=end))
