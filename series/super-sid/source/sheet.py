import sys, math
sys.path.insert(0, "/home/claude/tools")
import hd2d
from hd2d import *

def cape(c, x, y, s, t, col=(0.7, 0.18, 0.22)):
    wave = 30 * math.sin(t * 4)
    c.new_path(); c.move_to(x - 85 * s, y - 640 * s); c.line_to(x + 85 * s, y - 640 * s)
    c.curve_to(x + 160 * s, y - 400 * s, x + 200 * s + wave * s, y - 200 * s, x + 230 * s + wave * s, y - 60 * s)
    c.curve_to(x + 80 * s, y - 20 * s, x - 80 * s, y - 20 * s, x - 230 * s + wave * s, y - 60 * s)
    c.curve_to(x - 200 * s + wave * s, y - 200 * s, x - 160 * s, y - 400 * s, x - 85 * s, y - 640 * s); c.close_path()
    shaded(c, col, x - 230 * s, y - 640 * s, x + 230 * s, y, 0.15, 0.3)

def emblem(c, x, y, s):
    c.new_path(); c.arc(x, y, 44 * s, 0, 7); shaded(c, (1, 0.82, 0.25), x - 44 * s, y - 44 * s, x + 44 * s, y + 44 * s, 0.3, 0.2)
    c.set_source_rgb(0.7, 0.18, 0.22); c.move_to(x, y - 30 * s)
    for k in range(1, 10):
        r = 30 * s if k % 2 == 0 else 13 * s; a = -math.pi / 2 + k * math.pi / 5
        c.line_to(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path(); c.fill()

W2, H2 = 1920, 1080
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W2, H2); c = cairo.Context(surf)
g = cairo.LinearGradient(0, 0, 0, H2); g.add_color_stop_rgb(0, 0.86, 0.93, 1.0); g.add_color_stop_rgb(1, 1.0, 0.95, 0.86)
c.set_source(g); c.paint()
hd2d.T_ABS[0] = 1.0
text(c, "MEET SID", W2 / 2, 90, 80, (0.95, 0.55, 0.1), 1, stroke=12)
for x, lab, sub in ((360, "EVERYDAY SID", "24, curious, a bit lazy"), (960, "SUPER SID", "in his dream"), (1560, "SLEEPY SID", "the real ending")):
    text(c, lab, x, 1000, 48, (0.15, 0.2, 0.4), 1)
    text(c, sub, x, 1045, 28, (0.35, 0.4, 0.55), 1)
person(c, 360, 940, 0.7, "sid", t=1.0, emotion="smile", look=0.2, blink_seed=0.5)
glow(c, 960, 560, 420, (1, 0.9, 0.5), 0.5)
cape(c, 960, 930, 0.7, 1.0)
person(c, 960, 930, 0.7, "sid", t=1.0, emotion="smile", arm_out=1.0, arm_l=0.15, blink_seed=0.5)
emblem(c, 960, 930 - 0.7 * 1.08 * 470, 0.7)
for i in range(10):
    a = i * 0.63; c.set_source_rgba(1, 1, 1, 0.9); c.arc(960 + 330 * math.cos(a), 560 + 330 * math.sin(a), 6, 0, 7); c.fill()
person(c, 1560, 940, 0.7, "sid_sleepy", t=1.0, emotion="sleep", blink_seed=0.5)
text(c, "Z", 1700, 330, 70, (0.4, 0.5, 0.9), 1); text(c, "z", 1750, 260, 50, (0.4, 0.5, 0.9), 0.8)
surf.write_to_png("/home/claude/supersid/Sid character look.png")
