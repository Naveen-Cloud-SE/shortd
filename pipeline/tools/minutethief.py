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


def wrist(c, x, y, s, t, minutes, watch=True):
    """Kabir's forearm coming in from the bottom right with a big wristwatch."""
    c.save(); c.translate(x, y); c.rotate(-0.35); c.scale(s, s)
    skin = PEOPLE["kabir"]["skin"]
    c.new_path(); rrect(c, -60, -10, 900, 190, 95); shaded(c, skin, -60, -10, 840, 180, 0.12, 0.22)
    c.set_source(cairo.SolidPattern(*PEOPLE["kabir"]["shirt"])); rrect(c, 520, -40, 400, 250, 60); c.fill()  # red sleeve
    if watch:
        c.new_path(); rrect(c, 120, -70, 150, 300, 30); shaded(c, (0.18, 0.40, 0.85), 120, -70, 270, 230)  # strap
    else:
        c.set_source_rgba(1, 1, 1, 0.35); rrect(c, 140, -10, 110, 190, 20); c.fill()  # pale strap mark
    c.restore()
    if not watch: return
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


# ---------------- Parts 2-5 assets ----------------
def night_tower_town(c, t, minutes=6 * 60 - 12, jitter=1.0):
    town_night(c, t)
    clock_tower(c, W / 2, 1320, 0.95, t, minutes, jitter, night=True)


def street_lamp(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.2, 0.2, 0.28); c.set_line_width(16); c.move_to(0, 0); c.line_to(0, -420); c.stroke()
    glow(c, 0, -440, 220, (1, 0.85, 0.45), 0.55); c.set_source_rgb(1, 0.9, 0.6); c.arc(0, -440, 26, 0, 7); c.fill()
    c.restore()


def freeze(c, a):
    c.set_source_rgba(0.55, 0.70, 0.98, 0.4 * a); c.paint()


def lantern(c, x, y, s):
    glow(c, x, y, 260 * s, (1, 0.8, 0.4), 0.6)
    c.set_source_rgb(0.3, 0.2, 0.12); rrect(c, x - 30 * s, y - 45 * s, 60 * s, 90 * s, 10 * s); c.fill()
    c.set_source_rgb(1, 0.88, 0.5); rrect(c, x - 22 * s, y - 35 * s, 44 * s, 70 * s, 8 * s); c.fill()


def paper_note(c, x, y, s, lines, a=1.0, rot=-0.04):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.18 * a); rrect(c, -290, -190, 600, 400, 12); c.fill()
    c.set_source_rgba(1, 0.97, 0.86, a); rrect(c, -300, -200, 600, 400, 12); c.fill()
    c.set_source_rgba(0.85, 0.3, 0.3, a); c.arc(0, -180, 16, 0, 7); c.fill()
    for i, ln in enumerate(lines):
        text(c, ln, 0, -90 + i * 90, 58, (0.25, 0.15, 0.10), a)
    c.restore()


def wood_door(c, t, note_lines=None, note_a=1.0, note_s=0.55):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.98, 0.90, 0.72); g.add_color_stop_rgb(1, 0.90, 0.78, 0.60)
    c.set_source(g); c.paint()
    c.new_path(); rrect(c, 170, 160, 740, 1500, 30); shaded(c, (0.55, 0.32, 0.20), 170, 160, 910, 1660, 0.15, 0.25)
    c.set_source_rgba(1, 1, 1, 0.15); c.set_line_width(10)
    for y0 in (240, 900):
        rrect(c, 250, y0, 260, 560, 20); c.stroke(); rrect(c, 570, y0, 260, 560, 20); c.stroke()
    c.new_path(); c.arc(820, 960, 26, 0, 7); shaded(c, (1, 0.82, 0.3), 794, 934, 846, 986, 0.3, 0.3)
    if note_lines:
        paper_note(c, 540, 620, note_s, note_lines, note_a)


