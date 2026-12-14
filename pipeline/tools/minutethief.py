"""The Minute Thief art kit: clock tower town, clock faces, wristwatch, park flowers, Kaal's shop (outside/inside),
glowing jars of minutes. Builds on bluedoor.py (sky, stars, sparkles, FX, episode runner)."""
import sys, math
sys.path.insert(0, "/home/claude/tools")
from bluedoor import *

CREAM = (1.0, 0.97, 0.88)


def clock_face(c, x, y, r, minutes, col=CREAM, rim=(0.85, 0.62, 0.25), jitter=0.0, t=0.0):
    """minutes: time of day in minutes (e.g. 6*60). jitter shakes the minute hand (stolen time)."""
    c.new_path(); c.arc(x, y, r * 1.12, 0, 7); shaded(c, rim, x - r, y - r, x + r, y + r, 0.25, 0.25)
    c.set_source_rgb(*col); c.arc(x, y, r, 0, 7); c.fill()
    c.set_source_rgb(0.25, 0.18, 0.12)
    for k in range(12):
        a = k * math.pi / 6; r0 = r * (0.78 if k % 3 else 0.7)
        c.set_line_width(r * (0.06 if k % 3 == 0 else 0.035))
        c.move_to(x + r0 * math.sin(a), y - r0 * math.cos(a)); c.line_to(x + r * 0.9 * math.sin(a), y - r * 0.9 * math.cos(a)); c.stroke()
    m = minutes + jitter * math.sin(t * 23) * 0.6
    am = (m % 60) / 60 * 2 * math.pi; ah = (m / 60 % 12) / 12 * 2 * math.pi
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(r * 0.09); c.move_to(x, y); c.line_to(x + r * 0.5 * math.sin(ah), y - r * 0.5 * math.cos(ah)); c.stroke()
    c.set_source_rgb(0.85, 0.2, 0.2); c.set_line_width(r * 0.06); c.move_to(x, y); c.line_to(x + r * 0.8 * math.sin(am), y - r * 0.8 * math.cos(am)); c.stroke()
    c.set_source_rgb(0.25, 0.18, 0.12); c.arc(x, y, r * 0.08, 0, 7); c.fill()


def clock_tower(c, x, by, s, t, minutes, jitter=0.0, night=False):
    c.save(); c.translate(x, by); c.scale(s, s)
    wall = (0.96, 0.84, 0.66) if not night else (0.62, 0.56, 0.74)
    c.new_path(); c.rectangle(-170, -1000, 340, 1000); shaded(c, wall, -170, -1000, 170, 0, 0.15, 0.2)
    c.set_source_rgba(0.5, 0.35, 0.25, 0.25); c.set_line_width(4)
    for r in range(17):
        c.move_to(-170, -r * 60); c.line_to(170, -r * 60); c.stroke()
    c.new_path(); c.move_to(-200, -1000); c.line_to(0, -1260); c.line_to(200, -1000); c.close_path()
    shaded(c, (0.30, 0.45, 0.85) if not night else (0.25, 0.3, 0.6), -200, -1260, 200, -1000)
    c.new_path(); rrect(c, -60, -170, 120, 170, 50); shaded(c, (0.55, 0.32, 0.2), -60, -170, 60, 0)
    if night: glow(c, 0, -770, 260, (1, 0.9, 0.6), 0.5)
    clock_face(c, 0, -770, 135, minutes, jitter=jitter, t=t)
    c.restore()


def clock_town(c, t, minutes=5 * 60 + 57, jitter=0.0, wilt=0.0):
    sky(c, (0.40, 0.72, 1.0), (0.86, 0.95, 1.0), h=1320)
    glow(c, 860, 260, 360, (1, 0.95, 0.6), 0.5); c.set_source_rgb(1, 0.97, 0.75); c.arc(860, 260, 66, 0, 7); c.fill()
    for i, (x, y, s) in enumerate(((120, 330, 1.0), (560, 200, 0.8), (980, 520, 0.9))):
        cloud(c, (x + t * (12 + 4 * i)) % 1500 - 250, y, s)
    cols = [(1.0, 0.72, 0.72), (0.66, 0.90, 0.78), (1.0, 0.84, 0.60), (0.80, 0.74, 0.98), (0.62, 0.84, 1.0)]
    for i in range(8):
        if 2 < i < 5: continue
        x = -120 + i * 175; h = 330 + (i * 61) % 140; col = cols[i % 5]
        c.new_path(); c.rectangle(x, 1320 - h, 160, h); shaded(c, col, x, 1320 - h, x + 160, 1320, 0.15, 0.15)
        c.new_path(); c.move_to(x - 15, 1320 - h); c.line_to(x + 80, 1320 - h - 90); c.line_to(x + 175, 1320 - h); c.close_path()
        shaded(c, (0.92, 0.42, 0.35) if i % 2 else (0.45, 0.55, 0.85), x - 15, 1320 - h - 90, x + 175, 1320 - h)
        for wy in (1320 - h + 60, 1320 - h + 170):
            c.set_source_rgb(1, 0.98, 0.88); rrect(c, x + 30, wy, 40, 55, 8); c.fill(); rrect(c, x + 92, wy, 40, 55, 8); c.fill()
    clock_tower(c, W / 2, 1320, 0.95, t, minutes, jitter)
    g = cairo.LinearGradient(0, 1320, 0, H); g.add_color_stop_rgb(0, 0.70, 0.88, 0.55); g.add_color_stop_rgb(1, 0.50, 0.75, 0.40)
    c.set_source(g); c.rectangle(-300, 1320, W + 600, H); c.fill()
    flowers(c, t, wilt, 1360, 0.8)


