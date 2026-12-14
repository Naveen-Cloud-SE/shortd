"""Super Sid art kit (Sid look locked 2026-12-14: fair skin, quiff, clean-shaven, navy hoodie).
Builds on bluedoor (bedroom, sky, sparkles, items, FX, episode) and minutethief (clock town, crowd)."""
import sys, math
sys.path.insert(0, "/home/claude/tools"); sys.path.insert(0, "/home/claude/bluedoor")
from minutethief import *
from common import face


def cape(c, x, y, s, t, col=(0.92, 0.18, 0.22), fly=0.0):
    wave = 30 * math.sin(t * 5) + 120 * fly
    c.new_path(); c.move_to(x - 85 * s, y - 640 * s); c.line_to(x + 85 * s, y - 640 * s)
    c.curve_to(x + 160 * s, y - 400 * s, x + 200 * s + wave * s, y - 200 * s, x + 230 * s + wave * s, y - 60 * s)
    c.curve_to(x + 80 * s, y - 20 * s, x - 80 * s, y - 20 * s, x - 230 * s + wave * s, y - 60 * s)
    c.curve_to(x - 200 * s + wave * s, y - 200 * s, x - 160 * s, y - 400 * s, x - 85 * s, y - 640 * s); c.close_path()
    shaded(c, col, x - 230 * s, y - 640 * s, x + 230 * s, y, 0.15, 0.3)


