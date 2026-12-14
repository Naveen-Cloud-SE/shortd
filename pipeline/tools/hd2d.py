"""HD 2D kit for Beyond Fiction story Shorts: soft-shaded characters, lighting, vignette, camera moves.
Characters: person(kind="arjun"|"dad"), dad_sleeping(). Story files import this and call run()."""
import math, sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/tools")
from shortkit import *

T_ABS = [0.0]
_A = {"env": None, "tm": None}


def load_audio(folder):
    tm = json.load(open(f"{folder}/timing.json"))
    v, sr = sf.read(f"{folder}/voice.wav", dtype="float32")
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    _A["env"] = np.clip(env / (np.percentile(env, 97) + 1e-6), 0, 1)
    _A["tm"] = tm
    return tm


def mouth(who):
    t = T_ABS[0]
    for ln in _A["tm"]["lines"]:
        if ln["speaker"] == who and ln["start"] <= t < ln["end"]:
            i = int(t * FPS)
            return float(_A["env"][i]) if i < len(_A["env"]) else 0
    return 0.0


def mix(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def lit(col, k):  # lighter
    return mix(col, (1, 1, 1), k)


def dk(col, k):  # darker
    return mix(col, (0, 0, 0), k)


def shaded(c, col, x0, y0, x1, y1, hi=0.18, lo=0.28):
    """Fill current path with a soft light-to-shadow gradient (light from upper left)."""
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *lit(col, hi)); g.add_color_stop_rgb(0.55, *col); g.add_color_stop_rgb(1, *dk(col, lo))
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(*dk(col, 0.55), 0.55); c.set_line_width(4); c.stroke()


def soft_shadow(c, x, y, rx, ry, a=0.35):
    g = cairo.RadialGradient(x, y, 0, x, y, rx)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.save(); c.translate(x, y); c.scale(1, ry / rx); c.translate(-x, -y)
    c.set_source(g); c.arc(x, y, rx, 0, 2 * math.pi); c.fill(); c.restore()


def glow(c, x, y, r, col, a=0.5):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def vignette(c, a=0.6):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    c.set_source(g); c.paint()


def grade(c, col, a):
    """Colour wash over the frame (mood)."""
    c.set_source_rgba(*col, a); c.paint()


def camera(c, zoom=1.0, fx=W / 2, fy=H / 2):
    c.translate(fx, fy); c.scale(zoom, zoom); c.translate(-fx, -fy)


def sky(c, top, bot, h=H):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.rectangle(-200, -200, W + 400, h + 200); c.fill()


def rain(c, t, n=120, a=0.35, wind=0.25):
    c.set_line_width(3)
    for i in range(n):
        x = (i * 97.3 + t * 900 * wind) % (W + 200) - 100
        y = (i * 211.7 + t * 1700) % (H + 200) - 100
        c.set_source_rgba(0.75, 0.82, 0.95, a * (0.5 + 0.5 * (i % 3) / 2))
        c.move_to(x, y); c.line_to(x - 26 * wind, y + 46); c.stroke()


def dust(c, t, n=40, col=(1, 0.9, 0.6), a=0.35):
    for i in range(n):
        x = (i * 173.1 + 20 * math.sin(t * 0.5 + i)) % W
        y = (i * 311.9 - t * 18 * (1 + i % 3)) % H
        c.set_source_rgba(*col, a * (0.4 + 0.6 * ((i * 7) % 10) / 10)); c.arc(x, y, 2 + i % 3, 0, 2 * math.pi); c.fill()


