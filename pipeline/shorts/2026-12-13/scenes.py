import math, sys
sys.path.insert(0, "/home/claude/tools")
from shortkit import *

CX, CY = W / 2, 760   # illustration centre


def window_front(c, scale=1.0, fog=0.0, hole_pulse=0.0, cx=CX, cy=CY):
    c.save()
    c.translate(cx, cy)
    c.scale(scale, scale)
    w, h = 440, 620
    # frame
    rrect(c, -w / 2 - 40, -h / 2 - 40, w + 80, h + 80, 200)
    c.set_source_rgb(0.86, 0.88, 0.92); c.fill()
    rrect(c, -w / 2 - 14, -h / 2 - 14, w + 28, h + 28, 180)
    c.set_source_rgb(0.62, 0.66, 0.72); c.fill()
    # sky
    rrect(c, -w / 2, -h / 2, w, h, 170)
    c.save(); c.clip_preserve()
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2)
    g.add_color_stop_rgb(0, 0.20, 0.50, 0.95); g.add_color_stop_rgb(1, 0.65, 0.85, 1.0)
    c.set_source(g); c.fill()
    for i, (x, y, r) in enumerate([(-90, 120, 70), (-20, 140, 90), (80, 120, 70), (40, 200, 110), (-120, 220, 90)]):
        c.set_source_rgba(1, 1, 1, 0.95); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    if fog > 0:
        c.set_source_rgba(0.85, 0.9, 0.95, 0.85 * fog); c.paint()
        for i in range(30):
            c.set_source_rgba(1, 1, 1, 0.5 * fog)
            c.arc(-180 + (i * 53) % 360, -260 + (i * 97) % 520, 6 + i % 7, 0, 2 * math.pi); c.fill()
    c.restore()
    # glare
    c.set_source_rgba(1, 1, 1, 0.18)
    c.move_to(-150, -250); c.line_to(-60, -280); c.line_to(-170, 60); c.line_to(-200, 20); c.close_path(); c.fill()
    # the hole (bottom-centre)
    hx, hy = 0, h / 2 - 70
    if hole_pulse > 0:
        r = 26 + 10 * math.sin(hole_pulse * 8)
        c.set_source_rgba(*RED, 0.9); c.set_line_width(5 / scale); c.arc(hx, hy, r, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(0.15, 0.15, 0.2); c.arc(hx, hy, 6, 0, 2 * math.pi); c.fill()
    c.restore()


PANE_X = {"inner": CX - 230, "middle": CX - 20, "outer": CX + 200}
PANE_W = {"inner": 26, "middle": 34, "outer": 56}
TOP, BOT = 420, 1100
HOLE_Y = 1020


def cross_section(c, labels=1.0, glow=None, crack=0.0, hole_hi=0.0):
    text(c, "CABIN", CX - 380, 330, 44, SKY, labels)
    text(c, "OUTSIDE", CX + 360, 330, 44, (0.7, 0.8, 0.9), labels)
    for name in ["inner", "middle", "outer"]:
        x, w = PANE_X[name], PANE_W[name]
        col = (0.75, 0.88, 1.0)
        a = 0.55
        if glow and name in glow:
            col, a = glow[name]
        if name == "middle":
            rrect(c, x - w / 2, TOP, w, HOLE_Y - 18 - TOP, 10); c.set_source_rgba(*col, a); c.fill()
            rrect(c, x - w / 2, HOLE_Y + 18, w, BOT - HOLE_Y - 18, 10); c.set_source_rgba(*col, a); c.fill()
            if hole_hi > 0:
                c.set_source_rgba(*RED, hole_hi); c.set_line_width(6); c.arc(x, HOLE_Y, 46, 0, 2 * math.pi); c.stroke()
        else:
            rrect(c, x - w / 2, TOP, w, BOT - TOP, 12); c.set_source_rgba(*col, a); c.fill()
    if crack > 0:
        x = PANE_X["outer"]
        c.set_source_rgba(1, 1, 1, crack); c.set_line_width(5)
        pts = [(x, 560), (x - 18, 620), (x + 14, 680), (x - 10, 760), (x + 18, 830)]
        c.move_to(*pts[0])
        for px, py in pts[1:int(1 + crack * 4)]:
            c.line_to(px, py)
        c.stroke()
    names = [("INNER", "scratch guard", "inner"), ("MIDDLE", "has the hole", "middle"), ("OUTER", "the real wall", "outer")]
    for i, (n, sub, key) in enumerate(names):
        k = seg(labels, i * 0.25, i * 0.25 + 0.3)
        if k > 0:
            text(c, n, PANE_X[key], 1170, 40, ACCENT, k)
            text(c, sub, PANE_X[key], 1220, 28, WHITE, 0.8 * k, weight=cairo.FONT_WEIGHT_NORMAL)


def arrow(c, x1, y, x2, rgb, a, width=14):
    c.set_source_rgba(*rgb, a); c.set_line_width(width)
    c.move_to(x1, y); c.line_to(x2 - 24, y); c.stroke()
    c.move_to(x2, y); c.line_to(x2 - 40, y - 26); c.line_to(x2 - 40, y + 26); c.close_path(); c.fill()


def hook(c, p, t, d):
    z = 1 + 1.4 * seg(p, 0.35, 0.9)
    # zoom toward hole: hole sits at (CX, CY+240) at scale 1
    cy = CY - 240 * (z - 1) * 0.9
    window_front(c, z, hole_pulse=t if p > 0.3 else 0, cy=cy)
    if p > 0.45:
        k = seg(p, 0.45, 0.6)
        text(c, "THIS HOLE?", CX, 360, 80, ACCENT, k, stroke=12)


def layers(c, p, t, d):
    cross_section(c, labels=seg(p, 0.05, 1.0), glow={"inner": ((0.9, 0.95, 1.0), 0.85)} if p > 0.6 else None)


def pressure(c, p, t, d):
    cross_section(c, labels=1.0, hole_hi=seg(p, 0.35, 0.45) * (0.5 + 0.5 * math.sin(t * 6)),
                  glow={"outer": (RED, 0.35 + 0.5 * seg(p, 0.6, 0.8))})
    # pushing arrows in cabin
    for i, y in enumerate([560, 720, 880]):
        off = 30 * math.sin(t * 5 + i)
        arrow(c, CX - 470, y, CX - 280 + off, SKY, 0.9, 16)
    # air particles flowing through the hole into the gap
    if p > 0.3:
        for i in range(14):
            u = ((t * 0.6 + i / 14) % 1.0)
            x0, x1 = PANE_X["inner"] + 20, PANE_X["outer"] - 40
            x = x0 + (x1 - x0) * u
            y = HOLE_Y + 70 * math.sin(i * 1.7) * (1 - abs(2 * u - 1)) ** 2 - (300 * (u - 0.6) if u > 0.6 else 0) * (i % 3) / 2
            c.set_source_rgba(*SKY, 0.9); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()
    if p > 0.65:
        k = seg(p, 0.65, 0.8)
        for y in [600, 780, 960]:
            arrow(c, PANE_X["middle"] + 40, y, PANE_X["outer"] - 34, RED, k, 12)
        text(c, "ALL THE PRESSURE", PANE_X["outer"], 1290 - 40, 0.1, RED, 0)  # spacer (keeps layout)


def backup(c, p, t, d):
    cr = seg(p, 0.45, 0.65)
    mid = seg(p, 0.05, 0.25)
    cross_section(c, labels=1.0, crack=cr,
                  glow={"middle": (GREEN, 0.4 + 0.45 * mid), "outer": (RED, 0.35 if cr == 0 else 0.6)})
    text(c, "SPARE", PANE_X["middle"], 380, 52, GREEN, mid, stroke=10)
    if cr > 0.9:
        k = seg(p, 0.7, 0.85)
        text(c, "MIDDLE TAKES OVER", CX, 1290 - 20, 0.1, GREEN, 0)
        c.set_source_rgba(*GREEN, 0.25 * k + 0.15 * k * math.sin(t * 8))
        rrect(c, PANE_X["middle"] - 40, TOP - 20, 80, BOT - TOP + 40, 30); c.fill()


def fog(c, p, t, d):
    f = 1 - seg(p, 0.25, 0.9)
    window_front(c, 1.0, fog=f, hole_pulse=t)
    # vapour escaping out of the hole
    for i in range(10):
        u = (t * 0.7 + i / 10) % 1.0
        x = CX + 60 * math.sin(i * 2.1) * u
        y = CY + 240 - 30 + 160 * u
        c.set_source_rgba(1, 1, 1, 0.6 * (1 - u) * (0.3 + f)); c.arc(x, y, 10 + 18 * u, 0, 2 * math.pi); c.fill()
    text(c, "NO FOG", CX, 350, 70, SKY, seg(p, 0.7, 0.85), stroke=10)


def end(c, p, t, d):
    window_front(c, 0.85 + 0.03 * math.sin(t * 2), hole_pulse=t, cy=CY - 40)
    k = seg(p, 0.4, 0.55)
    rrect(c, CX - 230, 1160 - 50, 460, 100, 50)
    c.set_source_rgba(*RED, k); c.fill()
    text(c, "FOLLOW  +", CX, 1160, 50, WHITE, k)


SCENES = dict(hook=hook, layers=layers, pressure=pressure, backup=backup, fog=fog, end=end)

if __name__ == "__main__":
    folder = sys.argv[1]
    if sys.argv[2] == "snap":
        snapshot(folder, SCENES, [float(x) for x in sys.argv[3:]], f"{folder}/snap")
    else:
        tmp, total = render(folder, SCENES)
        print(finish(folder, tmp, total))