def photo_frame(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    glow(c, 0, 0, 420, (1, 0.85, 0.55), 0.35)
    c.new_path(); rrect(c, -230, -300, 460, 600, 20); shaded(c, (0.85, 0.62, 0.25), -230, -300, 230, 300, 0.3, 0.3)
    c.save(); rrect(c, -190, -260, 380, 520, 10); c.clip()
    g = cairo.LinearGradient(0, -260, 0, 260); g.add_color_stop_rgb(0, 0.75, 0.88, 1); g.add_color_stop_rgb(1, 1, 0.85, 0.80)
    c.set_source(g); c.paint()
    person(c, 0, 1000, 1.45, "tara", t=t, emotion="smile", blink_seed=0.1)
    c.set_source_rgba(1, 0.85, 0.6, 0.18); c.paint()
    c.restore(); c.restore()


def cracks(c, x, y, s, k, seed=0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(4)
    rng = np.random.default_rng(seed)
    for b in range(3):
        px, py = 0, -70; ang = rng.uniform(0, 6.28)
        c.move_to(px, py)
        for _ in range(int(2 + 4 * k)):
            ang += rng.uniform(-0.8, 0.8); px += 16 * math.cos(ang); py += 16 * math.sin(ang); c.line_to(px, py)
        c.stroke()
    c.restore()


def orbs(c, t, pts, k, a=1.0, r=22):
    """pts: list of (x0, y0, x1, y1). k: 0..1 travel."""
    for i, (x0, y0, x1, y1) in enumerate(pts):
        kk = min(1, max(0, k * 1.4 - i * 0.4 / max(1, len(pts))))
        x = x0 + (x1 - x0) * kk + 20 * math.sin(t * 3 + i); y = y0 + (y1 - y0) * kk - 120 * math.sin(math.pi * kk)
        glow(c, x, y, r * 4, (1, 0.85, 0.4), 0.55 * a)
        c.set_source_rgba(1, 0.97, 0.8, a); c.arc(x, y, r, 0, 7); c.fill()


def crowd(c, t, y, s, frozen=0.0, kinds=("villager", "teacher", "dad", "mom", "arjun", "villager", "mom"), x0=60, dx=160, look=0.0, emo="neutral"):
    for i, k in enumerate(kinds):
        tt = 0.0 if frozen > 0.5 else t
        person(c, x0 + i * dx, y + (i % 2) * 30, s * (0.95 + 0.05 * (i % 3)), k, t=tt + i * 0.7, emotion=emo,
               look=look if look else (0.6 if i < len(kinds) / 2 else -0.6), blink_seed=i * 0.37)


def bell_rings(c, x, y, t, k):
    for i in range(3):
        rr = 80 + ((t * 300 + i * 90) % 270)
        c.set_source_rgba(1, 0.9, 0.5, k * (1 - (rr - 80) / 270)); c.set_line_width(10)
        c.arc(x, y, rr, 0, 7); c.stroke()


def bulb(c, x, y, s, a):
    glow(c, x, y, 160 * s, (1, 0.95, 0.5), 0.7 * a)
    c.set_source_rgba(1, 0.95, 0.55, a); c.arc(x, y, 50 * s, 0, 7); c.fill()
    c.set_source_rgba(0.5, 0.5, 0.55, a); rrect(c, x - 26 * s, y + 40 * s, 52 * s, 40 * s, 8 * s); c.fill()


def tara_room(c, t):
    bedroom(c, t, box=False)
    c.new_path(); rrect(c, 160, 1320, 760, 380, 40); shaded(c, (0.62, 0.42, 0.30), 160, 1320, 920, 1700)  # bed frame
    c.new_path(); rrect(c, 380, 1130, 320, 150, 60); shaded(c, (1, 1, 1), 380, 1130, 700, 1280, 0.05, 0.1)  # pillow


def tara_in_bed(c, x, y, s, t, **kw):
    person(c, x, y, s, "tara", t=t, **kw)
    c.new_path(); rrect(c, x - 330 * s / 0.8, y - 300 * s, 660 * s / 0.8, 420 * s, 50 * s)
    shaded(c, (0.98, 0.68, 0.78), x - 330 * s / 0.8, y - 300 * s, x + 330 * s / 0.8, y + 120 * s, 0.15, 0.2)
    c.set_source_rgba(1, 1, 1, 0.5)
    for i in range(5):
        c.arc(x - 250 * s + i * 125 * s, y - 180 * s, 14 * s, 0, 7); c.fill()


def table_watch(c, t, note=True):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 1.0, 0.92, 0.76); g.add_color_stop_rgb(1, 0.88, 0.70, 0.50)
    c.set_source(g); c.paint()
    c.new_path(); c.rectangle(-50, 1000, W + 100, 920); shaded(c, (0.78, 0.55, 0.36), -50, 1000, W + 50, H, 0.1, 0.2)
    glow(c, 360, 1300, 300, (1, 0.95, 0.75), 0.5)
    c.set_source_rgb(0.18, 0.40, 0.85); rrect(c, 300, 1050, 120, 500, 30); c.fill()
    clock_face(c, 360, 1300, 130, 18 * 60 + 1, col=(0.98, 0.99, 1.0), rim=(0.75, 0.78, 0.85))
    if note:
        paper_note(c, 760, 1320, 0.5, ["Thank you", "for noticing.", "+1 min  - K"], 1, 0.08)
