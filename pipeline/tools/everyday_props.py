"""Props for "Things You Use Every Day" hologram shots. Each prop draws centred on (W/2, CY) inside Bixy's
hologram (about 820 x 900 px). Signature: prop(c, p, t, variant)."""
import math
from supersid import *

CX, CY = W / 2, 1000


def label(c, s, y, k=1.0, col=(0.2, 0.35, 0.65), size=52):
    text(c, s, CX, y, size, col, k)


def stamp(c, s, x, y, k, col=(0.9, 0.2, 0.2), rot=-0.2):
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k)
    c.set_source_rgba(*col, k); c.set_line_width(10); rrect(c, -170, -60, 340, 120, 20); c.stroke()
    text(c, s, 0, 20, 80, col, k)
    c.restore()


def cross(c, x, y, r, k):
    if k <= 0: return
    c.set_source_rgba(0.9, 0.2, 0.2, k); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - r, y - r); c.line_to(x + r, y + r); c.move_to(x + r, y - r); c.line_to(x - r, y + r); c.stroke()


def tick(c, x, y, r, k):
    if k <= 0: return
    c.set_source_rgba(0.2, 0.7, 0.35, k); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - r, y); c.line_to(x - r * 0.3, y + r * 0.7); c.line_to(x + r, y - r * 0.8); c.stroke()


# ---------- 2. fuel gauge arrow ----------
def fuel_pump_icon(c, x, y, s, col=(0.95, 0.6, 0.15)):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*col); rrect(c, -30, -50, 50, 90, 8); c.fill()
    c.set_source_rgb(0.12, 0.12, 0.16); rrect(c, -22, -40, 34, 24, 4); c.fill()
    c.set_source_rgb(*col); c.set_line_width(8); c.move_to(20, -30); c.line_to(38, -20); c.line_to(38, 25); c.stroke()
    c.restore()


def fuel(c, p, t, v):
    if v in ("gauge", "icon"):
        c.save(); c.translate(CX, CY + 60)
        c.set_source_rgb(0.12, 0.13, 0.18); c.arc(0, 0, 330, math.pi, 2 * math.pi); c.close_path(); c.fill()
        c.set_source_rgb(0.2, 0.22, 0.3); c.set_line_width(14); c.arc(0, 0, 330, math.pi, 2 * math.pi); c.stroke()
        for k in range(9):
            a = math.pi + k * math.pi / 8
            c.set_source_rgb(1, 1, 1); c.set_line_width(8 if k % 4 == 0 else 4)
            c.move_to(260 * math.cos(a), 260 * math.sin(a)); c.line_to(300 * math.cos(a), 300 * math.sin(a)); c.stroke()
        text(c, "E", -250, -30, 56, (1, 0.35, 0.3), 1); text(c, "F", 250, -30, 56, (1, 1, 1), 1)
        na = math.pi + 0.35 * math.pi + 0.05 * math.sin(t * 2)
        c.set_source_rgb(1, 0.3, 0.25); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(0, 0); c.line_to(230 * math.cos(na), 230 * math.sin(na)); c.stroke()
        c.set_source_rgb(0.9, 0.9, 0.95); c.arc(0, 0, 22, 0, 7); c.fill()
        fuel_pump_icon(c, 0, -120, 1.1)
        k = 0.5 + 0.5 * math.sin(t * 6)
        glow(c, -90, -130, 80, (1, 0.8, 0.2), 0.8 * k)
        c.set_source_rgb(1, 0.85, 0.2); c.move_to(-120, -130); c.line_to(-80, -155); c.line_to(-80, -105); c.close_path(); c.fill()
        c.restore()
        if v == "gauge": label(c, "the tiny arrow  <", CY + 230, seg(p, 0.2, 0.4))
    elif v in ("car", "car2"):
        c.save(); c.translate(CX, CY + 40)
        c.new_path(); rrect(c, -340, -60, 680, 150, 50); shaded(c, (0.95, 0.35, 0.3), -340, -60, 340, 90, 0.2, 0.2)
        c.new_path(); c.move_to(-200, -60); c.line_to(-130, -170); c.line_to(150, -170); c.line_to(230, -60); c.close_path()
        shaded(c, (0.95, 0.35, 0.3), -200, -170, 230, -60)
        c.set_source_rgb(0.7, 0.9, 1); c.move_to(-170, -70); c.line_to(-115, -155); c.line_to(0, -155); c.line_to(0, -70); c.fill()
        c.move_to(20, -70); c.line_to(20, -155); c.line_to(140, -155); c.line_to(200, -70); c.fill()
        for wx in (-210, 210):
            c.set_source_rgb(0.12, 0.12, 0.15); c.arc(wx, 90, 62, 0, 7); c.fill(); c.set_source_rgb(0.75, 0.75, 0.8); c.arc(wx, 90, 26, 0, 7); c.fill()
        k = 0.5 + 0.5 * math.sin(t * 6)
        glow(c, -280, -20, 110, (1, 0.85, 0.2), 0.8 * k)
        c.set_source_rgb(1, 0.9, 0.3); rrect(c, -315, -50, 60, 55, 10); c.fill()
        c.set_source_rgb(0.4, 0.3, 0.1); c.set_line_width(4); rrect(c, -315, -50, 60, 55, 10); c.stroke()
        c.restore()
        fuel_pump_icon(c, CX - 60, CY - 330, 0.9)
        c.set_source_rgb(1, 0.85, 0.2); c.move_to(CX - 150, CY - 330); c.line_to(CX - 110, CY - 355); c.line_to(CX - 110, CY - 305); c.close_path(); c.fill()
        air_arrows(c, CX - 180, CY - 300, CX - 300, CY - 60, t, 1, 3, (1, 0.7, 0.1), 1.6)
        label(c, "arrow LEFT = fuel door LEFT", CY + 300, seg(p, 0.2, 0.4))
        if v == "car2": label(c, "most newer cars have it", CY + 370, seg(p, 0.3, 0.5), (0.25, 0.6, 0.35), 44)


