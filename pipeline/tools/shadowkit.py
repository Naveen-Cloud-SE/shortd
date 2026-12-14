"""Shadow Strike art kit (sets, visual fx, shadows). Same town as The Minute Thief (clock tower square)."""
import sys, math
sys.path.insert(0, "/home/claude/tools"); sys.path.insert(0, "/home/claude/thief")
from minutethief import *
from supersid import air_arrows

SH = (0.13, 0.10, 0.30)  # shadow ink: deep indigo, never pure black


def shadow_of(c, x, y, s, kind, t, flat=True, a=0.45, dx=0.0, **kw):
    """Silhouette of a character. flat=True: lying on the ground behind them; False: standing up on its own."""
    c.save(); c.translate(x + dx, y)
    if flat:
        c.transform(cairo.Matrix(1, 0, -0.7, 0.3, 0, 0))
    c.push_group()
    person(c, 0, 0, s, kind, t=t, **kw)
    c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(*SH, 1); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def standing_shadow(c, x, y, s, kind, t, a=0.9, walk=0.0, eyes=True, **kw):
    shadow_of(c, x, y, s, kind, t, flat=False, a=a, walk=walk, **kw)
    if eyes:  # two soft white eyes so the shadows feel alive
        hy = y - s * PEOPLE[kind]["height"] * 735
        for side in (-1, 1):
            c.set_source_rgba(1, 1, 1, 0.85 * a); c.save(); c.translate(x + side * 40 * s, hy); c.scale(1, 1.3); c.arc(0, 0, 13 * s, 0, 7); c.restore(); c.fill()


# ---------------- sets ----------------
def set_town(c, t, p, minutes=8 * 60, wilt=0.0):
    clock_town(c, t, minutes=minutes, wilt=wilt)


def set_home(c, t, p):
    sky(c, (0.42, 0.74, 1.0), (0.88, 0.96, 1.0), h=1320)
    glow(c, 860, 260, 360, (1, 0.95, 0.6), 0.5); c.set_source_rgb(1, 0.97, 0.75); c.arc(860, 260, 66, 0, 7); c.fill()
    cloud(c, (120 + t * 14) % 1500 - 250, 330, 1.0)
    c.new_path(); c.rectangle(140, 620, 800, 720); shaded(c, (1.0, 0.86, 0.66), 140, 620, 940, 1340, 0.1, 0.2)
    c.new_path(); c.move_to(100, 630); c.line_to(540, 380); c.line_to(980, 630); c.close_path(); shaded(c, (0.92, 0.42, 0.35), 100, 380, 980, 630)
    for wx in (220, 700):
        c.set_source_rgb(0.75, 0.9, 1); rrect(c, wx, 760, 160, 160, 14); c.fill()
        c.set_source_rgb(1, 1, 1); c.set_line_width(8); rrect(c, wx, 760, 160, 160, 14); c.stroke()
    c.new_path(); rrect(c, 450, 1000, 180, 340, 16); shaded(c, (0.45, 0.62, 0.85), 450, 1000, 630, 1340)
    g = cairo.LinearGradient(0, 1320, 0, H); g.add_color_stop_rgb(0, 0.72, 0.88, 0.56); g.add_color_stop_rgb(1, 0.52, 0.76, 0.42)
    c.set_source(g); c.rectangle(-300, 1320, W + 600, H); c.fill()
    c.set_source_rgb(0.86, 0.80, 0.70); c.move_to(450, 1340); c.line_to(630, 1340); c.line_to(760, H); c.line_to(320, H); c.close_path(); c.fill()
    flowers(c, t, 0, 1360, 0.7, n=5, x0=170, dx=60); flowers(c, t, 0, 1360, 0.7, n=4, x0=720, dx=60)


