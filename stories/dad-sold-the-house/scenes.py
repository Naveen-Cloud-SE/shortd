"""Dad Sold the House: HD 2D emotional story Short."""
import sys, math
sys.path.insert(0, "/home/claude/tools")
import shortkit
from hd2d import *

shortkit.CAPTION.update({"words": 1, "y": 1560, "size": 128})
DUSK = ((0.30, 0.22, 0.45), (0.98, 0.58, 0.40))
NIGHT = ((0.03, 0.04, 0.10), (0.10, 0.12, 0.24))


def ground(c, col, y=1500):
    g = cairo.LinearGradient(0, y, 0, H)
    g.add_color_stop_rgb(0, *col); g.add_color_stop_rgb(1, *dk(col, 0.5))
    c.set_source(g); c.rectangle(-200, y, W + 400, H - y + 200); c.fill()


def city(c, off, col, a=1.0):
    c.set_source_rgba(*col, a)
    for i in range(14):
        x = -100 + i * 95 + off
        h = 180 + (i * 73) % 220
        c.rectangle(x, 1150 - h, 85, h + 400); c.fill()


def house(c, x, y, lights_on=False, sold=1.0, t=0):
    """Family house with a gate and a SOLD board. (x,y) = ground centre."""
    wall = (0.92, 0.84, 0.70)
    c.new_path(); c.rectangle(x - 300, y - 520, 600, 520); shaded(c, wall, x - 300, y - 520, x + 300, y, 0.1, 0.25)
    c.new_path(); c.move_to(x - 340, y - 510); c.line_to(x, y - 720); c.line_to(x + 340, y - 510); c.close_path()
    shaded(c, (0.62, 0.24, 0.18), x - 340, y - 720, x + 340, y - 510)
    for wx, wy in ((-190, -420), (110, -420), (-190, -220)):  # windows
        col = (1.0, 0.82, 0.45) if lights_on else (0.18, 0.2, 0.28)
        c.set_source_rgb(*col); rrect(c, x + wx, y + wy, 90, 110, 10); c.fill()
        c.set_source_rgb(*dk(wall, 0.35)); c.set_line_width(8); rrect(c, x + wx, y + wy, 90, 110, 10); c.stroke()
    c.new_path(); rrect(c, x + 80, y - 260, 120, 260, 12); shaded(c, (0.45, 0.28, 0.18), x + 80, y - 260, x + 200, y)  # door
    # gate + fence
    c.set_source_rgb(0.15, 0.15, 0.18); c.set_line_width(10)
    for k in range(-9, 10):
        xx = x + k * 42
        c.move_to(xx, y + 40); c.line_to(xx, y - 150); c.stroke()
    c.set_line_width(14); c.move_to(x - 400, y - 120); c.line_to(x + 400, y - 120); c.stroke()
    c.move_to(x - 400, y + 10); c.line_to(x + 400, y + 10); c.stroke()
    if sold > 0:  # SOLD board on the gate
        c.save(); c.translate(x + 230, y - 150); c.rotate(-0.06 + 0.02 * math.sin(t * 2))
        c.new_path(); rrect(c, -110, -70, 220, 120, 10); shaded(c, (0.85, 0.1, 0.12), -110, -70, 110, 50)
        text(c, "SOLD", 0, -10, 70, WHITE, sold)
        c.restore()


def phone(c, x, y, s, t, lines, glow_col=(0.4, 0.75, 1.0)):
    c.save(); c.translate(x, y); c.scale(s, s)
    glow(c, 0, 0, 420, glow_col, 0.25)
    c.new_path(); rrect(c, -170, -320, 340, 640, 46); c.set_source_rgb(0.06, 0.06, 0.08); c.fill()
    g = cairo.LinearGradient(0, -300, 0, 300); g.add_color_stop_rgb(0, 0.12, 0.16, 0.30); g.add_color_stop_rgb(1, 0.04, 0.05, 0.12)
    c.set_source(g); rrect(c, -150, -298, 300, 596, 34); c.fill()
    y0 = -180
    for txt, col, size in lines:
        text(c, txt, 0, y0, size, col, 1); y0 += size * 1.6
    c.restore()