# ---------- 3. F and J bumps ----------
def keys(c, p, t, v):
    rows = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    kw = 74
    x0 = CX - 5 * kw
    c.set_source_rgb(0.22, 0.24, 0.3); rrect(c, x0 - 30, CY - 190, 10 * kw + 60, 3 * kw + 80, 24); c.fill()
    for r, row in enumerate(rows):
        for i, ch in enumerate(row):
            x = x0 + i * kw + r * 18; y = CY - 160 + r * kw
            hot = ch in "FJ"
            c.new_path(); rrect(c, x, y, kw - 8, kw - 8, 12)
            shaded(c, (1, 0.85, 0.3) if hot and v != "plain" else (0.95, 0.96, 1), x, y, x + kw, y + kw, 0.1, 0.2)
            text(c, ch, x + (kw - 8) / 2, y + 44, 30, (0.2, 0.2, 0.3), 1)
            if hot:
                c.set_source_rgb(0.3, 0.3, 0.35); c.set_line_width(5); c.move_to(x + 22, y + 56); c.line_to(x + kw - 30, y + 56); c.stroke()
                if v != "plain": glow(c, x + kw / 2, y + kw / 2, 60, (1, 0.85, 0.3), 0.5 + 0.3 * math.sin(t * 5))
    if v in ("hands", "fast"):
        for side, ch in ((-1, 3), (1, 6)):
            x = x0 + ch * kw + 18 + (kw - 8) / 2
            c.set_source_rgba(0.97, 0.80, 0.68, 0.95); c.save(); c.translate(x, CY - 160 + kw + 10); c.scale(0.7, 1); c.arc(0, 0, 40, 0, 7); c.restore(); c.fill()
        label(c, "HOME ROW", CY + 200, seg(p, 0.2, 0.4), (0.85, 0.5, 0.1), 64)
    if v == "fast":
        for i in range(8):
            k = (t * 2 + i / 8) % 1
            text(c, "abcdefgh"[i], CX - 300 + 80 * i, CY - 260 - 60 * k, 44, (0.25, 0.55, 0.95), 1 - k)
        label(c, "eyes on the screen = faster typing", CY + 290, seg(p, 0.3, 0.5), (0.2, 0.35, 0.65), 40)


