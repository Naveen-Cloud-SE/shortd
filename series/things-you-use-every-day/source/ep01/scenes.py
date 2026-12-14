"""Things You Use Every Day #1: the pen cap hole (Sid + Bixy)"""
import sys, math
sys.path.insert(0, "/home/claude/tools")
from supersid import *


def room_bg(c, t, zoom=1.25):
    c.save(); camera(c, zoom, W / 2, 900); sid_room(c, t); c.restore(); haze(c, 0.1)


def sid_desk(c, p, t, emo="neutral", cap_mouth=0.0, talk=True, look=0.3, **kw):
    """Sid close-up behind his desk; cap_mouth 1 = cap at his mouth, 0 = in hand."""
    c.save(); camera(c, 1.0 + 0.04 * p)
    person(c, W / 2 - 60, 2350, 2.0, "sid", t=t, emotion=emo, talk=mouth("sid") if talk else 0, look=look, blink_seed=0.5, **kw)
    c.restore()
    desk(c, 1660)
    cx = W / 2 - 60 + 120 + 40 * (1 - cap_mouth); cy = 1560 - 560 * cap_mouth
    pen_cap(c, cx, cy, 1.4, -0.5 + 0.9 * cap_mouth)
    pen(c, 760, 1640, 1.2, 1.45)


def bixy_at(c, x, y, s, t, **kw):
    bixy(c, x, y, s, t, talk=mouth("bixy"), **kw)


def hook(c, p, t, d):
    room_bg(c, t)
    chew = 0.85 + 0.15 * math.sin(t * 10) if p < 0.35 else 1 - ease(seg(p, 0.35, 0.55))
    sid_desk(c, p, t, "neutral" if p < 0.4 else "shock", cap_mouth=chew)
    if p > 0.55:
        c.save(); c.translate(W / 2 + 70, 1450); glow(c, 0, -140, 120, (1, 0.95, 0.5), 0.6 * seg(p, 0.55, 0.7)); c.restore()
        text(c, "?", W / 2 + 260, 700, 160, (1, 0.8, 0.2), seg(p, 0.55, 0.7), stroke=14)


def popin(c, p, t, d):
    room_bg(c, t)
    sid_desk(c, p, t, "shock", cap_mouth=0.0, talk=False, look=0.8)
    k = ease(seg(p, 0, 0.35))
    bixy_at(c, 1300 - 380 * k, 640, 0.8, t, wave=1.0 * (1 - seg(p, 0.6, 0.8)))
    sparkles(c, t, 12, (600, 450, 1050, 1000), (0.6, 0.9, 1), 20, k)


def doubt(c, p, t, d):
    room_bg(c, t)
    sid_desk(c, p, t, "angry" if p > 0.4 else "neutral", cap_mouth=0.0, look=0.7)
    bixy(c, 920, 640, 0.8, t, talk=0)


def chew(c, p, t, d):
    room_bg(c, t, 1.4); c.set_source_rgba(1, 1, 1, 0.25); c.paint()
    k = holo(c, W / 2, 1000, 880, 900, ease(seg(p, 0, 0.2)), t)
    if k:
        f = ease(seg(p, 0.25, 0.8))
        person(c, W / 2 - 160, 1440, 0.78, "tara", t=t, emotion="smile" if f < 0.6 else "shock", blink_seed=0.1)
        cx = W / 2 - 160 + 60 + 260 * f; cy = 1440 - 0.78 * 0.9 * 700 + 160 * f
        pen_cap(c, cx, cy, 1.0, f * 3)
        text(c, "OOPS!", W / 2 + 180, 760, 80, (1, 0.4, 0.4), seg(p, 0.75, 0.85), stroke=10)
    bixy_at(c, 900, 520, 0.7, t, thumb=0.0)


def air(c, p, t, d):
    room_bg(c, t, 1.4); c.set_source_rgba(1, 1, 1, 0.25); c.paint()
    holo(c, W / 2, 1000, 880, 1000, 1.0, t)
    airway(c, W / 2, 1060, 1.05, t, 1.0, cap_k=seg(p, 0.05, 0.4), flow=seg(p, 0.45, 0.6))
    if p > 0.5:
        glow(c, W / 2, 1060 + 1.05 * (-340 + 380 + 75 - 160), 90, (0.4, 0.7, 1), 0.6)
    bixy_at(c, 900, 430, 0.7, t, thumb=seg(p, 0.6, 0.8))