def flowers(c, t, wilt, y0, s, n=14, x0=40, dx=78):
    for i in range(n):
        x = x0 + i * dx; y = y0 + 8 * math.sin(i * 1.7)
        bend = wilt * (0.9 + 0.3 * math.sin(i)) * (1 if i % 2 else -1) * 0.8
        c.save(); c.translate(x, y); c.scale(s, s)
        c.set_source_rgb(*mix((0.30, 0.70, 0.30), (0.55, 0.50, 0.25), wilt)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        hx, hy = 70 * math.sin(bend * 1.3), -110 + 60 * wilt
        c.move_to(0, 0); c.curve_to(0, -60, hx * 0.5, hy - 10, hx, hy); c.stroke()
        col = mix([(1, 0.4, 0.55), (1, 0.82, 0.2), (0.62, 0.5, 1), (1, 0.55, 0.25)][i % 4], (0.65, 0.55, 0.40), wilt)
        for k in range(5):
            a = k * 2 * math.pi / 5 + bend
            if wilt > 0.6 and k > 3 - int(wilt * 2): continue  # petals falling
            c.set_source_rgb(*col); c.arc(hx + 16 * math.cos(a), hy + 16 * math.sin(a), 13, 0, 7); c.fill()
        c.set_source_rgb(*mix((1, 0.9, 0.4), (0.6, 0.5, 0.3), wilt)); c.arc(hx, hy, 9, 0, 7); c.fill()
        c.restore()
    if wilt > 0.4:  # fallen petals drifting
        for i in range(16):
            k = (t * 0.3 + i * 0.13) % 1
            c.set_source_rgba(0.85, 0.55, 0.55, 0.7 * (1 - k)); c.arc(x0 + (i * 97) % (n * dx), y0 - 120 + 200 * k, 8, 0, 7); c.fill()


def wrist(c, x, y, s, t, minutes):
    """Kabir's forearm coming in from the bottom right with a big wristwatch."""
    c.save(); c.translate(x, y); c.rotate(-0.35); c.scale(s, s)
    skin = PEOPLE["kabir"]["skin"]
    c.new_path(); rrect(c, -60, -10, 900, 190, 95); shaded(c, skin, -60, -10, 840, 180, 0.12, 0.22)
    c.set_source(cairo.SolidPattern(*PEOPLE["kabir"]["shirt"])); rrect(c, 520, -40, 400, 250, 60); c.fill()  # red sleeve
    c.new_path(); rrect(c, 120, -70, 150, 300, 30); shaded(c, (0.18, 0.40, 0.85), 120, -70, 270, 230)  # strap
    c.restore()
    c.save(); c.translate(x + 165 * s, y - 15 * s)
    glow(c, 0, 0, 260 * s, (1, 1, 0.9), 0.35)
    clock_face(c, 0, 0, 125 * s, minutes, col=(0.98, 0.99, 1.0), rim=(0.75, 0.78, 0.85))
    c.restore()


def jar(c, x, y, s, t, label="3 MIN", hue=0.0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    pulse = 0.85 + 0.15 * math.sin(t * 3 + x * 0.01)
    col = mix((1, 0.82, 0.35), (0.55, 0.85, 1.0), hue)
    glow(c, 0, -70, 150, col, 0.55 * pulse * a)
    c.set_source_rgba(0.85, 0.95, 1.0, 0.35 * a); rrect(c, -50, -150, 100, 150, 22); c.fill()
    g = cairo.RadialGradient(0, -70, 4, 0, -70, 46); g.add_color_stop_rgba(0, 1, 1, 0.92, a); g.add_color_stop_rgba(1, *col, 0.0)
    c.set_source(g); c.arc(0, -70, 46 * pulse, 0, 7); c.fill()
    for k in range(3):  # tiny clock-hand sparks inside
        ang = t * (2 + k) + k * 2
        c.set_source_rgba(1, 1, 1, 0.8 * a); c.set_line_width(4)
        c.move_to(0, -70); c.line_to(22 * math.cos(ang), -70 + 22 * math.sin(ang)); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.6 * a); c.set_line_width(5); rrect(c, -50, -150, 100, 150, 22); c.stroke()
    c.set_source_rgba(0.55, 0.36, 0.22, a); rrect(c, -40, -172, 80, 26, 8); c.fill()
    c.set_source_rgba(1, 0.97, 0.88, a); rrect(c, -36, -40, 72, 26, 5); c.fill()
    text(c, label, 0, -27, 16, (0.35, 0.22, 0.12), a)
    c.restore()


def shop_outside(c, t, window_glow=1.0):
    town_night(c, t)
    c.new_path(); c.rectangle(120, 520, 840, 820); shaded(c, (0.86, 0.72, 0.58), 120, 520, 960, 1340, 0.1, 0.2)
    c.new_path(); c.move_to(90, 530); c.line_to(540, 330); c.line_to(990, 530); c.close_path(); shaded(c, (0.55, 0.28, 0.25), 90, 330, 990, 530)
    c.new_path(); rrect(c, 240, 560, 600, 110, 20); shaded(c, (0.35, 0.22, 0.15), 240, 560, 840, 670)
    text(c, "KAAL CLOCKS", 540, 615, 64, (1, 0.85, 0.45), 1)
    # big shop window with glowing jars
    glow(c, 420, 950, 420, (1, 0.8, 0.4), 0.45 * window_glow)
    c.set_source_rgb(*mix((0.25, 0.2, 0.3), (1, 0.85, 0.55), 0.75 * window_glow)); rrect(c, 170, 730, 500, 440, 18); c.fill()
    for r in range(2):
        for k in range(4):
            jar(c, 240 + k * 120, 900 + r * 220, 0.75, t + k + r, "", (k + r) % 3 * 0.3, window_glow)
    c.set_source_rgb(0.4, 0.26, 0.18); c.set_line_width(14); rrect(c, 170, 730, 500, 440, 18); c.stroke()
    c.move_to(420, 730); c.line_to(420, 1170); c.stroke(); c.move_to(170, 950); c.line_to(670, 950); c.stroke()
    c.new_path(); rrect(c, 730, 960, 170, 380, 20); shaded(c, (0.45, 0.28, 0.18), 730, 960, 900, 1340)
    c.set_source_rgb(1, 0.82, 0.3); c.arc(870, 1160, 12, 0, 7); c.fill()
    clock_face(c, 815, 840, 70, 21 * 60 + 6 * 0, t=t)


def shop_inside(c, t, dim=0.0, kaal_light=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.80, 0.56, 0.40); g.add_color_stop_rgb(1, 0.60, 0.40, 0.26)
    c.set_source(g); c.paint()
    for i in range(6):  # wall clocks, all ticking slightly differently
        x = 110 + i * 175; y = 210 + (i % 2) * 60
        clock_face(c, x, y, 58, 9 * 60 + i * 7 + t * 3, rim=[(0.85, 0.62, 0.25), (0.6, 0.4, 0.3), (0.4, 0.6, 0.8)][i % 3])
    for row, y in enumerate((620, 900, 1180)):
        c.new_path(); c.rectangle(-50, y, W + 100, 26); shaded(c, (0.62, 0.40, 0.25), -50, y, W + 50, y + 26, 0.2, 0.2)
        for k in range(7):
            jar(c, 80 + k * 155 + (row % 2) * 40, y, 0.95, t + k * 0.7 + row, ["3 MIN", "6 MIN", "1 MIN", "9 MIN"][(k + row) % 4], ((k + row) % 3) * 0.3)
    g = cairo.LinearGradient(0, 1300, 0, H); g.add_color_stop_rgb(0, 0.70, 0.48, 0.30); g.add_color_stop_rgb(1, 0.55, 0.36, 0.22)
    c.set_source(g); c.rectangle(0, 1300, W, H); c.fill()
    dust(c, t, 40, (1, 0.92, 0.6), 0.6)
    if dim > 0:
        c.set_source_rgba(0.18, 0.12, 0.32, dim); c.paint()