# ---------- 4. chips packet nitrogen ----------
def chip_bag(c, x, y, s, t, puff=1.0, col=(0.95, 0.3, 0.25)):
    c.save(); c.translate(x, y); c.scale(s, s)
    wob = 6 * math.sin(t * 2)
    c.new_path(); c.move_to(-170, -230); c.line_to(170, -230)
    c.curve_to(170 + 60 * puff + wob, -100, 170 + 60 * puff - wob, 100, 170, 230); c.line_to(-170, 230)
    c.curve_to(-170 - 60 * puff - wob, 100, -170 - 60 * puff + wob, -100, -170, -230); c.close_path()
    shaded(c, col, -230, -230, 230, 230, 0.25, 0.25)
    c.set_source_rgb(1, 1, 1)
    for yy in (-235, 225): rrect(c, -175, yy - 10, 350, 22, 6); c.fill()
    text(c, "CHIPS", 0, -40, 90, (1, 0.9, 0.3), 1, stroke=10)
    c.set_source_rgb(1, 0.82, 0.3)
    for i in range(5):
        c.save(); c.translate(-90 + 45 * i, 120); c.rotate(i); c.scale(1, 0.6); c.arc(0, 0, 34, 0, 7); c.restore(); c.fill()
    c.restore()


def molecule(c, x, y, s, lab, col, a=1.0):
    c.set_source_rgba(*col, a)
    c.arc(x - 18 * s, y, 22 * s, 0, 7); c.fill(); c.arc(x + 18 * s, y, 22 * s, 0, 7); c.fill()
    text(c, lab, x, y + 10 * s, 26 * s, (1, 1, 1), a)


def chips(c, p, t, v):
    if v in ("bag", "icon"):
        chip_bag(c, CX, CY, 1.3, t)
        if v == "bag":
            for i in range(7):
                k = (t * 0.4 + i / 7) % 1
                molecule(c, CX - 260 + (i * 97) % 520, CY - 200 + (i * 61) % 300 + 20 * math.sin(t + i), 1.2, "N2", (0.3, 0.5, 0.95), 0.9)
            label(c, "mostly NITROGEN", CY + 380, seg(p, 0.2, 0.4), (0.3, 0.5, 0.95), 58)
    elif v == "fresh":
        chip_bag(c, CX - 170, CY + 30, 0.8, t)
        molecule(c, CX + 220, CY - 120, 1.8, "O2", (0.95, 0.35, 0.3)); cross(c, CX + 220, CY - 120, 80, seg(p, 0.2, 0.35))
        molecule(c, CX + 220, CY + 120, 1.8, "N2", (0.3, 0.5, 0.95)); tick(c, CX + 220, CY + 230, 50, seg(p, 0.45, 0.6))
        label(c, "oxygen makes oil go stale", CY - 330, 1, (0.85, 0.3, 0.3), 40)
        label(c, "nitrogen keeps chips fresh", CY + 380, seg(p, 0.45, 0.6), (0.3, 0.5, 0.95), 44)
    elif v == "crush":
        squeeze = 0.5 + 0.5 * math.sin(t * 3)
        chip_bag(c, CX, CY + 40, 1.1, t, puff=1.0 - 0.3 * squeeze)
        c.set_source_rgb(0.5, 0.5, 0.6); rrect(c, CX - 260, CY - 360 + 40 * squeeze, 520, 60, 14); c.fill()
        label(c, "a soft cushion", CY + 390, seg(p, 0.2, 0.4), (0.2, 0.6, 0.35), 58)