# ---------------- characters ----------------
PEOPLE = {
    "arjun": dict(skin=(0.80, 0.58, 0.42), hair=(0.08, 0.06, 0.07), shirt=(0.16, 0.50, 0.58), pants=(0.16, 0.18, 0.26),
                  iris=(0.30, 0.18, 0.10), grey=0.0, mustache=False, glasses=False, height=1.0, build=1.0),
    "dad": dict(skin=(0.72, 0.50, 0.36), hair=(0.15, 0.13, 0.13), shirt=(0.88, 0.78, 0.58), pants=(0.36, 0.26, 0.20),
                iris=(0.22, 0.14, 0.08), grey=0.55, mustache=True, glasses=True, height=0.97, build=1.12),
    # The Blue Door kids (bright palette)
    "meera": dict(skin=(0.86, 0.64, 0.50), hair=(0.12, 0.07, 0.07), shirt=(0.99, 0.76, 0.18), pants=(0.22, 0.52, 0.86),
                  iris=(0.32, 0.18, 0.10), grey=0.0, mustache=False, glasses=False, height=1.0, build=0.92, style="long"),
    "mom": dict(skin=(0.86, 0.64, 0.50), hair=(0.12, 0.07, 0.07), shirt=(0.74, 0.56, 0.92), pants=(0.55, 0.38, 0.75),
                iris=(0.32, 0.18, 0.10), grey=0.0, mustache=False, glasses=False, height=1.1, build=0.95, style="long"),
    "kaal": dict(skin=(0.74, 0.52, 0.38), hair=(0.86, 0.86, 0.88), shirt=(0.58, 0.36, 0.22), pants=(0.30, 0.25, 0.22),
                 iris=(0.20, 0.14, 0.10), grey=0.0, mustache=True, glasses=True, height=0.95, build=1.06, mcol=(0.88, 0.88, 0.9)),
    "tara": dict(skin=(0.88, 0.68, 0.55), hair=(0.20, 0.10, 0.08), shirt=(0.55, 0.80, 1.0), pants=(0.95, 0.60, 0.70),
                 iris=(0.30, 0.18, 0.10), grey=0.0, mustache=False, glasses=False, height=0.9, build=0.9, style="long"),
    "teacher": dict(skin=(0.80, 0.58, 0.44), hair=(0.25, 0.15, 0.12), shirt=(0.30, 0.70, 0.60), pants=(0.25, 0.40, 0.55),
                    iris=(0.25, 0.15, 0.10), grey=0.3, mustache=False, glasses=True, height=1.05, build=1.0, style="long"),
    "villager": dict(skin=(0.70, 0.50, 0.36), hair=(0.10, 0.08, 0.08), shirt=(0.95, 0.60, 0.25), pants=(0.30, 0.30, 0.40),
                     iris=(0.25, 0.15, 0.10), grey=0.0, mustache=True, glasses=False, height=1.02, build=1.05),
    # Sid: our narrator as a character (24-25, stylish quiff, light stubble). Update from Naveen's photos when they arrive.
    "sid": dict(skin=(0.97, 0.80, 0.68), hair=(0.08, 0.06, 0.06), shirt=(0.16, 0.25, 0.55), pants=(0.22, 0.30, 0.48),
                iris=(0.24, 0.14, 0.08), grey=0.0, mustache=False, mcol=(0.12, 0.09, 0.08), glasses=False, height=1.08, build=1.02,
                style="quiff", beard=False),
    "sid_sleepy": dict(skin=(0.97, 0.80, 0.68), hair=(0.08, 0.06, 0.06), shirt=(0.62, 0.78, 0.98), pants=(0.62, 0.78, 0.98),
                       iris=(0.24, 0.14, 0.08), grey=0.0, mustache=False, mcol=(0.12, 0.09, 0.08), glasses=False, height=1.08, build=1.02,
                       style="messy", beard=False),
    "stranger": dict(skin=(0.80, 0.74, 0.78), hair=(0.10, 0.08, 0.14), shirt=(0.24, 0.20, 0.34), pants=(0.18, 0.15, 0.26),
                     iris=(0.45, 0.25, 0.60), grey=0.0, mustache=False, glasses=False, height=1.18, build=1.0),
    "oldman": dict(skin=(0.80, 0.60, 0.46), hair=(0.92, 0.92, 0.94), shirt=(0.96, 0.93, 0.84), pants=(0.86, 0.83, 0.76),
                   iris=(0.25, 0.16, 0.10), grey=0.0, mustache=True, mcol=(0.94, 0.94, 0.96), glasses=True, height=0.95, build=1.05),
    "riya": dict(skin=(0.88, 0.68, 0.54), hair=(0.10, 0.06, 0.06), shirt=(0.62, 0.42, 0.92), pants=(0.20, 0.62, 0.62),
                 iris=(0.30, 0.18, 0.10), grey=0.0, mustache=False, glasses=False, height=0.98, build=0.92, style="long"),
    "headmaster": dict(skin=(0.82, 0.62, 0.48), hair=(0.55, 0.55, 0.58), shirt=(0.50, 0.52, 0.58), pants=(0.30, 0.31, 0.36),
                       iris=(0.22, 0.14, 0.08), grey=0.6, mustache=True, mcol=(0.6, 0.6, 0.62), glasses=True, height=1.04, build=1.08),
    "kabir": dict(skin=(0.78, 0.55, 0.40), hair=(0.07, 0.05, 0.06), shirt=(0.95, 0.30, 0.30), pants=(0.20, 0.30, 0.45),
                  iris=(0.28, 0.16, 0.08), grey=0.0, mustache=False, glasses=False, height=0.96, build=1.0, style="messy"),
}


