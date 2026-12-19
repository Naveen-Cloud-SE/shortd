"""nwkit: shared art for "Never Wake the Humans" (dark 2D, AURA-style look in cold teal/white).
Kade (hd2d person + scar + glowing left eye), faceless stone aliens, space, dead Earth, the vault, pods, pod hall,
ships, captions (Cinzel, cold white with teal key words), hook text and end card."""
import math, random
import cairocffi as cairo
import v3kit as K
from v3kit import W, H, sm, lerp
import hd2d

TEAL = (0.35, 0.95, 1.0); ICE = (0.80, 0.97, 1.0); WHITE = (1, 1, 1); RED = (1.0, 0.25, 0.25)
BLUE = (0.30, 0.65, 1.0)
hd2d.PEOPLE["kade"] = dict(skin=(0.80, 0.63, 0.52), hair=(0.20, 0.18, 0.18), shirt=(0.20, 0.22, 0.27), pants=(0.10, 0.11, 0.15),
                           iris=(0.55, 0.78, 0.88), grey=0.0, mustache=False, glasses=False, height=1.05, build=1.0)


# ---------------------------------------------------------------- basics
def grad(c, x0, y0, x1, y1, stops, vertical=True):
    g = cairo.LinearGradient(0, y0, 0, y1) if vertical else cairo.LinearGradient(x0, 0, x1, 0)
    for o, col in stops: g.add_color_stop_rgba(o, *col) if len(col) == 4 else g.add_color_stop_rgb(o, *col)
    c.set_source(g); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()


def grade(c, col, a=1.0):
    c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(*col, a); c.paint(); c.set_operator(cairo.OPERATOR_OVER)


def add_glow(c, x, y, r, col, a):
    c.set_operator(cairo.OPERATOR_ADD); K.glow(c, x, y, r, col, a); c.set_operator(cairo.OPERATOR_OVER)


def stars(c, t, n=160, seed=3, x0=-500, x1=W + 500, y0=-500, y1=H + 500, a=1.0):
    r = random.Random(seed)
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); tw = 0.5 + 0.5 * math.sin(t * r.uniform(1, 3) + i) ** 2
        c.set_source_rgba(0.85, 0.95, 1, a * tw * r.uniform(0.4, 1)); c.arc(x, y, r.uniform(1.0, 3.0), 0, 6.3); c.fill()


def space(c, t, seed=3, neb=True):
    grad(c, -600, -600, W + 600, H + 600, [(0, (0.01, 0.02, 0.05)), (0.55, (0.02, 0.06, 0.10)), (1, (0.01, 0.03, 0.06))])
    if neb:
        add_glow(c, 260, 520, 700, (0.10, 0.35, 0.50), 0.35); add_glow(c, 900, 1300, 650, (0.20, 0.15, 0.45), 0.25)
    stars(c, t, seed=seed)


def fog(c, t, y0, y1, a=0.5, col=ICE, seed=5, n=24):
    r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(-300, W + 300) + t * r.uniform(10, 40)) % (W + 600) - 300; y = r.uniform(y0, y1)
        K.glow(c, x, y, r.uniform(180, 380), col, a * r.uniform(0.15, 0.35))


def particles(c, t, a=0.6, n=70, seed=8, col=ICE, rise=40):
    r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(0, W) + 20 * math.sin(t + i)) % W; y = (r.uniform(0, H) - t * r.uniform(10, rise)) % H
        c.set_source_rgba(*col, a * r.uniform(0.3, 1)); c.arc(x, y, r.uniform(1.5, 4), 0, 6.3); c.fill()


# ---------------------------------------------------------------- earth, vault, ships
def dead_earth(c, x, y, r, t):
    c.save(); c.arc(x, y, r, 0, 6.3); c.clip()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.42, 0.46, 0.50); g.add_color_stop_rgb(1, 0.10, 0.12, 0.15); c.set_source(g); c.paint()
    rr = random.Random(12)
    for i in range(14):  # dead grey continents
        cx = x + rr.uniform(-r, r) + t * 4; cy = y + rr.uniform(-r, r)
        c.set_source_rgba(0.22, 0.24, 0.26, 0.6); c.save(); c.translate(cx, cy); c.scale(rr.uniform(1, 2.2), 1); c.arc(0, 0, rr.uniform(r * 0.08, r * 0.2), 0, 6.3); c.restore(); c.fill()
    c.restore()
    c.set_source_rgba(*TEAL, 0.25); c.set_line_width(6); c.arc(x, y, r + 3, 3.6, 5.8); c.stroke()