def emblem(c, x, y, s):
    c.new_path(); c.arc(x, y, 44 * s, 0, 7); shaded(c, (1, 0.82, 0.25), x - 44 * s, y - 44 * s, x + 44 * s, y + 44 * s, 0.3, 0.2)
    c.set_source_rgb(0.92, 0.18, 0.22); c.move_to(x, y - 30 * s)
    for k in range(1, 10):
        r = 30 * s if k % 2 == 0 else 13 * s; a = -math.pi / 2 + k * math.pi / 5
        c.line_to(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path(); c.fill()


def hero(c, x, y, s, t, cape_on=True, fly=0.0, **kw):
    """Super Sid: cape behind, gold star badge on the chest."""
    if cape_on: cape(c, x, y, s, t, fly=fly)
    person(c, x, y, s, "sid", t=t, **kw)
    if cape_on: emblem(c, x, y - s * 1.08 * 470, s)


def poster(c, x, y, burn=0.0, t=0.0):
    c.new_path(); rrect(c, x - 140, y - 190, 280, 380, 10); shaded(c, (0.25, 0.35, 0.80), x - 140, y - 190, x + 140, y + 190, 0.15, 0.2)
    c.set_source_rgb(1, 1, 1)
    for i in range(12):
        c.arc(x - 120 + (i * 53) % 240, y - 170 + (i * 89) % 340, 4, 0, 7); c.fill()
    c.new_path(); c.move_to(x, y - 120); c.curve_to(x + 45, y - 70, x + 45, y + 40, x + 35, y + 80); c.line_to(x - 35, y + 80)
    c.curve_to(x - 45, y + 40, x - 45, y - 70, x, y - 120); shaded(c, (0.95, 0.95, 1), x - 45, y - 120, x + 45, y + 80)
    c.set_source_rgb(1, 0.55, 0.2); c.move_to(x - 25, y + 80); c.line_to(x, y + 150); c.line_to(x + 25, y + 80); c.fill()
    text(c, "SPACE", x, y + 165, 40, (1, 0.85, 0.3), 1)
    if burn > 0:
        c.set_source_rgba(0.12, 0.08, 0.06, burn); c.arc(x, y - 20, 60, 0, 7); c.fill()
        c.set_source_rgba(1, 0.5, 0.15, burn * 0.8); c.set_line_width(8); c.arc(x, y - 20, 64, 0, 7); c.stroke()
        for i in range(6):
            k = (t * 0.5 + i * 0.17) % 1
            c.set_source_rgba(0.6, 0.6, 0.65, burn * 0.6 * (1 - k)); c.arc(x + 20 * math.sin(t + i), y - 80 - 300 * k, 30 + 40 * k, 0, 7); c.fill()


def sid_room(c, t, burn=0.0):
    bedroom(c, t, box=False)
    poster(c, 790, 520, burn, t)


def lasers(c, x, y, s, tx, ty, k, t):
    """Beams from Sid's eyes (feet at x, y, scale s) to (tx, ty)."""
    if k <= 0: return
    ey = y - s * 1.08 * 735
    for side in (-1, 1):
        ex = x + side * 40 * s
        for w, a in ((40, 0.25), (18, 0.6), (6, 1)):
            c.set_source_rgba(1, 0.2 + 0.6 * (w == 6), 0.2 + 0.6 * (w == 6), a * k); c.set_line_width(w * s)
            c.move_to(ex, ey); c.line_to(tx + side * 12, ty); c.stroke()
    glow(c, tx, ty, 160, (1, 0.4, 0.2), 0.7 * k)


def bus(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.new_path(); rrect(c, -330, -300, 660, 260, 40); shaded(c, (1, 0.80, 0.15), -330, -300, 330, -40, 0.15, 0.2)
    for i in range(5):
        c.set_source_rgb(0.75, 0.9, 1); rrect(c, -290 + i * 115, -270, 90, 90, 12); c.fill()
    c.set_source_rgb(0.15, 0.15, 0.2); rrect(c, -330, -110, 660, 22, 6); c.fill()
    text(c, "SCHOOL BUS", 0, -150, 40, (0.2, 0.15, 0.1), 1)
    for wx in (-200, 200):
        c.set_source_rgb(0.12, 0.12, 0.15); c.arc(wx, -40, 52, 0, 7); c.fill(); c.set_source_rgb(0.7, 0.7, 0.75); c.arc(wx, -40, 20, 0, 7); c.fill()
    c.restore()


def speed_lines(c, t, y0, y1, a=0.5, dirn=-1):
    for i in range(14):
        y = y0 + (i * 97) % (y1 - y0); x = (i * 211 + dirn * t * 1600) % 1400 - 200
        c.set_source_rgba(1, 1, 1, a); c.set_line_width(6); c.move_to(x, y); c.line_to(x + 180, y); c.stroke()


def kite_on_tower(c, t, a=1.0):
    """Kite stuck at the very top of the clock tower (clock_town / tower at W/2, base 1320, scale 0.95)."""
    c.save(); c.translate(W / 2 + 60, 1320 - 0.95 * 1250); c.rotate(0.4 + 0.08 * math.sin(t * 3))
    item(c, "kite", 0, 120, 1.4, 0); c.restore()


def sky_fly(c, t, speed=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.30, 0.62, 1.0); g.add_color_stop_rgb(1, 0.78, 0.92, 1.0)
    c.set_source(g); c.paint()
    for i in range(7):
        y = (i * 311 + t * 900 * speed) % 2400 - 300; x = (i * 173) % 1100 - 80
        cloud(c, x, y, 1.2 + 0.3 * (i % 3))
    for i in range(5):  # birds
        x = (i * 223 + 300) % W; y = (i * 413 + t * 600 * speed) % 2200 - 150; f = math.sin(t * 12 + i) * 18
        c.set_source_rgb(0.2, 0.2, 0.3); c.set_line_width(6)
        c.move_to(x - 30, y + f); c.curve_to(x - 15, y - 10, x - 5, y - 10, x, y); c.curve_to(x + 5, y - 10, x + 15, y - 10, x + 30, y + f); c.stroke()


def flashes(c, t, n=8, a=1.0):
    for i in range(n):
        k = (t * 1.3 + i * 0.37) % 1.0
        if k < 0.18:
            x = (i * 257) % W; y = 1350 + (i * 131) % 350
            glow(c, x, y, 120, (1, 1, 1), a * (1 - k / 0.18)); star(c, x, y, 50, a * (1 - k / 0.18))


def sid_in_bed(c, x, y, s, t, **kw):
    person(c, x, y, s, "sid_sleepy", t=t, **kw)
    c.new_path(); rrect(c, x - 400 * s, y - 300 * s, 800 * s, 440 * s, 50 * s)
    shaded(c, (0.45, 0.62, 0.95), x - 400 * s, y - 300 * s, x + 400 * s, y + 140 * s, 0.15, 0.2)
    c.set_source_rgba(1, 1, 1, 0.35)
    for i in range(6):
        c.arc(x - 300 * s + i * 120 * s, y - 180 * s, 16 * s, 0, 7); c.fill()


def bed_room(c, t, burn=0.0):
    """Sid's room with his bed in the middle of the frame (for wake-up shots)."""
    sid_room(c, t, burn)
    c.new_path(); rrect(c, 120, 1330, 840, 380, 40); shaded(c, (0.62, 0.42, 0.30), 120, 1330, 960, 1710)
    c.new_path(); rrect(c, 360, 1140, 360, 150, 60); shaded(c, (1, 1, 1), 360, 1140, 720, 1290, 0.05, 0.1)


def zzz(c, x, y, t, a=1.0):
    for i in range(3):
        k = (t * 0.5 + i / 3) % 1
        text(c, "Z", x + 60 * k + 30 * i, y - 160 * k, 50 + 30 * i, (0.4, 0.5, 0.95), a * math.sin(math.pi * k), stroke=6)


def dot(c, x, y, s, t, emotion="happy", talk=0.0, point=0.0, a=1.0):
    """Dot: Sid's tiny know-it-all buddy (original design). A round mint-teal drop with big eyes, a glowing
    antenna bulb, tiny arms and legs. Sits on Sid's shoulder; point>0 raises the right arm to explain."""
    c.save(); c.translate(x, y + 6 * math.sin(t * 3)); c.scale(s, s)
    c.push_group()
    body = (0.30, 0.85, 0.78)
    for side in (-1, 1):  # legs dangling
        sw = 8 * math.sin(t * 4 + side)
        c.set_source_rgb(*dk(body, 0.35)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(side * 30, 70); c.line_to(side * 36 + sw, 125); c.stroke()
        c.set_source_rgb(1, 0.55, 0.35); c.save(); c.translate(side * 38 + sw, 130); c.scale(1.5, 0.9); c.arc(0, 0, 13, 0, 7); c.restore(); c.fill()
    # antenna
    c.set_source_rgb(*dk(body, 0.35)); c.set_line_width(8); c.move_to(0, -95); c.curve_to(5, -130, 25, -140, 28, -160); c.stroke()
    glow(c, 28, -168, 60, (1, 0.9, 0.4), 0.7); c.set_source_rgb(1, 0.88, 0.35); c.arc(28, -168, 16, 0, 7); c.fill()
    # body: rounded drop
    c.new_path(); c.move_to(0, -110)
    c.curve_to(60, -60, 100, -10, 95, 30); c.curve_to(90, 85, 45, 100, 0, 100)
    c.curve_to(-45, 100, -90, 85, -95, 30); c.curve_to(-100, -10, -60, -60, 0, -110); c.close_path()
    g = cairo.RadialGradient(-30, -30, 8, 0, 10, 120); g.add_color_stop_rgb(0, *lit(body, 0.45)); g.add_color_stop_rgb(1, *dk(body, 0.1))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*dk(body, 0.45), 0.6); c.set_line_width(5); c.stroke()
    # arms
    for side in (-1, 1):
        up = point if side == 1 else 0.0
        c.set_source_rgb(*dk(body, 0.35)); c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND)
        ex, ey = side * (130 - 20 * up), 50 - 120 * up + 6 * math.sin(t * 5 + side)
        c.move_to(side * 85, 30); c.line_to(ex, ey); c.stroke()
        c.set_source_rgb(*lit(body, 0.2)); c.arc(ex, ey, 14, 0, 7); c.fill()
    # face
    blink = 1.0 if (t % 2.9) > 0.12 else 0.1
    for side in (-1, 1):
        c.save(); c.translate(side * 32, 5); c.scale(1, blink)
        c.set_source_rgb(1, 1, 1); c.save(); c.scale(0.9, 1); c.arc(0, 0, 26, 0, 7); c.restore(); c.fill()
        c.set_source_rgb(0.12, 0.10, 0.18); c.arc(side * 3, 3, 16, 0, 7); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(side * 3 + 6, -4, 6, 0, 7); c.fill()
        c.restore()
    c.set_source_rgba(1, 0.42, 0.55, 0.75); c.arc(-60, 38, 12, 0, 7); c.fill(); c.arc(60, 38, 12, 0, 7); c.fill()
    c.set_source_rgb(0.35, 0.10, 0.15)
    if talk > 0.12:
        c.save(); c.translate(0, 50); c.scale(1, 0.3 + 0.8 * talk); c.arc(0, 0, 14, 0, 7); c.restore(); c.fill()
    else:
        c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, 38, 15, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def sid_with_dot(c, x, y, s, t, dot_talk=0.0, dot_point=0.0, dot_emo="happy", **kw):
    """Sid with Dot sitting on his right shoulder."""
    person(c, x, y, s, "sid", t=t, **kw)
    dot(c, x + 150 * s, y - s * 1.08 * 655, 0.5 * s, t, dot_emo, dot_talk, dot_point)


def sunny(c, x, y, s, t, emotion="happy", talk=0.0, point=0.0, wave=0.0, a=1.0):
    """Sunny: Sid's sunflower buddy (original). Ring of rounded yellow petals around a brown seed-face,
    white cartoon gloves, little green legs with sneakers. point raises the right hand (thumbs-up);
    wave waggles the left hand."""
    c.save(); c.translate(x, y + 6 * math.sin(t * 3)); c.scale(s, s)
    c.push_group()
    out = (0.28, 0.18, 0.12)
    # legs + sneakers
    for side in (-1, 1):
        sw = 6 * math.sin(t * 4 + side)
        c.set_source_rgb(0.30, 0.62, 0.28); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(side * 28, 120); c.line_to(side * 34 + sw, 190); c.stroke()
        c.save(); c.translate(side * 40 + sw, 200)
        c.new_path(); rrect(c, -34, -20, 68, 36, 16); shaded(c, (0.95, 0.42, 0.30), -34, -20, 34, 16, 0.2, 0.2)
        c.set_source_rgb(1, 1, 1); rrect(c, -34, 4, 68, 14, 7); c.fill(); c.arc(-14, -10, 8, 0, 7); c.fill()
        c.set_source_rgb(*out); c.set_line_width(4); rrect(c, -34, -20, 68, 36, 16); c.stroke()
        c.restore()
    # petals: two rings, softly rotating
    rot = 0.04 * math.sin(t * 1.5)
    for ring, (n, L, Wd, col) in enumerate(((18, 140, 36, (0.98, 0.70, 0.10)), (18, 118, 32, (1.0, 0.84, 0.22)))):
        for k in range(n):
            ang = rot + k * 2 * math.pi / n + ring * math.pi / n
            c.save(); c.rotate(ang)
            c.new_path(); c.save(); c.translate(L * 0.62, 0); c.scale(L * 0.5 / Wd, 1); c.arc(0, 0, Wd, 0, 7); c.restore()
            shaded(c, col, 0, -Wd, L, Wd, 0.25, 0.15)
            c.set_source_rgba(*out, 0.5); c.set_line_width(3)
            c.save(); c.translate(L * 0.62, 0); c.scale(L * 0.5 / Wd, 1); c.arc(0, 0, Wd, 0, 7); c.restore(); c.stroke()
            c.restore()
    # seed face
    c.new_path(); c.arc(0, 0, 86, 0, 7)
    g = cairo.RadialGradient(-25, -30, 8, 0, 0, 95); g.add_color_stop_rgb(0, 0.62, 0.40, 0.22); g.add_color_stop_rgb(1, 0.42, 0.25, 0.12)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*out); c.set_line_width(5); c.stroke()
    c.set_source_rgba(0.3, 0.18, 0.08, 0.35)
    for k in range(40):  # seed dots
        r = 30 + (k * 37) % 50; ang = k * 2.4
        c.arc(r * math.cos(ang), r * math.sin(ang), 3, 0, 7); c.fill()
    blink = 1.0 if (t % 2.9) > 0.12 else 0.1
    for side in (-1, 1):
        c.save(); c.translate(side * 30, -10); c.scale(1, blink)
        c.set_source_rgb(0.10, 0.06, 0.05); c.save(); c.scale(0.85, 1); c.arc(0, 0, 22, 0, 7); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(7, -8, 8, 0, 7); c.fill(); c.arc(-6, 8, 3.5, 0, 7); c.fill()
        c.restore()
    c.set_source_rgba(1, 0.45, 0.55, 0.85); c.arc(-52, 22, 13, 0, 7); c.fill(); c.arc(52, 22, 13, 0, 7); c.fill()
    mo = max(talk, 0.55 if emotion == "happy" else 0)
    c.new_path(); c.move_to(-24, 20); c.curve_to(-20, 20 + 40 * mo, 20, 20 + 40 * mo, 24, 20); c.close_path()
    c.set_source_rgb(0.30, 0.06, 0.08); c.fill_preserve(); c.set_source_rgb(*out); c.set_line_width(3); c.stroke()
    if mo > 0.3:
        c.set_source_rgb(1, 0.45, 0.45); c.arc(0, 22 + 28 * mo, 9 * mo + 2, math.pi, 2 * math.pi); c.fill()
    # gloved hands on thin arms
    def glove(hx, hy, thumb):
        c.set_line_width(4)
        if thumb:  # closed fist, fingers curled, thumb up on the inner side
            c.save(); c.translate(hx - 16, hy - 16); c.rotate(-0.3)
            c.new_path(); rrect(c, -12, -44, 24, 50, 12); shaded(c, (1, 1, 1), -12, -44, 12, 6, 0.05, 0.12)
            c.set_source_rgb(*out); rrect(c, -12, -44, 24, 50, 12); c.stroke(); c.restore()
            c.new_path(); rrect(c, hx - 26, hy - 22, 56, 50, 18); shaded(c, (1, 1, 1), hx - 26, hy - 22, hx + 30, hy + 28, 0.05, 0.15)
            c.set_source_rgb(*out); rrect(c, hx - 26, hy - 22, 56, 50, 18); c.stroke()
            c.set_line_width(3)
            for fy in (-6, 6, 18):
                c.move_to(hx + 2, hy + fy); c.line_to(hx + 26, hy + fy); c.stroke()
        else:  # open waving hand
            for k, ang in enumerate((-0.55, -0.18, 0.18, 0.55)):
                c.save(); c.translate(hx, hy); c.rotate(ang)
                c.new_path(); rrect(c, -8, -50, 16, 36, 8); shaded(c, (1, 1, 1), -8, -50, 8, -14, 0.05, 0.1)
                c.set_source_rgb(*out); rrect(c, -8, -50, 16, 36, 8); c.stroke(); c.restore()
            c.new_path(); c.arc(hx, hy, 26, 0, 7); shaded(c, (1, 1, 1), hx - 26, hy - 26, hx + 26, hy + 26, 0.05, 0.15)
            c.set_source_rgb(*out); c.arc(hx, hy, 26, 0, 7); c.stroke()
    for side, lift, thumb in ((-1, wave, False), (1, point, True)):
        wag = 0.25 * math.sin(t * 9) * (wave if side == -1 else 0)
        hx = side * (165 + 15 * lift); hy = 60 - 150 * lift + 30 * wag
        c.set_source_rgb(*out); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(side * 80, 50); c.curve_to(side * 130, 60, side * 150, hy + 30, hx, hy + 10); c.stroke()
        glove(hx, hy, thumb)
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def sid_with_sunny(c, x, y, s, t, sunny_talk=0.0, sunny_point=0.0, sunny_wave=0.0, **kw):
    """Sid with Sunny sitting on his right shoulder."""
    person(c, x, y, s, "sid", t=t, **kw)
    sunny(c, x + 175 * s, y - s * 1.08 * 680, 0.4 * s, t, talk=sunny_talk, point=sunny_point, wave=sunny_wave)