def person(c, x, y, s=1.0, kind="arjun", t=None, emotion="neutral", talk=0.0, blink_seed=0.0, tears=0.0,
           backpack=False, walk=0.0, look=0.0, arm_out=0.0, light=1.0, arm_l=0.0, sweat=0.0):
    """A standing character, feet at (x,y). emotion: neutral, angry, sad, shock, smile, cry.
    look: -1 left .. 1 right (pupils + slight head turn). light: 0..1 brightness of the key light."""
    if t is None: t = T_ABS[0]
    P = PEOPLE[kind]
    skin, hair, shirt, pants = P["skin"], P["hair"], P["shirt"], P["pants"]
    if light < 1:
        skin, shirt, pants, hair = (dk(col, 0.55 * (1 - light)) for col in (skin, shirt, pants, hair))
    b = P["build"]
    c.save(); c.translate(x, y); c.scale(s * b, s * P["height"]); c.scale(1 / b, 1)
    soft_shadow(c, 0, 0, 150 * b, 28, 0.4)
    sw = math.sin(t * 6.5) * walk
    breathe = 4 * math.sin(t * 1.8)
    style = P.get("style", "")
    if style == "long":  # long hair falls behind the shoulders
        c.save(); c.translate(6 * look, -650 + breathe)
        c.new_path(); rrect(c, -128, -200, 256, 330, 90)
        g = cairo.LinearGradient(0, -200, 0, 130); g.add_color_stop_rgb(0, *lit(hair, 0.15)); g.add_color_stop_rgb(1, *hair)
        c.set_source(g); c.fill(); c.restore()
    # legs
    for side, ph in ((-1, 1), (1, -1)):
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(46)
        lx = side * 32 * b
        g = cairo.LinearGradient(lx - 25, 0, lx + 25, 0)
        g.add_color_stop_rgb(0, *lit(pants, 0.12)); g.add_color_stop_rgb(1, *dk(pants, 0.25))
        c.set_source(g); c.move_to(lx, -300); c.line_to(lx + ph * 46 * sw, -30); c.stroke()
        c.set_source_rgb(*dk(pants, 0.6)); rrect(c, lx + ph * 46 * sw - 38, -42, 80, 40, 18); c.fill()
    # torso
    c.save(); c.translate(0, breathe * 0.5)
    tw = 118 * b
    c.new_path(); rrect(c, -tw, -590, 2 * tw, 320, 70)
    shaded(c, shirt, -tw, -590, tw, -270)
    if kind == "dad":  # kurta placket + buttons
        c.set_source_rgba(*dk(shirt, 0.2), 0.8); c.set_line_width(5); c.move_to(0, -585); c.line_to(0, -470); c.stroke()
        for by in (-560, -525, -490):
            c.set_source_rgb(*dk(shirt, 0.45)); c.arc(0, by, 6, 0, 2 * math.pi); c.fill()
    else:  # hoodie strings + pocket
        c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(5)
        c.move_to(-22, -575); c.line_to(-26, -505); c.stroke(); c.move_to(22, -575); c.line_to(26, -505); c.stroke()
        c.set_source_rgba(0, 0, 0, 0.12); rrect(c, -70, -400, 140, 60, 22); c.fill()
    if backpack:
        c.set_source_rgb(*dk((0.75, 0.25, 0.2), 0.1)); c.set_line_width(14)
        c.move_to(-tw + 25, -585); c.line_to(-tw + 35, -380); c.stroke(); c.move_to(tw - 25, -585); c.line_to(tw - 35, -380); c.stroke()
    # arms
    for side in (-1, 1):
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(40)
        sx = side * (tw - 12)
        out = arm_out if side == 1 else arm_l
        hx, hy = sx + side * (24 + 60 * out) - side * 30 * sw, -330 - 200 * out
        g = cairo.LinearGradient(sx - 20, 0, sx + 20, 0)
        g.add_color_stop_rgb(0, *lit(shirt, 0.1)); g.add_color_stop_rgb(1, *dk(shirt, 0.25))
        c.set_source(g); c.move_to(sx, -560); c.line_to(hx, hy); c.stroke()
        c.new_path(); c.arc(hx, hy + 8, 22, 0, 2 * math.pi); shaded(c, skin, hx - 22, hy - 14, hx + 22, hy + 30, 0.1, 0.2)
    c.restore()
    # neck + head
    c.save(); c.translate(6 * look, -650 + breathe)
    c.new_path(); rrect(c, -32, -20, 64, 70, 20); c.set_source_rgb(*dk(skin, 0.18)); c.fill()
    hy = -95
    # back hair
    c.set_source_rgb(*hair); c.arc(0, hy - 10, 118, math.pi * 0.95, math.pi * 2.05); c.fill()
    # ears
    for side in (-1, 1):
        c.new_path(); c.save(); c.translate(side * 108, hy + 8); c.scale(0.6, 1); c.arc(0, 0, 26, 0, 2 * math.pi); c.restore()
        shaded(c, skin, side * 108 - 20, hy - 18, side * 108 + 20, hy + 30, 0.05, 0.2)
    # face
    c.new_path(); c.save(); c.translate(0, hy); c.scale(1, 1.08); c.arc(0, 0, 108, 0, 2 * math.pi); c.restore()
    g = cairo.RadialGradient(-30, hy - 40, 10, 0, hy, 125)
    g.add_color_stop_rgb(0, *lit(skin, 0.18)); g.add_color_stop_rgb(0.7, *skin); g.add_color_stop_rgb(1, *dk(skin, 0.22))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*dk(skin, 0.5), 0.5); c.set_line_width(4); c.stroke()
    if P.get("beard"):  # light stubble along the jaw
        c.save(); c.translate(0, hy); c.scale(1, 1.08)
        c.new_path(); c.arc(0, 0, 108, 0.06 * math.pi, 0.94 * math.pi); c.arc_negative(0, -12, 92, 0.9 * math.pi, 0.1 * math.pi); c.close_path()
        c.restore(); c.set_source_rgba(*hair, 0.24); c.fill()
    # front hair
    c.new_path()
    if style == "long":  # centre parting, soft side curtains
        c.move_to(-116, hy + 20)
        c.curve_to(-128, hy - 100, -40, hy - 150, 0, hy - 128)
        c.curve_to(40, hy - 150, 128, hy - 100, 116, hy + 20)
        c.curve_to(105, hy - 40, 60, hy - 95, 8, hy - 105)
        c.line_to(-8, hy - 105)
        c.curve_to(-60, hy - 95, -105, hy - 40, -116, hy + 20)
    elif style == "messy":  # rounded tufts
        c.move_to(-114, hy + 0)
        for i, (dx, dy) in enumerate(((-120, hy - 95), (-80, hy - 150), (-20, hy - 165), (40, hy - 160), (95, hy - 130), (122, hy - 60))):
            c.curve_to(dx - 30, dy + 10, dx - 10, dy - 25, dx + 10, dy - 5)
        c.curve_to(118, hy - 30, 110, hy - 10, 114, hy + 0)
        c.curve_to(90, hy - 70, 30, hy - 80, 0, hy - 72); c.curve_to(-40, hy - 82, -95, hy - 60, -114, hy + 0)
    elif style == "quiff":  # volume swept up and to the side
        c.move_to(-114, hy + 5)
        c.curve_to(-130, hy - 110, -70, hy - 185, 30, hy - 178)
        c.curve_to(110, hy - 172, 140, hy - 110, 118, hy - 25)
        c.curve_to(104, hy - 62, 82, hy - 88, 50, hy - 90)
        c.curve_to(10, hy - 96, -50, hy - 88, -80, hy - 70)
        c.curve_to(-100, hy - 52, -108, hy - 22, -114, hy + 5)
    elif kind == "arjun":  # swept fringe
        c.move_to(-114, hy + 5)
        c.curve_to(-125, hy - 90, -60, hy - 150, 20, hy - 140)
        c.curve_to(95, hy - 132, 130, hy - 80, 118, hy - 20)
        c.curve_to(100, hy - 55, 70, hy - 70, 40, hy - 62)
        c.curve_to(10, hy - 95, -40, hy - 90, -70, hy - 70)
        c.curve_to(-95, hy - 50, -105, hy - 20, -114, hy + 5)
    else:
        c.move_to(-112, hy - 5); c.curve_to(-110, hy - 125, 110, hy - 130, 112, hy - 5)
        c.curve_to(95, hy - 70, 40, hy - 92, 0, hy - 90); c.curve_to(-40, hy - 92, -95, hy - 70, -112, hy - 5)
    g = cairo.LinearGradient(0, hy - 130, 0, hy - 10)
    g.add_color_stop_rgb(0, *lit(hair, 0.25)); g.add_color_stop_rgb(1, *hair)
    c.set_source(g); c.fill()
    if style == "long":  # flower clip
        for a in range(5):
            ang = a * 2 * math.pi / 5
            c.set_source_rgb(1.0, 0.45, 0.6); c.arc(78 + 14 * math.cos(ang), hy - 92 + 14 * math.sin(ang), 11, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.9, 0.3); c.arc(78, hy - 92, 8, 0, 2 * math.pi); c.fill()
    if style == "quiff":  # shine streaks follow the quiff
        c.set_source_rgba(1, 1, 1, 0.16); c.set_line_width(6)
        for dx in (-50, -10, 30):
            c.move_to(dx - 40, hy - 95); c.curve_to(dx - 20, hy - 150, dx + 30, hy - 168, dx + 70, hy - 150); c.stroke()
    elif kind == "arjun" or style:  # hair strands
        c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(5)
        for dx in (-40, 0, 40):
            c.move_to(dx - 30, hy - 120); c.curve_to(dx, hy - 115, dx + 30, hy - 95, dx + 50, hy - 70); c.stroke()
    if P["grey"] > 0:  # grey temples
        c.set_source_rgba(0.78, 0.78, 0.80, P["grey"])
        for side in (-1, 1):
            c.new_path(); c.move_to(side * 112, hy - 5); c.curve_to(side * 115, hy - 50, side * 100, hy - 75, side * 85, hy - 80)
            c.line_to(side * 96, hy - 20); c.close_path(); c.fill()
    # eyes
    blink = 1.0 if (t + blink_seed) % 3.3 > 0.13 else 0.08
    if emotion == "sleep": blink = 0.06
    er = 24 + (10 if emotion == "shock" else 0)
    ey = hy + 10
    for side in (-1, 1):
        ex = side * 40
        c.save(); c.translate(ex, ey); c.scale(1, blink)
        c.set_source_rgb(1, 1, 1); c.save(); c.scale(1.1, 1); c.arc(0, 0, er, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*P["iris"]); c.arc(8 * look, 2, er * 0.6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.03, 0.02, 0.02); c.arc(8 * look, 2, er * 0.32, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(8 * look + 6, -5, 6, 0, 2 * math.pi); c.fill()
        c.restore()
        if style == "long" and blink > 0.5:  # lashes
            c.set_source_rgb(0.08, 0.05, 0.05); c.set_line_width(5)
            c.move_to(ex + side * 22, ey - er + 4); c.line_to(ex + side * 34, ey - er - 6); c.stroke()
        if blink < 0.5:
            c.set_source_rgb(*dk(skin, 0.5)); c.set_line_width(5); c.move_to(ex - 26, ey); c.curve_to(ex - 10, ey + 8, ex + 10, ey + 8, ex + 26, ey); c.stroke()
        # brows
        by = ey - er - 16
        inner = {"angry": 14, "sad": -14, "cry": -16, "shock": -10, "smile": -2}.get(emotion, 0)
        c.set_source_rgb(*dk(hair, 0.1) if P["grey"] == 0 else (0.45, 0.43, 0.42)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(ex + side * 26, by - (6 if emotion == "shock" else 0)); c.line_to(ex - side * 22, by + inner)
        c.stroke()
    if P["glasses"]:
        c.set_source_rgba(0.12, 0.1, 0.1, 0.9); c.set_line_width(6)
        for side in (-1, 1):
            rrect(c, side * 40 - 34, ey - 26, 68, 50, 16); c.stroke()
        c.move_to(-6, ey - 4); c.line_to(6, ey - 4); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.18); c.move_to(-68, ey - 18); c.line_to(-50, ey - 22); c.line_to(-62, ey + 16); c.close_path(); c.fill()
    # nose
    c.set_source_rgba(*dk(skin, 0.3), 0.7); c.set_line_width(5); c.move_to(-4, ey + 18); c.curve_to(-10, ey + 40, 6, ey + 48, 10, ey + 42); c.stroke()
    # cheeks
    c.set_source_rgba(0.95, 0.45, 0.4, 0.22); c.arc(-66, ey + 42, 18, 0, 2 * math.pi); c.fill(); c.arc(66, ey + 42, 18, 0, 2 * math.pi); c.fill()
    # mustache
    my = ey + 66
    if P["mustache"]:
        c.set_source_rgb(*P.get("mcol", (0.25, 0.22, 0.22)))
        if P.get("beard"):  # thin, neat moustache
            c.move_to(-36, my + 2); c.curve_to(-20, my - 10, -4, my - 8, 0, my - 3); c.curve_to(4, my - 8, 20, my - 10, 36, my + 2)
            c.curve_to(20, my - 2, 6, my + 0, 0, my - 1); c.curve_to(-6, my + 0, -20, my - 2, -36, my + 2); c.fill()
        else:
            c.move_to(-46, my + 4); c.curve_to(-30, my - 16, -6, my - 12, 0, my - 4); c.curve_to(6, my - 12, 30, my - 16, 46, my + 4)
            c.curve_to(26, my - 2, 8, my + 2, 0, my); c.curve_to(-8, my + 2, -26, my - 2, -46, my + 4); c.fill()
    # mouth
    mo = talk
    mouth_y = my + (10 if P["mustache"] else 0)
    c.set_source_rgb(0.42, 0.1, 0.12)
    if mo > 0.12 or emotion == "shock":
        mo = max(mo, 0.5 if emotion == "shock" else 0)
        c.save(); c.translate(0, mouth_y + 4); c.scale(1, 0.2 + 0.9 * mo); c.arc(0, 0, 20 + 4 * mo, 0, 2 * math.pi); c.restore(); c.fill()
    else:
        c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if emotion in ("smile",):
            c.arc(0, mouth_y - 14, 28, 0.2 * math.pi, 0.8 * math.pi)
        elif emotion in ("sad", "cry", "angry"):
            c.arc(0, mouth_y + 22, 22, 1.2 * math.pi, 1.8 * math.pi)
        else:
            c.move_to(-16, mouth_y + 2); c.line_to(16, mouth_y + 2)
        c.stroke()
    if sweat > 0:  # comic sweat drop
        c.set_source_rgba(0.55, 0.82, 1, sweat)
        sx_, sy_ = 112, hy - 60 + 10 * math.sin(t * 3)
        c.move_to(sx_, sy_ - 26); c.curve_to(sx_ + 16, sy_, sx_ + 14, sy_ + 18, sx_, sy_ + 18); c.curve_to(sx_ - 14, sy_ + 18, sx_ - 16, sy_, sx_, sy_ - 26); c.fill()
    # tears
    if tears > 0:
        for side in (-1, 1):
            k = (t * 0.7 + (0.5 if side > 0 else 0)) % 1.0
            tx, ty = side * 48, ey + 26 + 120 * k
            c.set_source_rgba(0.6, 0.85, 1, tears * (1 - k))
            c.move_to(tx, ty - 14); c.curve_to(tx + 10, ty, tx + 8, ty + 12, tx, ty + 12); c.curve_to(tx - 8, ty + 12, tx - 10, ty, tx, ty - 14); c.fill()
        c.set_source_rgba(0.6, 0.85, 1, 0.5 * tears); c.set_line_width(5)
        c.move_to(-48, ey + 24); c.line_to(-50, ey + 90); c.stroke(); c.move_to(48, ey + 24); c.line_to(50, ey + 90); c.stroke()
    c.restore()
    c.restore()


def dad_sleeping(c, x, y, s, t):
    """Dad lying on his side on the floor under an old blanket, head on a folded cloth."""
    P = PEOPLE["dad"]
    c.save(); c.translate(x, y); c.scale(s, s)
    soft_shadow(c, 0, 40, 420, 40, 0.45)
    # pillow (folded cloth)
    c.new_path(); rrect(c, -460, -70, 200, 90, 30); shaded(c, (0.55, 0.5, 0.62), -460, -70, -260, 20)
    # blanket body
    br = 4 * math.sin(t * 1.4)
    c.new_path(); c.move_to(-300, 30)
    c.curve_to(-280, -150 - br, 300, -170 - br, 420, 20); c.line_to(420, 40); c.line_to(-300, 40); c.close_path()
    shaded(c, (0.62, 0.22, 0.20), -300, -170, 420, 40, 0.15, 0.35)
    c.set_source_rgba(0.95, 0.8, 0.4, 0.5); c.set_line_width(6)  # blanket stripes
    for k in range(5):
        xx = -200 + k * 120
        c.move_to(xx, -110 + abs(k - 2) * 12 - br); c.line_to(xx + 30, 35); c.stroke()
    c.set_source_rgba(0.3, 0.25, 0.25, 0.7)  # patch
    rrect(c, 80, -95, 70, 55, 8); c.fill()
    # head
    hx, hy = -330, -95
    c.new_path(); c.arc(hx, hy, 82, 0, 2 * math.pi)
    g = cairo.RadialGradient(hx - 20, hy - 30, 10, hx, hy, 90)
    g.add_color_stop_rgb(0, *lit(P["skin"], 0.15)); g.add_color_stop_rgb(1, *dk(P["skin"], 0.2))
    c.set_source(g); c.fill()
    c.set_source_rgb(*P["hair"]); c.arc(hx, hy, 84, math.pi * 0.95, math.pi * 1.75); c.line_to(hx, hy); c.close_path(); c.fill()
    c.set_source_rgba(0.78, 0.78, 0.8, 0.6); c.arc(hx, hy, 84, math.pi * 1.55, math.pi * 1.75); c.line_to(hx, hy); c.close_path(); c.fill()
    c.set_source_rgb(*dk(P["skin"], 0.5)); c.set_line_width(5)  # closed eye
    c.move_to(hx + 10, hy - 6); c.curve_to(hx + 22, hy + 2, hx + 38, hy + 2, hx + 48, hy - 6); c.stroke()
    c.set_source_rgb(0.25, 0.22, 0.22)  # mustache
    c.move_to(hx + 30, hy + 38); c.curve_to(hx + 45, hy + 26, hx + 65, hy + 28, hx + 72, hy + 40); c.curve_to(hx + 58, hy + 36, hx + 44, hy + 40, hx + 30, hy + 38); c.fill()
    # glasses folded beside him
    c.set_source_rgba(0.1, 0.1, 0.1, 0.9); c.set_line_width(5)
    rrect(c, -230, 0, 46, 32, 10); c.stroke(); rrect(c, -178, 0, 46, 32, 10); c.stroke()
    # zzz
    for i in range(3):
        k = (t * 0.4 + i / 3) % 1
        text(c, "z", hx + 90 + 60 * k, hy - 80 - 160 * k, 40 + 30 * k, (0.9, 0.9, 1), 0.7 * (1 - k))
    c.restore()


def end_question(c, p, t, q, sub="Comment your answer below"):
    k = seg(p, 0.35, 0.55)
    c.set_source_rgba(0, 0, 0, 0.55 * k); c.rectangle(0, 0, W, H); c.fill()
    size = 96
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    while size > 50:
        c.set_font_size(size)
        if c.text_extents(q)[2] <= W - 100: break
        size -= 4
    text(c, q, W / 2, 760, size, ACCENT, k, stroke=14)
    text(c, sub, W / 2, 880, 46, WHITE, k)
    k2 = seg(p, 0.6, 0.75)
    rrect(c, W / 2 - 230, 1020, 460, 100, 50); c.set_source_rgba(*RED, k2); c.fill()
    text(c, "FOLLOW  +", W / 2, 1070, 50, WHITE, k2)


def run(folder, raw, mood="sad", **fin):
    tm = load_audio(folder)
    starts = [ln["start"] for ln in tm["lines"]]

    def wrap(fn, idx):
        def f(c, p, t, d):
            a = 0 if idx == 0 else starts[idx] - 0.15
            T_ABS[0] = a + t
            fn(c, p, t, d)
        return f
    scenes = {ln["scene"]: wrap(raw[ln["scene"]], i) for i, ln in enumerate(tm["lines"])}
    if sys.argv[2] == "snap":
        snapshot(folder, scenes, [float(x) for x in sys.argv[3:]], f"{folder}/snap")
    else:
        tmp, total = render(folder, scenes)
        print(finish(folder, tmp, total, mood=mood, pops=False, **fin))

PEOPLE["stark"] = PEOPLE["kabir"]
