import sys, math
sys.path.insert(0, "/home/claude/tools")
from cartoon import *
LBL = "THE PHONE FROM 2090 · EP 3"
TM = json.load(open(f"{sys.argv[1]}/timing.json"))
T0 = TM["lines"][1]["start"]  # countdown starts with the phone's warning


def secs():
    return 60 - max(0, T_ABS[0] - T0)


def hutin(c, p, t, d):
    hut(c, t); riya(c, W / 2, 1600, 1.25, holding=True, shock=0.25, blink_seed=0.5)
    ep_label(c, LBL)


def count(c, p, t, d):
    countdown(c, t, secs())


def riyaq(c, p, t, d):
    hut(c, t); riya(c, W / 2, 1650, 1.4, holding=True, talk=mouth("riya"), blink_seed=0.2)
    text(c, f"0:{int(secs()):02d}", 900, 330, 56, RED, 1, stroke=8)


def window(c, p, t, d):
    hut(c, t, window_glow=0.6)
    bolt(c, 540, 520, 0.62, talk=mouth("bolt"), mood="serious")
    riya(c, 300, 1650, 1.1, holding=True, look_up=0.3, blink_seed=1.4)
    text(c, f"0:{int(secs()):02d}", 900, 330 - 120, 56, RED, 1, stroke=8)


def riyaask(c, p, t, d):
    hut(c, t, window_glow=0.4)
    bolt(c, 540, 520, 0.62, mood="worried")
    riya(c, 640, 1650, 1.2, holding=True, talk=mouth("riya"), blink_seed=2.2)
    text(c, f"0:{int(secs()):02d}", 200, 220, 56, RED, 1, stroke=8)


def town(c, p, t, d):
    phone_screen(c, t, f"0:{int(secs()):02d}", ["If he takes it,", "this town", "DISAPPEARS."], 0.3 + 3.2 * seg(p, 0.05, 0.8), alert=True)


def glowup(c, p, t, d):
    hut(c, t)
    k = seg(p, 0, 1)
    for i in range(8, 0, -1):
        c.set_source_rgba(*CYAN, 0.05 * i * k); c.arc(W / 2, 1180, 60 + 70 * i * k, 0, 2 * math.pi); c.fill()
    riya(c, W / 2, 1650, 1.3, holding=True, shock=k, blink_seed=0.1)
    c.set_source_rgba(1, 1, 1, 0.5 * seg(p, 0.8, 1)); c.paint()


def end(c, p, t, d):
    hut(c, t); c.set_source_rgba(*CYAN, 0.35); c.paint()
    riya(c, W / 2, 1500, 0.9, hologram=True, streak=True, alpha=seg(p, 0, 0.6))
    end_card(c, p, t, "TO BE CONTINUED...", "EPISODE 4 TOMORROW")


run(sys.argv[1], dict(hutin=hutin, count=count, riyaq=riyaq, window=window, riyaask=riyaask, town=town, glowup=glowup, end=end))