def vault(c, x, y, s, t, runes=1.0):
    """Colossal black hexagonal monolith, centre (x,y)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    K.glow(c, 0, 0, 700, TEAL, 0.12 * runes)
    pts = [(-260, -560), (260, -560), (380, 0), (260, 560), (-260, 560), (-380, 0)]
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    g = cairo.LinearGradient(-380, 0, 380, 0); g.add_color_stop_rgb(0, 0.03, 0.04, 0.06); g.add_color_stop_rgb(0.55, 0.10, 0.12, 0.15); g.add_color_stop_rgb(1, 0.02, 0.02, 0.04)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*ICE, 0.35); c.set_line_width(4); c.stroke()
    c.set_source_rgba(0.6, 0.8, 0.9, 0.12); c.move_to(0, -560); c.line_to(0, 560); c.stroke()
    rr = random.Random(4)
    for i in range(40):  # runes
        rx = rr.uniform(-300, 300); ry = rr.uniform(-500, 500)
        if abs(rx) > 330 - abs(ry) * 0.2: continue
        a = runes * (0.4 + 0.6 * math.sin(t * 2 + i) ** 2)
        c.set_source_rgba(*TEAL, a); c.set_line_width(4)
        c.move_to(rx, ry); c.line_to(rx + rr.choice((-14, 14)), ry + 18); c.line_to(rx, ry + 36); c.stroke()
    for fx in range(-240, 260, 60):  # frost on top edge
        c.set_source_rgba(*ICE, 0.5); c.arc(fx, -560 + rr.uniform(-6, 6), rr.uniform(8, 20), 0, 6.3); c.fill()
    c.restore()


def salvage_ship(c, x, y, s, t, engine=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    K.glow(c, -170, 0, 120, (1, 0.55, 0.2), 0.7 * engine * (0.8 + 0.2 * math.sin(t * 30)))
    c.move_to(-150, -45); c.line_to(120, -35); c.line_to(190, 0); c.line_to(120, 35); c.line_to(-150, 45); c.close_path()
    c.set_source_rgb(0.42, 0.30, 0.22); c.fill_preserve(); c.set_source_rgb(0.18, 0.12, 0.08); c.set_line_width(5); c.stroke()
    for i in range(5): c.set_source_rgba(0.25, 0.15, 0.1, 0.8); c.rectangle(-120 + i * 45, -30, 20, 60); c.fill()  # rust plates
    c.set_source_rgb(0.95, 0.75, 0.4); c.arc(130, -8, 9, 0, 6.3); c.fill()
    c.restore()


def warship(c, x, y, s, t, lit=1.0, col=BLUE, seed=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-260, 0); c.line_to(-60, -70); c.line_to(240, -20); c.line_to(300, 0); c.line_to(240, 20); c.line_to(-60, 70); c.close_path()
    c.set_source_rgb(0.05, 0.06, 0.08); c.fill_preserve(); c.set_source_rgba(*col, 0.5 * lit + 0.1); c.set_line_width(4); c.stroke()
    for i in range(6):
        a = lit * (0.6 + 0.4 * math.sin(t * 5 + i + seed))
        if a > 0.02: K.glow(c, -120 + i * 55, 0, 30, col, a); c.set_source_rgba(*col, a); c.arc(-120 + i * 55, 0, 7, 0, 6.3); c.fill()
    if lit > 0.02: K.glow(c, -270, 0, 90, col, 0.6 * lit)
    c.restore()


def black_ship(c, x, y, s, t, eye=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-420, 0); c.line_to(-40, -110); c.line_to(420, -8); c.line_to(420, 8); c.line_to(-40, 110); c.close_path()
    c.set_source_rgb(0.02, 0.02, 0.02); c.fill_preserve(); c.set_source_rgba(0.5, 0.1, 0.1, 0.5); c.set_line_width(3); c.stroke()
    K.glow(c, 120, 0, 160, RED, 0.8 * eye); c.set_source_rgba(1, 0.3, 0.3, eye); c.arc(120, 0, 16, 0, 6.3); c.fill()
    c.restore()


# ---------------------------------------------------------------- pods
def pod(c, x, y, s, t, open_k=0.0, eye_k=0.0, frost=1.0, label="", glow_k=0.5):
    """Upright cryo pod, centre (x,y). Window shows a dark sleeper silhouette; open_k slides the lid up."""
    c.save(); c.translate(x, y); c.scale(s, s)
    K.glow(c, 0, 0, 420, TEAL, 0.18 * glow_k)
    def body():
        c.new_path(); c.move_to(-170, -220); c.curve_to(-170, -400, 170, -400, 170, -220); c.line_to(170, 300); c.curve_to(170, 400, -170, 400, -170, 300); c.close_path()
    body(); g = cairo.LinearGradient(-170, 0, 170, 0); g.add_color_stop_rgb(0, 0.10, 0.13, 0.17); g.add_color_stop_rgb(0.5, 0.30, 0.36, 0.42); g.add_color_stop_rgb(1, 0.08, 0.10, 0.13)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*ICE, 0.5); c.set_line_width(5); c.stroke()
    # window
    wy = -lerp(0, 640, sm(open_k))
    c.save(); c.translate(0, wy)
    c.move_to(-110, -200); c.curve_to(-110, -310, 110, -310, 110, -200); c.line_to(110, 220); c.curve_to(110, 290, -110, 290, -110, 220); c.close_path()
    c.set_source_rgb(0.03, 0.06, 0.09); c.fill_preserve(); c.save(); c.clip()
    c.set_source_rgba(0.10, 0.14, 0.18, 1); c.arc(0, -150, 55, 0, 6.3); c.fill(); c.rectangle(-70, -90, 140, 330); c.fill()  # sleeper
    if eye_k > 0: add_glow(c, 22, -158, 60, ICE, eye_k); c.set_source_rgba(1, 1, 1, eye_k); c.arc(22, -158, 7, 0, 6.3); c.fill()
    rr = random.Random(int(x) + 7)
    for i in range(45):  # frost
        c.set_source_rgba(0.85, 0.95, 1, frost * rr.uniform(0.15, 0.5)); c.arc(rr.uniform(-110, 110), rr.uniform(-300, 280), rr.uniform(10, 40), 0, 6.3); c.fill()
    c.restore()
    c.set_source_rgba(*ICE, 0.6); c.set_line_width(6); c.move_to(-110, -200); c.curve_to(-110, -310, 110, -310, 110, -200); c.line_to(110, 220); c.curve_to(110, 290, -110, 290, -110, 220); c.close_path(); c.stroke()
    c.restore()
    for k, yy in enumerate((330, 345)):
        c.set_source_rgba(*TEAL, 0.5 + 0.5 * math.sin(t * 3 + k)); c.rectangle(-60, yy, 120, 6); c.fill()
    if label:
        c.select_font_face("Cinzel", 0, 1); c.set_font_size(54); e = c.text_extents(label)
        c.move_to(-e[2] / 2 - e[0], 395); c.set_source_rgba(*TEAL, 0.95); c.show_text(label)
    c.restore()


def pod_hall(c, t, vx=540, vy=820, rows=6, sleeper_eye=0.0, lights=1.0):
    """Endless cathedral of pods receding to a vanishing point."""
    grad(c, -400, -400, W + 400, H + 400, [(0, (0.01, 0.02, 0.04)), (0.5, (0.03, 0.07, 0.10)), (1, (0.01, 0.02, 0.03))])
    K.glow(c, vx, vy, 600, TEAL, 0.25 * lights)
    for side in (-1, 1):
        for i in range(rows * 3, 0, -1):
            d = i / (rows * 3); s = lerp(0.95, 0.08, d ** 0.7)
            x = vx + side * lerp(420, 40, d ** 0.7); y = vy + lerp(560, 20, d ** 0.7)
            pod(c, x, y, s, t, frost=1.0, glow_k=0.35 * lights)
            pod(c, x + side * 360 * s, y, s, t, frost=1.0, glow_k=0.25 * lights)
    c.set_source_rgba(0.06, 0.09, 0.12, 1); c.move_to(vx - 30, vy + 40); c.line_to(vx + 30, vy + 40); c.line_to(vx + 600, H + 300); c.line_to(vx - 600, H + 300); c.close_path(); c.fill()
    fog(c, t, vy, H, 0.6)


# ---------------------------------------------------------------- aliens
def alien(c, x, y, s, t, seam=BLUE, rifle=True, light_k=1.0, look=0.0, walk=0.0, scale_h=1.0, back=False, recoil=0.0):
    """Faceless alien in wet black stone armour, feet at (x,y), ~900 px tall at s=1."""
    c.save(); c.translate(x, y); c.scale(s, s * scale_h)
    sw = math.sin(t * 7) * walk
    K.glow(c, 0, -450, 520, seam, 0.10)
    def part(path_fn, shade=0.07):
        path_fn(); g = cairo.LinearGradient(-120, 0, 120, 0)
        g.add_color_stop_rgb(0, shade * 0.5, shade * 0.55, shade * 0.7); g.add_color_stop_rgb(0.4, shade * 2.4, shade * 2.6, shade * 3.0); g.add_color_stop_rgb(1, shade * 0.4, shade * 0.45, shade * 0.55)
        c.set_source(g); c.fill_preserve(); c.set_source_rgba(*seam, 0.55); c.set_line_width(4); c.stroke()
    for side in (-1, 1):  # legs
        dx = side * 50 + side * 25 * sw * (1 if side > 0 else -1)
        part(lambda: (c.new_path(), c.move_to(dx - 34, -430), c.line_to(dx + 34, -430), c.line_to(dx + 22 + 10 * side * sw, 0), c.line_to(dx - 26 + 10 * side * sw, 0), c.close_path()))
    part(lambda: (c.new_path(), c.move_to(-120, -780), c.line_to(120, -780), c.line_to(80, -420), c.line_to(-80, -420), c.close_path()))  # torso
    c.set_source_rgba(*seam, 0.9); c.set_line_width(5); c.move_to(0, -770); c.line_to(0, -440); c.stroke()
    c.move_to(-100, -700); c.line_to(100, -700); c.stroke()
    hx = 14 * look
    part(lambda: (c.new_path(), c.save(), c.translate(hx, -880), c.scale(0.62, 1), c.arc(0, 0, 110, 0, 6.3), c.restore()), 0.09)  # head
    if not back:
        c.set_source_rgba(*seam, 0.95); c.set_line_width(6); c.move_to(hx - 60, -880); c.curve_to(hx - 20, -860, hx + 20, -860, hx + 60, -880); c.stroke()
        add_glow(c, hx, -870, 70, seam, 0.35)
    if rifle:
        ry = -620 + 30 * recoil
        part(lambda: (c.new_path(), c.move_to(-150, ry), c.line_to(-140, ry - 40), c.line_to(170, ry - 30), c.line_to(170, ry + 10), c.close_path()), 0.06)
        c.set_source_rgba(0.06, 0.07, 0.09, 1); c.set_line_width(36); c.set_line_cap(1); c.move_to(-110, -740); c.line_to(-60, ry); c.stroke(); c.move_to(110, -740); c.line_to(120, ry); c.stroke()
        if light_k > 0.01:
            c.set_operator(cairo.OPERATOR_ADD)
            g = cairo.LinearGradient(170, 0, 900, 0); g.add_color_stop_rgba(0, 0.8, 0.95, 1, 0.5 * light_k); g.add_color_stop_rgba(1, 0.8, 0.95, 1, 0)
            c.set_source(g); c.move_to(170, ry - 15); c.line_to(900, ry - 140); c.line_to(900, ry + 110); c.close_path(); c.fill()
            c.set_operator(cairo.OPERATOR_OVER)
            K.glow(c, 172, ry - 10, 50, ICE, light_k); c.set_source_rgba(1, 1, 1, light_k); c.arc(172, ry - 10, 10, 0, 6.3); c.fill()
    c.restore()


# ---------------------------------------------------------------- Kade
def kade(c, x, y, s, t, eye=0.0, emotion="angry", look=0.0, walk=0.0, light=1.0, frost=1.0, arm_out=0.0, arm_l=0.0):
    K.char(c, x, y, s, t, kind="kade", who="kade", emotion=emotion, look=look, walk=walk, light=light, arm_out=arm_out, arm_l=arm_l)
    # high collar of the flight coat
    c.save(); c.translate(x, y); c.scale(s, s * 1.05)
    c.set_source_rgba(0.14, 0.15, 0.19, 1)
    c.move_to(-95, -575); c.line_to(-60, -650); c.line_to(-20, -600); c.close_path(); c.fill()
    c.move_to(95, -575); c.line_to(60, -650); c.line_to(20, -600); c.close_path(); c.fill()
    # scar through his left eyebrow (viewer's right)
    c.set_source_rgba(0.55, 0.30, 0.28, 0.9 * light); c.set_line_width(5); c.move_to(26, -818); c.line_to(52, -768); c.stroke()
    # frost on shoulders
    rr = random.Random(5)
    for i in range(18):
        c.set_source_rgba(0.88, 0.96, 1, frost * rr.uniform(0.4, 0.9)); c.arc(rr.choice((-1, 1)) * rr.uniform(60, 130), -560 + rr.uniform(-15, 15), rr.uniform(4, 10), 0, 6.3); c.fill()
    c.restore()
    if eye > 0:  # left eye glow
        ex, ey = x + 48 * s, y - 768 * s
        add_glow(c, ex, ey, 160 * s * (0.6 + 0.4 * eye), ICE, 0.9 * eye); add_glow(c, ex, ey, 50 * s, WHITE, eye)


# ---------------------------------------------------------------- text
def cinzel(c, s_, x, y, size, a=1.0, fill=WHITE, glow_col=TEAL, glow_a=0.4, font="Cinzel", bold=True):
    c.select_font_face(font, 0, 1 if bold else 0); c.set_font_size(size)
    xb, _, ew, _, _, _ = c.text_extents(s_); tx = x - (ew / 2 + xb)
    if glow_a > 0: add_glow(c, x, y - size * 0.35, size * 1.8, glow_col, glow_a * a * 0.5)
    c.move_to(tx + 4, y + 6); c.text_path(s_); c.set_source_rgba(0, 0, 0, 0.75 * a); c.fill()
    c.move_to(tx, y); c.text_path(s_); c.set_source_rgba(0.01, 0.03, 0.05, a); c.set_line_width(size * 0.10); c.set_line_join(1); c.stroke_preserve()
    c.set_source_rgba(*fill, a); c.fill()


def hook_text(c, t, l1, l2, t1=2.2, y=330):
    if t > t1 + 0.3: return
    a = 1 - sm((t - t1) / 0.3); pop = sm(t / 0.15) if t > 0 else 1
    s = lerp(1.15, 1.0, pop)
    c.save(); c.translate(W / 2, y); c.scale(s, s); c.translate(-W / 2, -y)
    c.set_source_rgba(0, 0, 0, 0.35 * a); c.rectangle(0, y - 130, W, 290); c.fill()
    cinzel(c, l1, W / 2, y, 96, a=a, glow_a=0.3)
    cinzel(c, l2, W / 2, y + 120, 112, a=a, fill=ICE, glow_a=0.9)
    c.restore()


def make_captions(keyw):
    groups = []
    for l in K.L:
        words = l["text"].replace("...", "\u2026 ").split()
        dur = l["end"] - l["start"]; wts = [len(w) + (4 if w[-1] in ".,?!\u2026" else 1) for w in words]; tot = sum(wts); acc = l["start"]; cur = []; c0 = acc
        for w, wt in zip(words, wts):
            if not cur: c0 = acc
            cur.append(w); acc += dur * wt / tot
            if len(cur) == 2 or w[-1] in ".,?!\u2026" or len(w) > 7: groups.append((c0, acc, " ".join(cur), l["speaker"])); cur = []
        if cur: groups.append((c0, acc, " ".join(cur), l["speaker"]))

    def subs(c, t):
        for i, (a0, a1, txt, who) in enumerate(groups):
            nxt = groups[i + 1][0] if i + 1 < len(groups) else a1 + 0.4
            if a0 <= t < min(nxt, a1 + 0.5):
                u = txt.upper().replace("\u2026", "...")
                key = any(w.strip(".,?!\u2026") in keyw for w in u.split())
                pop = sm((t - a0) / 0.10); s = lerp(1.3, 1.0, pop); size = 112 if key else 96
                c.save(); c.translate(W / 2, 1440); c.scale(s, s); c.translate(-W / 2, -1440)
                c.select_font_face("Cinzel", 0, 1); c.set_font_size(size)
                while c.text_extents(u)[2] > 860: size -= 6; c.set_font_size(size)
                col = TEAL if key else (ICE if who == "kade" else WHITE)
                cinzel(c, u, W / 2, 1440, size, a=pop, fill=col, glow_a=0.7 if key else 0.2)
                c.restore()
    return subs


def end_card(c, t, t0, question, part):
    k = sm((t - t0) / 0.35)
    if k <= 0: return
    c.set_source_rgba(0.0, 0.02, 0.04, 0.85 * k); c.paint()
    add_glow(c, W / 2, 820, 700, TEAL, 0.25 * k)
    s = lerp(1.2, 1.0, sm((t - t0) / 0.3))
    c.save(); c.translate(W / 2, 800); c.scale(s, s); c.translate(-W / 2, -800)
    words = question.split(" / ")
    for i, w in enumerate(words): cinzel(c, w, W / 2, 720 + i * 150, 120, a=k, fill=ICE if i else WHITE, glow_a=0.8)
    c.restore()
    k2 = sm((t - t0 - 0.35) / 0.3)
    cinzel(c, part, W / 2, 1180, 64, a=k2, fill=TEAL, glow_a=0.3)
    cinzel(c, "COMMENT YOUR ANSWER", W / 2, 1290, 46, a=k2, glow_a=0)
    cinzel(c, "BEYOND FICTION TV", W / 2, 1500, 44, a=k2 * 0.8, fill=(0.7, 0.8, 0.85), glow_a=0)