def shop_interior(c, t, bulb_swing=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.16, 0.11, 0.08); g.add_color_stop_rgb(1, 0.08, 0.05, 0.04)
    c.set_source(g); c.paint()
    for row in range(4):  # shelves with jars and boxes
        y = 260 + row * 190
        c.set_source_rgb(0.35, 0.22, 0.13); c.rectangle(80, y, 920, 18); c.fill()
        for i in range(9):
            col = [(0.85, 0.55, 0.2), (0.55, 0.7, 0.35), (0.75, 0.3, 0.3), (0.4, 0.55, 0.8)][(i + row) % 4]
            h = 70 + (i * 37 + row * 13) % 60
            c.new_path(); rrect(c, 100 + i * 100, y - h, 70, h, 10); shaded(c, dk(col, 0.25), 100 + i * 100, y - h, 170 + i * 100, y, 0.1, 0.3)
    c.new_path(); c.rectangle(-50, 1080, 760, 300); shaded(c, (0.42, 0.27, 0.16), -50, 1080, 710, 1380)  # counter
    ground(c, (0.24, 0.17, 0.12), 1380)
    # swinging bulb
    sw = 0.12 * math.sin(t * 1.6) * bulb_swing
    bx, by = 760 + 420 * math.sin(sw), 140 + 420 * math.cos(sw)
    c.set_source_rgb(0.1, 0.1, 0.1); c.set_line_width(4); c.move_to(760, 0); c.line_to(bx, by); c.stroke()
    glow(c, bx, by + 20, 900, (1.0, 0.78, 0.45), 0.35)
    glow(c, bx, by + 20, 120, (1.0, 0.9, 0.6), 0.9)
    c.set_source_rgb(1, 0.95, 0.75); c.arc(bx, by + 20, 26, 0, 2 * math.pi); c.fill()
    return bx, by


def street(c, t, off):
    sky(c, *NIGHT)
    city(c, off * 0.3, (0.06, 0.07, 0.14))
    for i in range(6):  # shopfronts
        x = -200 + i * 330 + off
        c.new_path(); c.rectangle(x, 820, 300, 680); shaded(c, (0.18, 0.16, 0.20), x, 820, x + 300, 1500)
        on = i == 5
        c.set_source_rgb(*((1.0, 0.8, 0.45) if on else (0.08, 0.08, 0.12))); c.rectangle(x + 40, 1000, 220, 300); c.fill()
        if on: glow(c, x + 150, 1150, 420, (1.0, 0.75, 0.4), 0.35)
    for i in range(4):  # street lamps
        x = 100 + i * 420 + off * 1.2
        c.set_source_rgb(0.12, 0.12, 0.14); c.set_line_width(14); c.move_to(x, 1520); c.line_to(x, 760); c.stroke()
        glow(c, x, 760, 260, (1.0, 0.85, 0.55), 0.35)
    ground(c, (0.12, 0.13, 0.18), 1500)
    for i in range(5):  # wet reflections
        x = (100 + i * 420 + off * 1.2)
        c.set_source_rgba(1.0, 0.85, 0.55, 0.12); c.rectangle(x - 20, 1520, 40, 300); c.fill()


# ---------------- scenes ----------------
def gate(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.18 * seg(p, 0.45, 1.0), 700, 1260)
    sky(c, *DUSK); glow(c, 820, 900, 300, (1, 0.8, 0.5), 0.6)
    city(c, -30 * p, (0.32, 0.22, 0.36), 0.8)
    ground(c, (0.40, 0.33, 0.30), 1500)
    house(c, 540, 1460, t=t)
    person(c, -100 + 330 * seg(p, 0, 0.6), 1720, 1.0, "arjun", walk=1 - seg(p, 0.55, 0.65), backpack=True,
           emotion="shock" if p > 0.65 else "neutral", look=1, blink_seed=0.3)
    c.restore(); vignette(c, 0.55)
    text(c, "DAD SOLD THE HOUSE", W / 2, 260, 64, ACCENT, 1 - seg(p, 0.75, 0.9), stroke=10)