MAROON = (0.55, 0.08, 0.18)


def _swirl(c, x, y, r, col, w):
    c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_path()
    for k in range(60):
        a = k * 0.2; rr = r * (0.15 + 0.85 * k / 60)
        px, py = x + rr * math.cos(a), y + rr * math.sin(a)
        (c.move_to if k == 0 else c.line_to)(px, py)
    c.stroke()


def bot(c, x, y, s, t, talk=0.0, thumb=0.0, wave=0.0, emotion="happy", a=1.0, backpack=True, hover=True):
    """Naveen's robot buddy (his design, 2026-12-14): white helmet with a dark screen face, glowing antenna bulb,
    maroon headphones and hoodie with a swirl, backpack, white gloves, white legs, maroon sneakers."""
    bobv = (18 if hover else 6) * math.sin(t * 2.6)
    c.save(); c.translate(x, y + bobv); c.scale(s, s)
    c.push_group()
    out = (0.22, 0.06, 0.10)
    if hover:  # Bixy floats: soft hover glow + little thrust rings under the sneakers
        glow(c, 0, 300, 150, (0.55, 0.85, 1.0), 0.5)
        for i in range(2):
            k = (t * 1.5 + i * 0.5) % 1
            c.set_source_rgba(0.55, 0.85, 1.0, 0.6 * (1 - k)); c.set_line_width(6)
            c.save(); c.translate(0, 290 + 50 * k); c.scale(1, 0.25); c.arc(0, 0, 60 + 50 * k, 0, 7); c.restore(); c.stroke()
    def outline(w=5): c.set_source_rgb(*out); c.set_line_width(w)
    # legs + sneakers
    for side in (-1, 1):
        sw = (14 if hover else 5) * math.sin(t * 4 + side)  # dangling legs while floating
        c.new_path(); rrect(c, side * 40 - 16 + sw * 0.3, 150, 32, 90, 14); shaded(c, (1, 1, 1), side * 40 - 16, 150, side * 40 + 16, 240, 0.05, 0.15)
        outline(4); rrect(c, side * 40 - 16 + sw * 0.3, 150, 32, 90, 14); c.stroke()
        c.save(); c.translate(side * 46 + sw, 250)
        c.new_path(); rrect(c, -44, -26, 88, 46, 20); shaded(c, MAROON, -44, -26, 44, 20, 0.2, 0.2)
        c.set_source_rgb(1, 1, 1); rrect(c, -44, 6, 88, 16, 8); c.fill(); c.arc(-18, -10, 11, 0, 7); c.fill()
        c.set_line_width(4); c.move_to(-4, -16); c.line_to(16, -20); c.move_to(-2, -6); c.line_to(18, -10); c.stroke()
        outline(4); rrect(c, -44, -26, 88, 46, 20); c.stroke(); c.restore()
    # backpack behind
    if backpack:
        c.new_path(); rrect(c, -150, 20, 120, 140, 30); shaded(c, dk(MAROON, 0.15), -150, 20, -30, 160, 0.15, 0.2)
        outline(4); rrect(c, -150, 20, 120, 140, 30); c.stroke()
    # hoodie body
    c.new_path(); rrect(c, -105, 10, 210, 165, 50); shaded(c, MAROON, -105, 10, 105, 175, 0.18, 0.22)
    outline(5); rrect(c, -105, 10, 210, 165, 50); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.12); rrect(c, -100, 150, 200, 22, 10); c.fill()  # ribbed hem
    c.set_source_rgba(0, 0, 0, 0.15); rrect(c, -55, 95, 110, 50, 18); c.fill()  # pocket
    c.set_source_rgb(1, 1, 1); c.set_line_width(5)
    for side in (-1, 1):  # drawstrings
        c.move_to(side * 22, 20); c.line_to(side * 26, 70); c.stroke(); c.arc(side * 26, 74, 6, 0, 7); c.fill()
    _swirl(c, 0, 90, 22, (1, 1, 1), 5)
    if backpack:  # strap
        c.set_source_rgb(0.32, 0.08, 0.14); c.set_line_width(14); c.move_to(-70, 20); c.line_to(-60, 160); c.stroke()
    # arms + gloves
    def glove_open(hx, hy):
        for ang in (-0.55, -0.18, 0.18, 0.55):
            c.save(); c.translate(hx, hy); c.rotate(ang)
            c.new_path(); rrect(c, -9, -54, 18, 38, 9); shaded(c, (1, 1, 1), -9, -54, 9, -16, 0.05, 0.1)
            outline(4); rrect(c, -9, -54, 18, 38, 9); c.stroke(); c.restore()
        c.new_path(); c.arc(hx, hy, 28, 0, 7); shaded(c, (1, 1, 1), hx - 28, hy - 28, hx + 28, hy + 28, 0.05, 0.15)
        outline(4); c.arc(hx, hy, 28, 0, 7); c.stroke()
    def glove_thumb(hx, hy):
        c.save(); c.translate(hx - 16, hy - 16); c.rotate(-0.3)
        c.new_path(); rrect(c, -12, -46, 24, 52, 12); shaded(c, (1, 1, 1), -12, -46, 12, 6, 0.05, 0.12)
        outline(4); rrect(c, -12, -46, 24, 52, 12); c.stroke(); c.restore()
        c.new_path(); rrect(c, hx - 28, hy - 22, 60, 52, 18); shaded(c, (1, 1, 1), hx - 28, hy - 22, hx + 32, hy + 30, 0.05, 0.15)
        outline(4); rrect(c, hx - 28, hy - 22, 60, 52, 18); c.stroke()
        c.set_line_width(3)
        for fy in (-6, 6, 18): c.move_to(hx + 2, hy + fy); c.line_to(hx + 28, hy + fy); c.stroke()
    # helmet head
    hy0 = -120
    c.set_source_rgb(*MAROON); c.set_line_width(16); c.arc(0, hy0 - 10, 170, math.pi * 1.08, math.pi * 1.92); c.stroke()  # headband
    c.new_path(); c.save(); c.translate(0, hy0); c.scale(1.12, 1); c.arc(0, 0, 140, 0, 7); c.restore()
    g = cairo.RadialGradient(-50, hy0 - 60, 10, 0, hy0, 170); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.86, 0.84, 0.86)
    c.set_source(g); c.fill_preserve(); outline(6); c.stroke()
    # antenna
    c.set_source_rgb(*MAROON); c.set_line_width(14); c.move_to(0, hy0 - 138); c.curve_to(0, hy0 - 175, 20, hy0 - 195, 40, hy0 - 205); c.stroke()
    glow(c, 46, hy0 - 212, 70, (1, 0.9, 0.5), 0.7 + 0.2 * math.sin(t * 4))
    c.new_path(); c.arc(46, hy0 - 212, 22, 0, 7); shaded(c, (1, 0.92, 0.6), 24, hy0 - 234, 68, hy0 - 190, 0.3, 0.1)
    outline(4); c.arc(46, hy0 - 212, 22, 0, 7); c.stroke()
    # screen face
    c.new_path(); rrect(c, -118, hy0 - 82, 236, 170, 70)
    g = cairo.LinearGradient(0, hy0 - 82, 0, hy0 + 88); g.add_color_stop_rgb(0, 0.22, 0.10, 0.16); g.add_color_stop_rgb(1, 0.10, 0.04, 0.08)
    c.set_source(g); c.fill_preserve(); outline(4); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for side in (-1, 1):  # brows
        c.arc(side * 48, hy0 - 32, 22, math.pi * 1.2, math.pi * 1.8); c.stroke(); c.new_path()
    blink = 1.0 if (t % 2.9) > 0.12 else 0.1
    for side in (-1, 1):
        c.save(); c.translate(side * 48, hy0 + 2); c.scale(1, blink)
        c.set_source_rgb(1, 1, 1); c.arc(0, 0, 27, 0, 7); c.fill()
        c.set_source_rgb(0.12, 0.05, 0.06); c.arc(0, 2, 22, 0, 7); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(7, -7, 8, 0, 7); c.fill(); c.arc(-6, 9, 3.5, 0, 7); c.fill()
        c.restore()
    c.set_source_rgba(1, 0.45, 0.55, 0.85); c.arc(-82, hy0 + 40, 15, 0, 7); c.fill(); c.arc(82, hy0 + 40, 15, 0, 7); c.fill()
    mo = max(talk, 0.55 if emotion == "happy" else 0.15)
    c.new_path(); c.move_to(-24, hy0 + 30); c.curve_to(-20, hy0 + 30 + 50 * mo, 20, hy0 + 30 + 50 * mo, 24, hy0 + 30); c.close_path()
    c.set_source_rgb(1, 0.42, 0.50); c.fill()
    c.set_source_rgb(1, 0.65, 0.70); c.arc(0, hy0 + 32 + 34 * mo, 10 * mo + 2, math.pi, 2 * math.pi); c.fill()
    # headphones
    for side in (-1, 1):
        cx = side * 165
        c.new_path(); c.save(); c.translate(cx, hy0 + 5); c.scale(0.55, 1); c.arc(0, 0, 70, 0, 7); c.restore()
        shaded(c, MAROON, cx - 40, hy0 - 65, cx + 40, hy0 + 75, 0.2, 0.25)
        outline(5); c.save(); c.translate(cx, hy0 + 5); c.scale(0.55, 1); c.arc(0, 0, 70, 0, 7); c.restore(); c.stroke()
        c.set_source_rgb(1, 0.95, 0.85); c.save(); c.translate(cx + side * 6, hy0 + 5); c.scale(0.4, 0.8); c.arc(0, 0, 56, 0, 7); c.restore(); c.fill()
        if side == 1: _swirl(c, cx + 8, hy0 + 5, 16, (1, 0.7, 0.4), 4)
    # arms + gloves (drawn last so the hands sit in front of the headphones)
    for side, lift in ((-1, wave), (1, thumb)):
        wag = 0.3 * math.sin(t * 9) * (wave if side == -1 else 0)
        hx = side * (175 + 70 * lift) + 20 * wag * side; hy = 120 - 100 * lift
        c.set_source_rgb(*MAROON); c.set_line_width(36); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(side * 90, 50); c.line_to(hx - side * 10, hy + 20); c.stroke()
        outline(4); c.move_to(side * 90, 50); c.line_to(hx - side * 10, hy + 20)
        if side == -1: glove_open(hx, hy)
        else: glove_thumb(hx, hy)
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def sid_with_bot(c, x, y, s, t, bot_talk=0.0, bot_thumb=0.0, bot_wave=0.0, **kw):
    """Sid with Bixy floating just above his right shoulder."""
    person(c, x, y, s, "sid", t=t, **kw)
    bot(c, x + 200 * s, y - s * 1.08 * 790, 0.33 * s, t, talk=bot_talk, thumb=bot_thumb, wave=bot_wave)