def set_bank(c, t, p, open_k=1.0):
    sky(c, (0.42, 0.74, 1.0), (0.88, 0.96, 1.0), h=1320)
    c.new_path(); c.rectangle(80, 560, 920, 780); shaded(c, (0.96, 0.93, 0.86), 80, 560, 1000, 1340, 0.08, 0.2)
    c.new_path(); c.move_to(40, 570); c.line_to(540, 380); c.line_to(1040, 570); c.close_path(); shaded(c, (0.90, 0.86, 0.78), 40, 380, 1040, 570)
    text(c, "TOWN BANK", 540, 530, 60, (0.55, 0.42, 0.20), 1)
    for x in (160, 330, 750, 920):
        c.new_path(); c.rectangle(x - 34, 620, 68, 700); shaded(c, (1, 0.98, 0.94), x - 34, 620, x + 34, 1320, 0.1, 0.25)
    c.set_source_rgb(0.15, 0.12, 0.10); rrect(c, 430, 880, 220, 460, 20); c.fill()
    sq = 1 - 0.85 * open_k
    c.save(); c.translate(430, 0); c.scale(sq, 1); c.translate(-430, 0)
    c.new_path(); rrect(c, 430, 880, 220, 460, 20); shaded(c, (0.55, 0.35, 0.20), 430, 880, 650, 1340); c.restore()
    g = cairo.LinearGradient(0, 1320, 0, H); g.add_color_stop_rgb(0, 0.92, 0.86, 0.74); g.add_color_stop_rgb(1, 0.80, 0.72, 0.60)
    c.set_source(g); c.rectangle(-300, 1320, W + 600, H); c.fill()
    for i in range(4):
        c.set_source_rgb(0.85, 0.80, 0.70); c.rectangle(300 - i * 30, 1340 + i * 40, 480 + i * 60, 40); c.fill()


def set_vault(c, t, p):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.80, 0.84, 0.90); g.add_color_stop_rgb(1, 0.62, 0.66, 0.74)
    c.set_source(g); c.paint()
    for row in range(3):
        y = 420 + row * 300
        c.new_path(); c.rectangle(80, y, 920, 30); shaded(c, (0.55, 0.58, 0.66), 80, y, 1000, y + 30)
        for i in range(6):
            c.set_source_rgba(0.4, 0.42, 0.5, 0.35); c.set_line_width(4); rrect(c, 110 + i * 150, y - 120, 120, 110, 10); c.stroke()
    c.new_path(); c.arc(860, 1500, 260, 0, 7); shaded(c, (0.72, 0.75, 0.82), 600, 1240, 1120, 1760, 0.2, 0.3)
    c.set_source_rgb(0.5, 0.52, 0.6); c.set_line_width(14); c.arc(860, 1500, 200, 0, 7); c.stroke()
    for k in range(6):
        a = t * 0.3 + k * math.pi / 3
        c.move_to(860, 1500); c.line_to(860 + 150 * math.cos(a), 1500 + 150 * math.sin(a)); c.stroke()
    c.set_source_rgb(0.85, 0.82, 0.78); c.rectangle(0, 1700, W, 300); c.fill()


def set_night(c, t, p, lamps=1.0):
    town_night(c, t)
    for x in (150, 930):
        if lamps > 0.05: street_lamp(c, x, 1500, 1.0, t)
        else:
            c.set_source_rgb(0.2, 0.2, 0.28); c.set_line_width(16); c.move_to(x, 1500); c.line_to(x, 1080); c.stroke()


def set_alley(c, t, p, gold=True, light=0.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.30, 0.24, 0.55); g.add_color_stop_rgb(1, 0.18, 0.15, 0.36)
    c.set_source(g); c.paint()
    for side in (-1, 1):  # converging brick walls
        c.new_path()
        if side < 0: c.move_to(0, 0); c.line_to(400, 500); c.line_to(400, 1350); c.line_to(0, H); c.close_path()
        else: c.move_to(W, 0); c.line_to(680, 500); c.line_to(680, 1350); c.line_to(W, H); c.close_path()
        shaded(c, (0.45, 0.32, 0.55), 0, 0, W, H, 0.1, 0.2)
        c.set_source_rgba(0.25, 0.18, 0.35, 0.5); c.set_line_width(4)
        for r in range(14):
            y0, y1 = r * 140, 500 + r * 62
            if side < 0: c.move_to(0, y0); c.line_to(400, y1)
            else: c.move_to(W, y0); c.line_to(680, y1)
            c.stroke()
    c.set_source_rgb(0.22, 0.18, 0.36); c.rectangle(400, 500, 280, 850); c.fill()
    glow(c, 540, 600, 120, (0.7, 0.6, 1.0), 0.4)
    g = cairo.LinearGradient(0, 1350, 0, H); g.add_color_stop_rgb(0, 0.30, 0.26, 0.45); g.add_color_stop_rgb(1, 0.22, 0.18, 0.34)
    c.set_source(g); c.move_to(400, 1350); c.line_to(680, 1350); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    if gold:
        for i, (gx, gy) in enumerate(((500, 1350), (580, 1350), (540, 1310))):
            c.new_path(); c.arc(gx, gy, 46, 0, 7); shaded(c, (0.85, 0.65, 0.35), gx - 46, gy - 46, gx + 46, gy + 46, 0.2, 0.3)
            text(c, "$", gx, gy + 14, 36, (1, 0.85, 0.3), 1)
        glow(c, 540, 1320, 140, (1, 0.85, 0.3), 0.5)
    if light > 0:
        c.set_source_rgba(1, 0.97, 0.85, 0.7 * light); c.paint()