def confront(c, p, t, d):
    c.save(); camera(c, 1.04 + 0.04 * p)
    sky(c, *DUSK); city(c, 0, (0.32, 0.22, 0.36), 0.8); ground(c, (0.40, 0.33, 0.30), 1500)
    person(c, 330, 1700, 1.15, "arjun", emotion="angry", talk=mouth("arjun"), backpack=True, look=1, arm_out=0.4 * seg(p, 0.2, 0.4))
    person(c, 780, 1700, 1.15, "dad", emotion="sad", look=-0.6, blink_seed=1.2)
    c.restore(); grade(c, (1, 0.5, 0.3), 0.08); vignette(c, 0.55)


def dadcold(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.06 * p)
    sky(c, (0.25, 0.18, 0.32), (0.7, 0.42, 0.36)); glow(c, 900, 700, 500, (1, 0.7, 0.4), 0.35)
    person(c, W / 2, 2350, 2.1, "dad", emotion="neutral", talk=mouth("dad"), look=-1, blink_seed=0.8)
    c.restore(); vignette(c, 0.7)


def months(c, p, t, d):
    sky(c, (0.04, 0.06, 0.14), (0.08, 0.12, 0.24))
    # hostel window with rain
    c.new_path(); c.rectangle(140, 220, 800, 760); c.set_source_rgb(0.05, 0.07, 0.15); c.fill()
    c.save(); c.rectangle(140, 220, 800, 760); c.clip(); rain(c, t, 90, 0.4, 0.1); c.restore()
    c.set_source_rgb(0.22, 0.2, 0.24); c.set_line_width(22); c.rectangle(140, 220, 800, 760); c.stroke()
    c.move_to(540, 220); c.line_to(540, 980); c.stroke()
    month = 1 + min(2, int(p * 3))
    text(c, f"MONTH {month}", W / 2, 1060, 70, (0.7, 0.8, 1), 1, stroke=10)
    phone(c, 540, 1360, 0.62, t, [("DAD", WHITE, 64), ("calling...", (0.7, 0.8, 1), 40), (f"{[12, 27, 43][month - 1]} missed calls", RED, 40)])
    if (t % 1.2) < 0.6:
        glow(c, 540, 1360, 260, (0.4, 0.75, 1.0), 0.2)
    grade(c, (0.2, 0.35, 0.8), 0.12); vignette(c, 0.65)


def letter(c, p, t, d):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.10, 0.08, 0.10); g.add_color_stop_rgb(1, 0.22, 0.14, 0.09)
    c.set_source(g); c.paint()
    glow(c, 760, 420, 700, (1, 0.8, 0.5), 0.35)  # desk lamp
    c.new_path(); c.rectangle(-50, 1150, W + 100, 800); shaded(c, (0.40, 0.25, 0.15), 0, 1150, W, 1900)
    k = seg(p, 0.15, 0.9)
    c.save(); c.translate(W / 2, 1000); c.rotate(-0.04)
    c.new_path(); rrect(c, -330, -40 - 360 * k, 660, 420, 12); shaded(c, (0.98, 0.96, 0.9), -330, -400, 330, 380, 0.05, 0.12)
    for i in range(5):
        c.set_source_rgba(0.3, 0.3, 0.35, 0.5); c.rectangle(-260, -330 * k + 20 + i * 50, 520 - (i % 2) * 120, 12); c.fill()
    c.new_path(); rrect(c, -360, 0, 720, 400, 16); shaded(c, (0.86, 0.78, 0.62), -360, 0, 360, 400)
    c.set_source_rgba(0.5, 0.4, 0.3, 0.6); c.set_line_width(5); c.move_to(-360, 0); c.line_to(0, 200); c.line_to(360, 0); c.stroke()
    c.restore()
    text(c, "COLLEGE OFFICE", W / 2, 1300, 48, (0.35, 0.25, 0.2), 1)
    vignette(c, 0.6)