def time_(c, p, t, d):
    room_bg(c, t, 1.4); c.set_source_rgba(1, 1, 1, 0.25); c.paint()
    holo(c, W / 2, 1000, 880, 1000, 1.0, t)
    airway(c, W / 2, 1060, 1.05, t, 1.0, cap_k=1, flow=1)
    if p > 0.45:
        c.set_source_rgba(1, 0.25, 0.25, 0.95); rrect(c, 90, 300, 660, 150, 30); c.fill()
        text(c, "STILL AN EMERGENCY", 420, 370, 52, (1, 1, 1), 1)
        text(c, "Get help fast!", 420, 425, 40, (1, 1, 1), 1)
    bixy_at(c, 900, 430, 0.7, t)


def rule(c, p, t, d):
    room_bg(c, t, 1.4); c.set_source_rgba(1, 1, 1, 0.25); c.paint()
    holo(c, W / 2, 1000, 880, 900, 1.0, t)
    for i, (x, col) in enumerate(((330, (0.15, 0.40, 0.90)), (540, (0.90, 0.25, 0.25)), (750, (0.20, 0.65, 0.35)))):
        k = ease(seg(p, 0.05 + 0.1 * i, 0.3 + 0.1 * i))
        pen_cap(c, x, 1120 + 40 * (1 - k), 1.5, 0, True, col)
        glow(c, x, 1120 - 1.5 * 138, 50, (1, 0.95, 0.4), 0.7 * k)
    k = seg(p, 0.45, 0.6)
    c.set_source_rgba(0.2, 0.7, 0.4, k); rrect(c, 210, 1240, 660, 120, 30); c.fill()
    text(c, "SAFETY STANDARD", W / 2, 1300, 58, (1, 1, 1), k)
    text(c, "caps with air holes", W / 2, 1347, 40, (1, 1, 1), k)
    bixy_at(c, 900, 430, 0.7, t, thumb=seg(p, 0.6, 0.8))


def bonus(c, p, t, d):
    room_bg(c, t, 1.4); c.set_source_rgba(1, 1, 1, 0.25); c.paint()
    holo(c, W / 2, 1000, 880, 1000, 1.0, t)
    text(c, "EXTRA FACT", W / 2, 610, 64, (0.2, 0.5, 0.95), 1)
    pen(c, W / 2, 1420, 1.6)
    on = 0.5 + 0.5 * math.sin(t * 3)
    pen_cap(c, W / 2, 1420 - 1.6 * 300 + 150 * 1.5 - 60 * on, 1.5, 0, True)
    air_arrows(c, W / 2, 900 - 60 * on, W / 2 + 0, 700 - 60 * on, t, 1.0, 3)
    text(c, "even pressure = ink stays fresh", W / 2, 690, 44, (0.2, 0.3, 0.5), seg(p, 0.3, 0.45))
    bixy_at(c, 900, 430, 0.7, t)


def never(c, p, t, d):
    room_bg(c, t)
    sid_desk(c, p, t, "smile" if p > 0.5 else "neutral", cap_mouth=0.0, look=0.6, sweat=0.8)
    bixy(c, 920, 640, 0.8, t, talk=0, thumb=seg(p, 0.4, 0.6))


def end(c, p, t, d):
    c.save(); camera(c, 1.05, W / 2, 1100); sid_room(c, t)
    person(c, 420, 1800, 0.8, "sid", t=t, emotion="smile", arm_out=0.9, blink_seed=0.5)
    bixy_at(c, 720, 1050, 0.6, t, wave=1.0, thumb=1.0)
    c.restore()
    end_question(c, p, t, "WHAT SHOULD BIXY EXPLAIN NEXT?", sub="Comment below")


episode(sys.argv[1], dict(hook=hook, popin=popin, doubt=doubt, chew=chew, air=air, time=time_, rule=rule, bonus=bonus,
                          never=never, end=end),
        events=[("hook", 0.0, "boing", 0.12, {}), ("popin", 0.0, "rise", 0.15, {"dur": 0.8}), ("popin", 0.5, "chime", 0.2, {"base": 1568}),
                ("chew", 0.0, "chime", 0.12, {"base": 2093}), ("chew", 2.0, "boing", 0.15, {}), ("air", 0.0, "whoosh", 0.1, {}),
                ("rule", 0.5, "chime", 0.15, {}), ("bonus", 0.0, "chime", 0.15, {"base": 1318.5}), ("never", 0.6, "boing", 0.15, {})],
        duck=[], mood="bouncy")