# ---------- 5. toothpaste squares ----------
def tube(c, x, y, s, t, squares=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.new_path(); c.move_to(-110, -260); c.line_to(110, -260); c.line_to(70, 220); c.line_to(-70, 220); c.close_path()
    shaded(c, (0.95, 0.97, 1), -110, -260, 110, 220, 0.1, 0.25)
    c.set_source_rgb(0.2, 0.5, 0.95); c.rectangle(-100, -150, 200, 120); c.fill()
    text(c, "PASTE", 0, -75, 54, (1, 1, 1), 1)
    c.set_source_rgb(0.85, 0.87, 0.92); rrect(c, -125, -300, 250, 50, 8); c.fill()
    if squares:
        c.set_source_rgb(0.15, 0.65, 0.3); c.rectangle(-112, -296, 40, 40); c.fill()
    c.new_path(); rrect(c, -40, 220, 80, 70, 14); shaded(c, (0.95, 0.4, 0.4), -40, 220, 40, 290)
    c.restore()


def toothpaste(c, p, t, v):
    if v in ("myth", "icon"):
        for i, col in enumerate(((0.15, 0.65, 0.3), (0.2, 0.45, 0.95), (0.9, 0.25, 0.25), (0.1, 0.1, 0.12))):
            x = CX - 300 + 200 * i
            c.set_source_rgb(*col); c.rectangle(x - 60, CY - 260, 120, 120); c.fill()
        if v == "myth":
            label(c, "natural?  medicine?  chemical?", CY - 40, 1, (0.4, 0.4, 0.5), 40)
            stamp(c, "MYTH", CX, CY + 160, seg(p, 0.25, 0.45))
    elif v in ("machine", "seal"):
        c.set_source_rgb(0.45, 0.47, 0.55); rrect(c, CX - 400, CY + 160, 800, 50, 20); c.fill()
        for i in range(3):
            x = CX - 260 + ((t * 120 + i * 260) % 780)
            if x > CX + 380: continue
            c.save(); c.translate(x, CY + 160); c.rotate(math.pi / 2)
            tube(c, -160, 0, 0.55, t); c.restore()
        sx = CX; c.set_source_rgb(0.25, 0.27, 0.35); rrect(c, sx - 50, CY - 360, 100, 90, 16); c.fill()
        on = 0.6 + 0.4 * math.sin(t * 12)
        c.set_source_rgba(1, 0.2, 0.2, 0.7 * on); c.set_line_width(8); c.move_to(sx, CY - 270); c.line_to(sx, CY + 120); c.stroke()
        text(c, "LIGHT SENSOR", sx, CY - 390, 40, (0.3, 0.3, 0.45), 1)
        if v == "seal":
            stamp(c, "CUT & SEAL", CX, CY + 340, seg(p, 0.2, 0.4), (0.2, 0.6, 0.35), 0)
        else:
            label(c, "the square = 'stop here!'", CY + 330, seg(p, 0.2, 0.4))
    elif v == "box":
        c.new_path(); rrect(c, CX - 260, CY - 300, 520, 600, 20); shaded(c, (0.2, 0.5, 0.95), CX - 260, CY - 300, CX + 260, CY + 300, 0.1, 0.2)
        c.set_source_rgb(1, 1, 1); rrect(c, CX - 200, CY - 120, 400, 360, 14); c.fill()
        text(c, "INGREDIENTS", CX, CY - 60, 44, (0.2, 0.3, 0.5), 1)
        c.set_source_rgb(0.75, 0.78, 0.85)
        for i in range(6): rrect(c, CX - 170, CY - 20 + i * 40, 340 - 40 * (i % 3), 14, 7); c.fill()
        glow(c, CX, CY + 60, 300, (1, 0.95, 0.5), 0.3 * (0.5 + 0.5 * math.sin(t * 4)))


# ---------- 6. padlock hole ----------
def padlock(c, x, y, s, t, hole_glow=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.7, 0.72, 0.78); c.set_line_width(46); c.arc(0, -120, 120, math.pi, 2 * math.pi); c.stroke()
    c.move_to(-120, -120); c.line_to(-120, -20); c.move_to(120, -120); c.line_to(120, -20); c.stroke()
    c.new_path(); rrect(c, -190, -40, 380, 330, 50); shaded(c, (0.95, 0.75, 0.2), -190, -40, 190, 290, 0.2, 0.25)
    c.set_source_rgb(0.25, 0.2, 0.1); c.arc(0, 90, 30, 0, 7); c.fill(); c.rectangle(-10, 90, 20, 70); c.fill()
    if hole_glow > 0: glow(c, 80, 290, 90, (0.4, 0.75, 1), hole_glow)
    c.set_source_rgb(0.12, 0.1, 0.08); c.save(); c.translate(80, 288); c.scale(1, 0.5); c.arc(0, 0, 14, 0, 7); c.restore(); c.fill()
    c.restore()


def lock(c, p, t, v):
    if v in ("lock", "icon"):
        padlock(c, CX, CY - 80, 1.3, t, 0.8 if v == "lock" else 0)
        if v == "lock":
            for i in range(10):
                k = (t * 0.8 + i / 10) % 1
                x = CX - 300 + (i * 67) % 600; y = CY - 450 + 500 * k
                c.set_source_rgba(0.3, 0.6, 1, 0.8); c.move_to(x, y - 22); c.curve_to(x + 12, y, x + 10, y + 12, x, y + 12); c.curve_to(x - 10, y + 12, x - 12, y, x, y - 22); c.fill()
            label(c, "rain gets inside", CY + 400, seg(p, 0.2, 0.4))
    elif v == "water":
        padlock(c, CX, CY - 120, 1.3, t, 0.9)
        hx, hy = CX + 80 * 1.3, CY - 120 + 290 * 1.3
        for i in range(4):
            k = (t * 1.2 + i / 4) % 1
            y = hy + 10 + 220 * k
            c.set_source_rgba(0.3, 0.6, 1, 1 - k); c.move_to(hx, y - 22); c.curve_to(hx + 12, y, hx + 10, y + 12, hx, y + 12); c.curve_to(hx - 10, y + 12, hx - 12, y, hx, y - 22); c.fill()
        label(c, "the hole lets water drain out", CY + 400, seg(p, 0.2, 0.4))
    elif v == "rust":
        padlock(c, CX - 160, CY - 40, 0.8, t, 0.6); tick(c, CX - 160, CY + 330, 60, seg(p, 0.1, 0.3))
        text(c, "RUST", CX + 230, CY - 120, 70, (0.7, 0.35, 0.15), 1); cross(c, CX + 230, CY - 140, 90, seg(p, 0.2, 0.35))
        text(c, "ICE", CX + 230, CY + 160, 70, (0.4, 0.7, 1), 1); cross(c, CX + 230, CY + 140, 90, seg(p, 0.45, 0.6))


# ---------- 7. jeans watch pocket ----------
def jeans_front(c, x, y, s, t, glow_k=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.new_path(); c.move_to(-300, -260); c.line_to(300, -260); c.line_to(320, 300); c.line_to(-320, 300); c.close_path()
    shaded(c, (0.22, 0.38, 0.70), -320, -260, 320, 300, 0.15, 0.2)
    c.set_source_rgb(0.18, 0.32, 0.62); c.rectangle(-300, -260, 600, 60); c.fill()
    c.set_source_rgba(1, 0.7, 0.3, 0.9); c.set_line_width(4); c.set_dash([12, 8])
    c.move_to(-300, -200); c.line_to(300, -200); c.stroke()
    c.move_to(80, -200); c.curve_to(110, -60, 200, 0, 310, 10); c.stroke()  # front pocket
    c.set_dash([])
    if glow_k > 0: glow(c, 190, -110, 140, (1, 0.85, 0.3), glow_k)
    c.set_source_rgba(1, 0.7, 0.3, 1); c.set_line_width(5); c.set_dash([10, 7])
    rrect(c, 140, -190, 110, 110, 8); c.stroke(); c.set_dash([])  # watch pocket
    for rx, ry in ((140, -190), (250, -190)):
        c.set_source_rgb(0.85, 0.6, 0.3); c.arc(rx, ry, 8, 0, 7); c.fill()
    c.set_source_rgb(0.85, 0.6, 0.3); c.arc(0, -230, 16, 0, 7); c.fill()
    c.restore()


def pocket_watch(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.85, 0.7, 0.25); c.set_line_width(6); c.arc(0, -78, 14, 0, 7); c.stroke()
    clock_face(c, 0, 0, 60, 3 * 60 + 10 + t * 2, rim=(0.9, 0.72, 0.25))
    c.restore()


def jeans(c, p, t, v):
    if v in ("pocket", "icon"):
        jeans_front(c, CX, CY + 40, 1.15, t, 0.7)
        if v == "pocket":
            stamp(c, "1800s", CX - 150, CY - 280, seg(p, 0.2, 0.4), (0.75, 0.5, 0.15), -0.15)
    elif v in ("watch", "inside"):
        jeans_front(c, CX, CY + 40, 1.15, t, 0.5)
        k = ease(seg(p, 0.1, 0.6)) if v == "inside" else 0.0
        wx = CX + 1.15 * 195; wy = CY + 40 + 1.15 * (-135) - 330 * (1 - k)
        pocket_watch(c, wx, wy, 1.1 - 0.35 * k, t)
        label(c, "pocket watch" if v == "watch" else "the WATCH POCKET", CY - 360, seg(p, 0.15, 0.3), (0.75, 0.5, 0.15), 56)


# ---------- 8. bubble wrap ----------
def bubbles(c, x0, y0, w, h, r, t, pop=None):
    for j in range(int(h / (2.3 * r))):
        for i in range(int(w / (2.3 * r))):
            x = x0 + r * 1.2 + i * 2.3 * r + (j % 2) * 1.15 * r; y = y0 + r * 1.2 + j * 2.3 * r
            if x > x0 + w - r: continue
            popped = pop and ((i * 7 + j * 3) % 11) < pop
            c.set_source_rgba(0.85, 0.95, 1, 0.5 if popped else 0.9); c.arc(x, y, r * (0.5 if popped else 1), 0, 7); c.fill()
            if not popped:
                c.set_source_rgba(1, 1, 1, 0.9); c.arc(x - r * 0.35, y - r * 0.35, r * 0.25, 0, 7); c.fill()


def bubble(c, p, t, v):
    if v in ("wall", "flop", "icon"):
        c.set_source_rgb(0.98, 0.9, 0.8); rrect(c, CX - 360, CY - 380, 720, 640, 20); c.fill()
        c.set_source_rgba(0.55, 0.8, 0.95, 0.5); rrect(c, CX - 330, CY - 350, 660, 580, 16); c.fill()
        bubbles(c, CX - 330, CY - 350, 660, 580, 26, t)
        c.set_source_rgb(0.75, 0.55, 0.35); rrect(c, CX - 380, CY + 260, 760, 120, 14); c.fill()  # sofa
        if v == "wall": label(c, "1957: bubble WALLPAPER?", CY + 440, seg(p, 0.15, 0.35), (0.75, 0.4, 0.2), 50)
        if v == "flop": stamp(c, "FLOP!", CX, CY - 60, seg(p, 0.15, 0.35))
    elif v == "box":
        c.new_path(); c.move_to(CX - 320, CY - 120); c.line_to(CX + 320, CY - 120); c.line_to(CX + 320, CY + 340); c.line_to(CX - 320, CY + 340); c.close_path()
        shaded(c, (0.85, 0.65, 0.42), CX - 320, CY - 120, CX + 320, CY + 340, 0.1, 0.2)
        c.set_source_rgba(0.75, 0.9, 1, 0.8); rrect(c, CX - 260, CY - 330, 520, 380, 40); c.fill()
        bubbles(c, CX - 260, CY - 330, 520, 380, 22, t)
        c.set_source_rgb(0.25, 0.27, 0.35); rrect(c, CX - 160, CY - 270, 320, 210, 14); c.fill()
        c.set_source_rgb(0.5, 0.8, 1); rrect(c, CX - 140, CY - 250, 280, 170, 8); c.fill()
        text(c, "FRAGILE", CX, CY + 150, 80, (0.85, 0.2, 0.2), 1)
        label(c, "its REAL job: shipping", CY + 430, seg(p, 0.2, 0.4), (0.2, 0.6, 0.35), 50)


# ---------- 9. ferrite bead ----------
def ferrite(c, p, t, v):
    y = CY + 40
    c.set_source_rgb(0.15, 0.15, 0.18); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(CX - 400, y); c.line_to(CX + 400, y); c.stroke()
    c.new_path(); rrect(c, CX - 80, y - 60, 160, 120, 50); shaded(c, (0.22, 0.22, 0.26), CX - 80, y - 60, CX + 80, y + 60, 0.25, 0.25)
    c.set_source_rgb(0.75, 0.75, 0.8); rrect(c, CX + 330, y - 40, 90, 80, 14); c.fill()  # plug
    if v in ("noise", "inside"):
        c.set_source_rgba(0.95, 0.35, 0.3, 0.9); c.set_line_width(6)
        for k in range(3):
            c.new_path()
            for i in range(60):
                x = CX - 400 + i * 5.5; yy = y - 90 - k * 40 + 22 * math.sin(i * 0.6 + t * 8 + k)
                (c.move_to if i == 0 else c.line_to)(x, yy)
            c.stroke()
        c.set_source_rgba(0.3, 0.75, 0.4, 0.9)
        for k in range(3):
            c.move_to(CX + 100, y - 90 - k * 40); c.line_to(CX + 380, y - 90 - k * 40); c.stroke()
        label(c, "electrical NOISE", CY - 330, 1, (0.9, 0.3, 0.3), 56)
    if v in ("inside", "bead"):
        glow(c, CX, y, 150, (0.6, 0.7, 1), 0.6)
        stamp(c, "FERRITE", CX, y + 230, seg(p, 0.2, 0.4), (0.3, 0.4, 0.8), 0)
    if v == "bead":
        label(c, "the noise blocker", CY - 330, 1, (0.3, 0.4, 0.8), 56)


PROPS = dict(fuel=fuel, keys=keys, chips=chips, toothpaste=toothpaste, lock=lock, jeans=jeans, bubble=bubble, ferrite=ferrite)