def paid(c, p, t, d):
    c.set_source_rgb(0.95, 0.93, 0.87); c.paint()
    c.save(); camera(c, 1.0 + 0.05 * p)
    text(c, "COLLEGE OFFICE", W / 2, 420, 44, (0.4, 0.35, 0.3), 1)
    for i, (s, size) in enumerate([("Dear Arjun,", 56), ("Your fees for", 70), ("ALL 4 YEARS", 92), ("have been fully paid.", 62)]):
        k = seg(p, 0.08 + i * 0.12, 0.2 + i * 0.12)
        text(c, s, W / 2, 620 + i * 130, size, (0.15, 0.12, 0.12) if i != 2 else (0.1, 0.45, 0.25), k)
    k = seg(p, 0.75, 0.82)
    if k > 0:
        c.save(); c.translate(W / 2 + 180, 1200); c.rotate(-0.25); sc = 1.6 - 0.6 * k; c.scale(sc, sc)
        c.set_source_rgba(0.8, 0.1, 0.12, 0.85 * k); c.set_line_width(10); rrect(c, -170, -70, 340, 140, 18); c.stroke()
        text(c, "PAID", 0, 0, 90, (0.8, 0.1, 0.12), k)
        c.restore()
    c.restore(); vignette(c, 0.35)


def run_(c, p, t, d):
    off = -700 * p
    c.save(); camera(c, 1.05)
    street(c, t, off)
    person(c, 200 + 300 * p, 1720, 0.95, "arjun", walk=1.8, emotion="sad", look=1, blink_seed=0.5)
    rain(c, t, 140, 0.35, 0.3)
    c.restore(); grade(c, (0.15, 0.25, 0.6), 0.1); vignette(c, 0.6)


def floor(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.22 * seg(p, 0, 1), 560, 1250)
    shop_interior(c, t)
    dad_sleeping(c, 600, 1360, 1.0, t)
    c.restore(); dust(c, t, 30); vignette(c, 0.65)


def tears(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.06 * p)
    shop_interior(c, t, 0.5)
    c.set_source_rgba(0, 0, 0, 0.35); c.paint()
    person(c, W / 2, 2350, 2.1, "arjun", emotion="cry", tears=seg(p, 0.0, 0.3), talk=mouth("arjun"), blink_seed=0.2)
    c.restore(); vignette(c, 0.7)


def smile(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p)
    shop_interior(c, t, 0.4)
    c.set_source_rgba(0, 0, 0, 0.3); c.paint()
    person(c, W / 2, 2350, 2.1, "dad", emotion="smile", talk=mouth("dad"), tears=0.6, blink_seed=1.4)
    c.restore(); glow(c, W / 2, 700, 700, (1, 0.8, 0.5), 0.18); vignette(c, 0.65)


def end(c, p, t, d):
    c.save(); camera(c, 1.0 + 0.05 * p, W / 2, 1300)
    shop_interior(c, t, 0.3)
    person(c, 400, 1760, 1.05, "arjun", emotion="smile", tears=0.5, look=1, arm_out=0.25, blink_seed=0.6)
    person(c, 690, 1760, 1.05, "dad", emotion="smile", look=-1, blink_seed=1.9)
    c.restore(); vignette(c, 0.6)
    end_question(c, p, t, "WAS HE WRONG?")


run(sys.argv[1], dict(gate=gate, confront=confront, dadcold=dadcold, months=months, letter=letter, paid=paid,
                      run=run_, floor=floor, tears=tears, smile=smile, end=end))