def set_wall(c, t, p):
    sky(c, (0.42, 0.74, 1.0), (0.88, 0.96, 1.0), h=600)
    c.new_path(); c.rectangle(0, 300, W, 1100); shaded(c, (0.92, 0.80, 0.66), 0, 300, W, 1400, 0.08, 0.15)
    c.set_source_rgba(0.6, 0.45, 0.35, 0.35); c.set_line_width(4)
    for r in range(18):
        y = 300 + r * 62; c.move_to(0, y); c.line_to(W, y); c.stroke()
        for k in range(9):
            x = k * 130 + (65 if r % 2 else 0); c.move_to(x, y); c.line_to(x, y + 62); c.stroke()
    g = cairo.LinearGradient(0, 1400, 0, H); g.add_color_stop_rgb(0, 0.86, 0.80, 0.70); g.add_color_stop_rgb(1, 0.76, 0.70, 0.60)
    c.set_source(g); c.rectangle(0, 1400, W, H); c.fill()


def set_plain(c, t, p):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.90, 0.94, 1.0); g.add_color_stop_rgb(1, 1.0, 0.95, 0.88)
    c.set_source(g); c.paint()


SETS = dict(town=set_town, home=set_home, bank=set_bank, vault=set_vault, night=set_night, alley=set_alley, wall=set_wall, plain=set_plain)


# ---------------- visual fx ----------------
def fx_shadow(c, p, t, kind, x, y, s=0.75, to_x=None, a=0.9, walk=0.0, rise=0.0, **kw):
    """A standing shadow. rise: peel up from the ground over p (0..1 window)."""
    if to_x is not None:
        k = ease(min(1, p / 0.8)); x = x + (to_x - x) * k; walk = walk or 1.6 * (1 - k)
    if rise:
        k = ease(seg(p, rise[0], rise[1]))
        c.save(); c.translate(x, y); c.transform(cairo.Matrix(1, 0, -0.7 * (1 - k), 0.3 + 0.7 * k, 0, 0)); c.translate(-x, -y)
        standing_shadow(c, x, y, s, kind, t, a=a, walk=walk, eyes=k > 0.6, **kw); c.restore()
    else:
        standing_shadow(c, x, y, s, kind, t, a=a, walk=walk, **kw)


def fx_shadow_crowd(c, p, t, y=1560, s=0.5, n=8, walk=0.0, drift=0.0, a=0.85, x0=90, dx=125):
    kinds = ["villager", "teacher", "dad", "mom", "arjun", "meera", "stark", "villager", "oldman", "mom"]
    for i in range(n):
        x = x0 + i * dx + drift * 300 * p
        standing_shadow(c, x, y + (i % 2) * 40, s * (0.9 + 0.1 * (i % 3)), kinds[i % len(kinds)], t + i * 0.7, a=a, walk=walk)


def fx_note(c, p, t, x=540, y=900, s=0.9, lines=("We quit.", "Nobody listens", "to shadows."), k0=0.1):
    paper_note(c, x, y, s, list(lines), ease(seg(p, k0, k0 + 0.2)))


def fx_point(c, p, t, x0=300, y0=1000, x1=700, y1=900):
    k = seg(p, 0.2, 0.5)
    air_arrows(c, x0, y0, x1, y1, t, k, 4, (1, 0.85, 0.3), 2.0)


def fx_wall_draw(c, p, t, x=540, y=1150, s=1.0, done=False):
    """Chalk drawing of a tall figure in a long coat, revealed stroke by stroke."""
    k = 1.0 if done else seg(p, 0.15, 0.85)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(1, 1, 1); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    strokes = [[(0, -560), (0, -560)], "head", [(-70, -460), (-110, 60)], [(70, -460), (110, 60)], [(-110, 60), (110, 60)],
               [(-70, -460), (70, -460)], [(-40, 60), (-50, 220)], [(40, 60), (50, 220)]]
    n = len(strokes); done = k * n
    for i, st in enumerate(strokes):
        f = max(0, min(1, done - i))
        if f <= 0: break
        if st == "head":
            c.arc(0, -540, 60, -math.pi / 2, -math.pi / 2 + 2 * math.pi * f); c.stroke()
        else:
            (ax, ay), (bx, by) = st; c.move_to(ax, ay); c.line_to(ax + (bx - ax) * f, ay + (by - ay) * f); c.stroke()
    if k >= 1:
        text(c, "NO SHADOW?", 0, -680, 64, (1, 0.85, 0.3), 1 if done else seg(p, 0.85, 0.95), stroke=10)
    c.restore()


