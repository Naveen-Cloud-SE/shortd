"""The Off Switch, Ep 1 (v3 style). Everyone on Earth wakes up with a superpower, except Meera."""
import sys, math, random
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
import hd2d
from v3kit import W, H, CYAN, RED, GOLD, sm, lerp, cam, shake, vignette, tint, glow, ftext
import cairocffi as cairo

K.init("/home/claude/offswitch/ep01")
T = K.T
FIRE = (1.0, 0.50, 0.12); PURPLE = (0.72, 0.45, 1.0)
hd2d.PEOPLE["meera_os"] = dict(hd2d.PEOPLE["meera"], shirt=(0.20, 0.72, 0.70), pants=(0.18, 0.20, 0.36))
hd2d.PEOPLE["arjun_kid"] = dict(hd2d.PEOPLE["arjun"], shirt=(0.98, 0.52, 0.16), height=0.82, build=0.9)
hd2d.PEOPLE["hunter"] = dict(hd2d.PEOPLE["stark"], shirt=(0.10, 0.09, 0.13), pants=(0.08, 0.08, 0.10), height=1.05)
hd2d.PEOPLE["flyer"] = dict(hd2d.PEOPLE["tara"], shirt=(0.95, 0.35, 0.60))


def meera(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="meera_os", who="meera", **kw)
def arjun(c, x, y, s, t, **kw): K.char(c, x, y, s, t, kind="arjun_kid", who="arjun", **kw)