bixy = bot  # Bixy: Sid's floating robot buddy (name and look locked by Naveen, 2026-12-14)
sid_with_bixy = sid_with_bot


# ---------------- "Things You Use Every Day" (Sid + Bixy) ----------------
def pen_cap(c, x, y, s, ang=0.0, hole=True, col=(0.15, 0.40, 0.90)):
    """Ballpoint cap, tip up at (x, y - 150*s)."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.new_path(); c.move_to(-26, 0); c.line_to(-22, -130); c.curve_to(-20, -158, 20, -158, 22, -130); c.line_to(26, 0); c.close_path()
    shaded(c, col, -26, -160, 26, 0, 0.25, 0.25)
    c.set_source_rgba(0.1, 0.1, 0.2, 0.6); c.set_line_width(3)
    c.move_to(-26, 0); c.line_to(-22, -130); c.curve_to(-20, -158, 20, -158, 22, -130); c.line_to(26, 0); c.stroke()
    c.new_path(); rrect(c, 22, -120, 14, 110, 6); shaded(c, col, 22, -120, 36, -10, 0.2, 0.2)  # clip
    if hole:
        c.set_source_rgb(0.05, 0.05, 0.1); c.arc(0, -138, 7, 0, 7); c.fill()
    c.restore()


def pen(c, x, y, s, ang=0.0, capped=False):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgba(0.85, 0.92, 1, 0.85); rrect(c, -16, -300, 32, 300, 10); c.fill()
    c.set_source_rgba(0.2, 0.3, 0.5, 0.6); c.set_line_width(3); rrect(c, -16, -300, 32, 300, 10); c.stroke()
    c.set_source_rgb(0.15, 0.40, 0.90); c.rectangle(-4, -290, 8, 270); c.fill()
    c.set_source_rgb(0.8, 0.8, 0.82); c.move_to(-10, 0); c.line_to(0, 40); c.line_to(10, 0); c.fill()
    c.restore()


def desk(c, y=1500):
    c.new_path(); c.rectangle(-100, y, W + 200, 520); shaded(c, (0.80, 0.58, 0.38), -100, y, W + 100, y + 520, 0.15, 0.2)
    c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(-100, y, W + 200, 14); c.fill()
    c.new_path(); rrect(c, 640, y - 30, 300, 60, 8); shaded(c, (0.98, 0.96, 0.9), 640, y - 30, 940, y + 30, 0.05, 0.1)  # notebook
    c.set_source_rgb(0.9, 0.35, 0.35); c.rectangle(640, y - 30, 20, 60); c.fill()


def holo(c, x, y, w, h, k, t):
    """Bixy's hologram screen (fades/zooms in with k)."""
    if k <= 0: return None
    c.save(); c.translate(x, y); c.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    glow(c, 0, 0, max(w, h) * 0.7, (0.5, 0.85, 1), 0.35 * k)
    c.set_source_rgba(0.88, 0.97, 1, 0.92 * k); rrect(c, -w / 2, -h / 2, w, h, 36); c.fill()
    c.set_source_rgba(0.35, 0.75, 1, k); c.set_line_width(8); rrect(c, -w / 2, -h / 2, w, h, 36); c.stroke()
    c.set_source_rgba(0.35, 0.75, 1, 0.18 * k)
    for i in range(int(h / 24)):  # scan lines
        yy = -h / 2 + i * 24 + (t * 30) % 24
        c.rectangle(-w / 2 + 10, yy, w - 20, 3); c.fill()
    c.restore()
    return k