def fx_lights(c, p, t, n=10, y=1450, k0=0.1):
    """People holding up torches and phone lights."""
    for i in range(n):
        k = ease(seg(p, k0 + 0.04 * i, k0 + 0.2 + 0.04 * i))
        x = 60 + i * 100; yy = y + (i % 3) * 30
        glow(c, x, yy - 40, 220, (1, 0.95, 0.7), 0.6 * k)
        c.set_source_rgba(1, 1, 0.9, 0.25 * k)
        c.move_to(x, yy - 40); c.line_to(540 - 60, 700); c.line_to(540 + 60, 700); c.close_path(); c.fill()
        c.set_source_rgba(0.95, 0.95, 1, k); c.arc(x, yy - 40, 18, 0, 7); c.fill()


def fx_dark(c, p, t, k0=0.3, k1=0.6, a=0.55):
    c.set_source_rgba(0.08, 0.06, 0.2, a * seg(p, k0, k1)); c.paint()


def fx_flash(c, p, t, k0=0.3, k1=0.5):
    f = seg(p, k0, k1) * (1 - seg(p, k1, k1 + 0.3)); c.set_source_rgba(1, 0.98, 0.9, 0.8 * f); c.paint()


def fx_empty(c, p, t):
    text(c, "EMPTY!", 540, 760, 120, (0.9, 0.25, 0.25), seg(p, 0.2, 0.35), stroke=14)


def fx_ground_q(c, p, t, x=540, y=1640):
    k = seg(p, 0.35, 0.55)
    c.set_source_rgba(1, 0.85, 0.3, 0.5 * k); c.set_line_width(6); c.set_dash([16, 10])
    c.save(); c.translate(x + 120, y + 10); c.scale(1, 0.3); c.arc(0, 0, 160, 0, 7); c.restore(); c.stroke(); c.set_dash([])
    text(c, "?", x + 130, y + 30, 120, (1, 0.85, 0.3), k, stroke=12)


def fx_shrink(c, p, t, x=540, y=1500, s=0.9):
    """The stranger shrinks back into a flat shadow and slides away."""
    k = ease(seg(p, 0.1, 0.8))
    standing_shadow(c, x + 300 * k, y, s * (1 - 0.6 * k), "stranger", t, a=0.95 - 0.3 * k)


def fx_sparkles(c, p, t, box=(0, 300, 1080, 1400), col=(1, 0.95, 0.6), n=20):
    sparkles(c, t, n, tuple(box), tuple(col), 20)


def fx_zzz(c, p, t, x=700, y=700):
    zzz(c, x, y, t)


def fx_flat(c, p, t, kind, x, y, s=0.75, a=0.45):
    shadow_of(c, x, y, s, kind, t, flat=True, a=a)


def fx_text(c, p, t, s, x=540, y=400, size=80, col=(1, 0.85, 0.3), k0=0.1):
    text(c, s, x, y, size, tuple(col), seg(p, k0, k0 + 0.15), stroke=12)


VFX = dict(flat=fx_flat, txt=fx_text, shadow=fx_shadow, shadow_crowd=fx_shadow_crowd, note=fx_note, point=fx_point, wall_draw=fx_wall_draw,
           lights=fx_lights, dark=fx_dark, flash=fx_flash, empty=fx_empty, ground_q=fx_ground_q, shrink=fx_shrink,
           sparkles=fx_sparkles)


def draw_stranger(c, x, y, s, t, talk=0.0, fade=0.0, **kw):
    glow(c, x, y - 500 * s, 420 * s, (0.6, 0.45, 1.0), 0.35)
    c.push_group(); person(c, x, y, s, "stranger", t=t, talk=talk, blink_seed=2.2, **kw); c.pop_group_to_source(); c.paint_with_alpha(1 - fade)


DRAW = dict(stranger=draw_stranger)


def register_fx():
    sys.path.insert(0, "/home/claude/thief")
    import common_t  # adds bell + crack sounds to bluedoor.FX