def street(c, t, lamps=1.0, windows=1.0, out_from=None, sky_dim=0.0):
    """Night city street: purple sky, skyline, road, street lamps. lamps/windows 0..1; out_from=(x, k) switches lamps off outward."""
    K.night_sky(c, t, moon=True, h=1300)
    rng = random.Random(4)
    for i in range(12):
        x = -150 + i * 115; h = 300 + rng.random() * 380
        c.set_source_rgb(*[(0.30, 0.16, 0.45), (0.22, 0.13, 0.40), (0.38, 0.18, 0.46)][i % 3]); c.rectangle(x, 1300 - h, 105, h); c.fill()
        for r in range(int(h // 55)):
            for k in range(2):
                on = ((i * 7 + r * 3 + k) % 4 != 0) * windows
                c.set_source_rgba(1, 0.82, 0.42, 0.12 + 0.75 * on); c.rectangle(x + 18 + k * 40, 1300 - h + 22 + r * 55, 24, 28); c.fill()
    c.set_source_rgb(0.16, 0.12, 0.24); c.rectangle(-600, 1300, W + 1200, 900); c.fill()      # road
    c.set_source_rgb(0.24, 0.18, 0.32); c.rectangle(-600, 1300, W + 1200, 90); c.fill()       # pavement
    for i in range(-2, 8):
        c.set_source_rgba(1, 0.9, 0.5, 0.55); c.rectangle(i * 220 + 40, 1620, 120, 16); c.fill()
    for i, lx in enumerate((60, 380, 700, 1020)):
        on = lamps
        if out_from is not None: on = 0.0 if abs(lx - out_from[0]) < out_from[1] * 1400 else lamps
        c.set_source_rgb(0.12, 0.10, 0.16); c.rectangle(lx - 8, 900, 16, 410); c.fill(); c.rectangle(lx - 8, 900, 70, 14); c.fill()
        c.set_source_rgba(1, 0.86, 0.5, 0.25 + 0.75 * on); c.arc(lx + 58, 922, 18, 0, 7); c.fill()
        if on > 0: glow(c, lx + 58, 940, 200, (1, 0.8, 0.45), 0.35 * on)
    if sky_dim: tint(c, (0.02, 0.01, 0.06), sky_dim)


def fire_hand(c, x, y, t, k=1.0, s=1.0):
    if k <= 0: return
    glow(c, x, y - 20 * s, 150 * s, FIRE, 0.6 * k)
    for j in range(7):
        a = t * 9 + j * 1.3; r = (40 + 25 * math.sin(a)) * s
        c.set_source_rgba(1, 0.45 + 0.3 * (j % 2), 0.1, 0.7 * k)
        c.move_to(x - r * 0.5, y); c.curve_to(x - r * 0.4, y - r, x + 10 * math.sin(a) * s, y - r * 1.8, x + 6 * math.sin(a * 1.3) * s, y - r * 2.2)
        c.curve_to(x + r * 0.2, y - r, x + r * 0.5, y - r * 0.5, x + r * 0.5, y); c.close_path(); c.fill()


def smoke(c, x, y, t, k):
    for j in range(6):
        kk = (k + j * 0.12) % 1
        c.set_source_rgba(0.75, 0.72, 0.8, 0.45 * (1 - kk)); c.arc(x + 25 * math.sin(j * 2 + kk * 3), y - 260 * kk, 26 + 40 * kk, 0, 7); c.fill()


def flyer(c, x, y, s, t, kind="flyer", col=CYAN, rot=-0.5, trail=1.0, falling=0.0):
    """A small flying person with a light trail."""
    for j in range(10):
        glow(c, x + j * 26 * s * math.cos(rot + 3.1), y + j * 26 * s * math.sin(rot + 3.1) + j * 4, 40 * s, col, 0.25 * trail * (1 - j / 10))
    c.save(); c.translate(x, y); c.rotate(rot + falling * 1.6); c.translate(-x, -y)
    K.char(c, x, y + 420 * s, s, t, kind=kind, who="x", emotion="shock" if falling else "smile", arm_out=1.0, arm_l=1.0)
    c.restore()


def ripple(c, x, y, age, col=(0.85, 0.95, 1.0)):
    for i in range(3):
        a = age - i * 0.18
        if a <= 0: continue
        r = 140 + a * 1400; al = max(0, 0.7 * (1 - a * 1.1))
        c.set_source_rgba(*col, al); c.set_line_width(10 - i * 2); c.arc(x, y, r, 0, 7); c.stroke()


# ---------------- shots
def shot_hook(c, t, p):
    # frame 1: a sky full of flying, burning people over the city; Meera alone in the street, looking up
    c.save(); cam(c, lerp(1.25, 1.05, sm(p)), 540, lerp(820, 960, sm(p)))
    street(c, t)
    for i, (x0, y0, col, kd) in enumerate(((120, 420, CYAN, "flyer"), (760, 280, FIRE, "stark"), (420, 640, PURPLE, "tara"), (980, 560, CYAN, "kabir"))):
        x = x0 + 260 * (t + i * 0.3) % 1400 - 200
        flyer(c, x, y0 + 30 * math.sin(t * 2 + i), 0.33, t + i, kind=kd, col=col, rot=-0.35 - 0.1 * i)
    fire_hand(c, 860, 1250, t, 1.0, 1.1)
    meera(c, 540, 1880, 1.0, t + 0.9, emotion="shock", look=-0.3)
    c.restore(); vignette(c, 0.45)


def shot_powers(c, t, p):
    # three fast panels: fire, flight, mind reading (a new picture every ~0.8 s)
    k = min(2, int(p * 3)); lp = p * 3 - k
    c.save()
    if k == 0:
        cam(c, lerp(1.6, 1.4, lp), 540, 1100); street(c, t)
        arjun(c, 540, 1800, 1.0, t, emotion="smile", arm_out=1.0, arm_l=1.0)
        fire_hand(c, *K.hand_r(540, 1800, 1.0, 1.0), t, 1.0, 1.0); fire_hand(c, 540 - 160, 1800 - 534, t, 1.0, 1.0)
    elif k == 1:
        cam(c, 1.0, 540, lerp(1000, 900, lp)); street(c, t)
        flyer(c, lerp(200, 880, lp), lerp(900, 520, lp), 0.85, t, kind="flyer", col=CYAN, rot=-0.6)
    else:
        cam(c, lerp(1.5, 1.35, lp), 540, 1050); street(c, t)
        K.char(c, 540, 1800, 1.0, t, kind="oldman", who="x", emotion="smile")
        for i in range(4):
            r = 120 + ((t * 1.2 + i * 0.25) % 1) * 380
            c.set_source_rgba(*PURPLE, 0.8 * (1 - ((t * 1.2 + i * 0.25) % 1))); c.set_line_width(9); c.arc(540, 1800 - 830, r, 0, 7); c.stroke()
    c.restore(); vignette(c, 0.4)
    if lp < 0.12: K.flash(c, t, t, a=0.0)


def shot_why(c, t, p):
    # close on Meera, staring at her empty hands; everyone else glows behind her
    c.save(); cam(c, lerp(1.55, 1.75, sm(p)), 540, 1150)
    street(c, t)
    flyer(c, 200 + 300 * t % 900, 600, 0.3, t, col=CYAN)
    meera(c, 540, 1880, 1.0, t, emotion="sad", look=0.0, arm_out=0.4)
    c.restore(); vignette(c, 0.55)


def shot_touch(c, t, p):
    # two-shot: little brother showing off fire; she grabs his hand
    c.save(); cam(c, lerp(1.15, 1.3, sm(p)), 560, 1150)
    street(c, t)
    meera(c, 360, 1880, 0.95, t, emotion="neutral", look=0.7, arm_out=sm(p * 2))
    arjun(c, 760, 1880, 0.95, t, emotion="smile", look=-0.6, arm_out=1.0)
    fire_hand(c, *K.hand_r(760, 1880, 0.95, 1.0), t, 1.0, 1.0)
    fire_hand(c, 760 - 150, 1880 - 520 * 0.95, t, 1.0 - sm((p - 0.7) * 4), 0.9)
    c.restore(); vignette(c, 0.4)


def shot_gone(c, t, p):
    # hard cut: his fire snuffs out to smoke; he panics
    c.save(); shake(c, t, T("gone")["start"], 12); cam(c, lerp(1.5, 1.6, sm(p)), 700, 1200)
    street(c, t)
    arjun(c, 700, 1880, 1.0, t, emotion="shock", look=-0.3, arm_out=1.0, sweat=0.8)
    hx, hy = K.hand_r(700, 1880, 1.0, 1.0)
    fire_hand(c, hx, hy, t, 1 - sm(p * 6), 1.0); smoke(c, hx, hy, t, (p * 1.5) % 1)
    c.restore(); vignette(c, 0.5)


def shot_lights(c, t, p):
    # a white ripple spreads from Meera; a flyer overhead drops out of the sky
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 1000)
    street(c, t, out_from=(540, sm(p)))
    flyer(c, 760, lerp(420, 1100, sm((p - 0.25) * 1.6)), 0.4, t, kind="stark", col=FIRE, falling=sm((p - 0.25) * 2), trail=1 - sm((p - 0.2) * 3))
    meera(c, 540, 1880, 0.95, t, emotion="shock", look=0.3)
    ripple(c, 540, 1500, p * 1.1)
    c.restore(); vignette(c, 0.45)


def shot_dark(c, t, p):
    # wide: lamps and windows switch off outward from her; one tiny figure in the dark
    c.save(); cam(c, lerp(1.1, 0.95, sm(p)), 540, 1000)
    street(c, t, lamps=1.0, windows=1 - sm(p * 1.6), out_from=(540, 0.25 + sm(p * 1.5)), sky_dim=0.35 * sm(p * 1.5))
    meera(c, 540, 1700, 0.55, t, emotion="shock", look=0.0)
    glow(c, 540, 1450, 260, (0.8, 0.9, 1), 0.25)
    c.restore(); vignette(c, 0.6)


def shot_hunter(c, t, p):
    # red cut: a hunter floats down in the dark, eyes glowing red
    c.set_source_rgb(0.08, 0.0, 0.03); c.paint()
    c.save(); shake(c, t, T("hunter")["start"], 9); cam(c, lerp(1.25, 1.4, sm(p)), 540, lerp(1050, 1000, sm(p)))
    street(c, t, lamps=0, windows=0, sky_dim=0.45)
    y = lerp(1500, 1850, sm(p))
    glow(c, 540, y - 460, 520, RED, 0.35)
    K.char(c, 540, y, 1.05, t, kind="hunter", who="hunter", emotion="angry", look=0.0, arm_out=0.3, light=0.75)
    for hx_, hy_ in (K.hand_r(540, y, 1.05, 0.3), K.hand_l(540, y, 1.05, 0.0)): glow(c, hx_, hy_, 90, RED, 0.8)
    c.restore(); tint(c, RED, 0.12); vignette(c, 0.6, (0.15, 0, 0.03))


def shot_question(c, t, p):
    c.save(); cam(c, lerp(1.6, 1.8, sm(p)), 540, 1120)
    street(c, t, lamps=0, windows=0, sky_dim=0.4)
    glow(c, 540, 1100, 500, RED, 0.18)
    meera(c, 540, 1880, 1.0, t, emotion="angry", look=-0.2, sweat=0.5)
    c.restore(); vignette(c, 0.55)
    k = sm(p * 4)
    c.save(); c.translate(W / 2, 360); sc = 0.7 + 0.3 * k; c.scale(sc, sc)
    ftext(c, "RUN", -290, 0, 150, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.1, 0.1, 0.3), sw=18, a=k)
    ftext(c, "or", -70, 0, 80, font="Luckiest Guy", fill=GOLD, stroke=(0.1, 0.1, 0.3), sw=12, a=k)
    ftext(c, "FIGHT?", 230, 0, 150, font="Luckiest Guy", fill=RED, stroke=(0.2, 0, 0.05), sw=18, a=k); c.restore()
    ftext(c, "Comment below", W / 2, 520, 60, a=sm((p - 0.3) * 4))