def air_arrows(c, x0, y0, x1, y1, t, k=1.0, n=4, col=(0.25, 0.6, 1.0), size=1.0):
    for i in range(n):
        f = (t * 0.8 + i / n) % 1.0
        x = x0 + (x1 - x0) * f; y = y0 + (y1 - y0) * f
        a = math.atan2(y1 - y0, x1 - x0)
        c.save(); c.translate(x, y); c.rotate(a); c.scale(size, size)
        c.set_source_rgba(*col, k * math.sin(math.pi * f)); c.move_to(18, 0); c.line_to(-12, -14); c.line_to(-4, 0); c.line_to(-12, 14); c.close_path(); c.fill()
        c.restore()


def airway(c, x, y, s, t, k, cap_k=1.0, flow=1.0):
    """Simple, non-graphic diagram: an airway tube with a cap stuck inside and air flowing through its hole."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(1, 0.62, 0.62, 0.55 * k); rrect(c, -90, -320, 180, 640, 80); c.fill()
    c.set_source_rgba(0.85, 0.35, 0.40, k); c.set_line_width(10); rrect(c, -90, -320, 180, 640, 80); c.stroke()
    text(c, "AIRWAY", 0, -350, 46, (0.75, 0.25, 0.3), k)
    cy = -340 + 380 * ease(cap_k)
    pen_cap(c, 0, cy + 75, 1.15, math.pi, True)
    if cap_k >= 1:
        air_arrows(c, 0, 300, 0, -310, t, k * flow, 5, (0.15, 0.45, 1.0), 2.2)
    c.restore()