def end_art(c, t):
    K.char(c, 0, 560, 0.55, t, kind="meera_os", who="x", emotion="angry")
    glow(c, 0, 150, 300, RED, 0.25)


def shot_end(c, t, p): K.end_card(c, t, p, "PART 2", "TOMORROW!", follow="Follow Beyond Fiction TV", art=end_art)


K.SHOTS.update(hook=shot_hook, powers=shot_powers, why=shot_why, touch=shot_touch, gone=shot_gone, lights=shot_lights,
               dark=shot_dark, hunter=shot_hunter, question=shot_question, end=shot_end)
K.HARD_CUTS |= {"gone", "hunter", "question"}
K.KEY |= {"midnight", "superpower", "fire", "fly", "minds", "why", "brother's", "gone", "power", "off", "dark", "switch", "run", "fight"}
K.CUT_WORDS = {"off": RED, "switch": RED, "dark": RED}
K.NO_SUBS |= {"end", "question"}
K.HOOK = ("EVERYONE GOT POWERS.", "EXCEPT HER.", -0.5, 2.3)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone
        sr = K.SR
        cues = [(0.0, fx_whoosh(sr, 1.0), 0.8), (0.3, fx_whoosh(sr, 0.8), 0.6), (0.0, fx_drone(sr, 2.5), 0.4)]
        p0 = T("powers")["start"]; d = T("powers")["end"] - p0 + T("powers")["gap"] if "gap" in T("powers") else 2.4
        cues += [(p0, K.noise(0.5, 200, 2500, 2), 0.6), (p0 + 0.8, fx_whoosh(sr, 0.8), 0.8), (p0 + 1.6, fx_chime(sr, base=660.0), 0.5)]
        cues += [(T("touch")["start"] + 0.9, K.noise(0.08, 400, 3000, 3), 0.6)]
        cues += [(T("gone")["start"] - 0.05, fx_thud(sr), 1.0), (T("gone")["start"], K.noise(0.6, 300, 4000, 7), 0.5)]
        cues += [(T("lights")["start"] + 0.2, fx_rise(sr, 1.5), 0.6), (T("lights")["start"] + 1.4, fx_thud(sr), 0.6)]
        for i in range(4): cues += [(T("dark")["start"] + 0.2 + i * 0.28, K.tone(140, 0.12, 0.5), 1.0)]
        cues += [(T("hunter")["start"] - 0.1, fx_thud(sr), 1.0), (T("hunter")["start"], fx_drone(sr, 3.0), 0.7)]
        cues += [(T("question")["start"] - 0.05, fx_thud(sr), 0.6), (T("end")["start"] - 0.2, fx_chime(sr, dur=2.0, base=880.0), 0.6)]
        music = [("suspense", 21, 0, T("why")["start"], 1.0), ("sad", 6, T("why")["start"] - 0.3, T("gone")["start"], 0.8),
                 ("suspense", 9, T("gone")["start"] - 0.2, T("end")["start"], 1.0), ("magic", 4, T("end")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", amb_quiet=("dark", "hunter"), out_name="off-switch-ep1.mp4")
    else:
        K.main()
