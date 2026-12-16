"""The Minute Thief, Part 3 (the secret), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-minute-thief/source")
from v3common import *

K.init("/home/claude/cine/mt3")
T = K.T
CRACK = T("crack")["start"]


def shot_open(c, t, p):
    # midnight: the shop door ajar, warm light spilling into the dark street
    c.save(); cam(c, lerp(1.0, 1.35, sm(p)), 820, 1150, slack=0)
    shop_out(c, t)
    glow(c, 815, 1150, 300, JAR, 0.6)
    c.restore(); vignette(c, 0.55)
    ftext(c, "MIDNIGHT", W / 2, 1680, 100, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.1, 0.35), sw=16, a=sm(p * 4))


def shot_tea(c, t, p):
    c.save(); cam(c, 1.0, 540, 1000)
    shop_in(c, t, dim=0.25)
    kaal(c, 760, 1950, 1.15, t, emotion="smile", look=-0.6, arm_out=0.6)
    c.set_source_rgb(0.95, 0.92, 0.88); c.arc(980, 1380, 34, 0, 7); c.fill()
    for i in range(3):  # steam
        c.set_source_rgba(1, 1, 1, 0.3); c.set_line_width(5); x = 970 + i * 12
        c.move_to(x, 1340); c.curve_to(x - 20, 1300 - 10 * math.sin(t * 2 + i), x + 20, 1260, x, 1220); c.stroke()
    stark(c, 280, 1980, 1.05, t, emotion="shock", look=0.8)
    meera(c, 470, 1990, 1.0, t, emotion="shock", look=0.8)
    c.restore(); vignette(c, 0.45)


def shot_angry(c, t, p):
    c.save(); cam(c, 1.05, 540, 900)
    shop_in(c, t, dim=0.3)
    stark(c, 540, 2600, 2.1, t, emotion="angry", look=0.3, arm_out=0.8)
    c.restore(); vignette(c, 0.5)


def shot_photo(c, t, p):
    # Kaal turns a photo frame toward them; push in on it
    c.save(); z, fx, fy = keys(p, [(0, 1.0, 540, 1000), (1, 1.7, 540, 1000)]); cam(c, z, fx, fy)
    shop_in(c, t, dim=0.5)
    glow(c, 540, 1000, 400, JAR, 0.5)
    c.save(); c.translate(540, 1000); c.scale(max(0.05, abs(math.cos((1 - sm(p * 2)) * math.pi / 2))), 1); c.translate(-540, -1000)
    M.photo_frame(c, 540, 1000, 1.2, t); c.restore()
    c.restore(); vignette(c, 0.55)


def shot_tara(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.06, sm(p)), 540, 900)
    shop_in(c, t, dim=0.45)
    kaal(c, 540, 2550, 2.0, t, emotion="sad", look=0.0)
    c.restore(); glow(c, 900, 1500, 400, JAR, 0.25); vignette(c, 0.55)


def shot_jars(c, t, p):
    # night montage: one glowing minute drifts from each town clock into Kaal's jar
    c.save(); cam(c, 1.0, 540, 1000)
    town_night(c, t, minutes=6 * 60 - 12)
    tint(c, (0.05, 0.02, 0.15), 0.35)
    for i, (x, y) in enumerate([(540, 590), (160, 1000), (920, 980), (330, 1200), (760, 1180)]):
        k = ((t - T("jars")["start"]) * 0.6 + i * 0.2) % 1
        px, py = lerp(x, 540, k), lerp(y, 1650, k) - 220 * math.sin(math.pi * k)
        glow(c, px, py, 40, JAR, 0.9)
    M.jar(c, 540, 1700, 1.6, t, "3 MIN")
    glow(c, 540, 1620, 260, JAR, 0.5)
    c.restore(); vignette(c, 0.5)


def shot_math(c, t, p):
    # "3 min x everyone = 1 more day" written in light
    c.set_source_rgb(0.12, 0.06, 0.15); c.paint()
    c.save(); cam(c, 1.0, 540, 1000); shop_in(c, t, dim=0.65); c.restore()
    a1, a2, a3 = sm((p - 0.05) * 4), sm((p - 0.35) * 4), sm((p - 0.65) * 4)
    ftext(c, "3 MIN", W / 2, 560, 130, font="Luckiest Guy", fill=JAR, stroke=(0.35, 0.15, 0.05), sw=16, a=a1)
    ftext(c, "x EVERYONE", W / 2, 760, 100, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.35, 0.15, 0.05), sw=14, a=a2)
    ftext(c, "= 1 MORE DAY", W / 2, 1000, 110, font="Luckiest Guy", fill=(1, 0.65, 0.8), stroke=(0.45, 0.02, 0.2), sw=18, a=a3)
    K.sparkles(c, W / 2, 780, t, n=30, rad=450, col=JAR, a=0.6); vignette(c, 0.5)


def shot_dying(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    shop_in(c, t, dim=0.35)
    meera(c, 540, 2600, 2.1, t, emotion="sad", look=-0.3, arm_out=0.4)
    c.restore(); vignette(c, 0.5)


def shot_cannot(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 850)
    shop_in(c, t, dim=0.55)
    kaal(c, 540, 2550, 2.0, t, emotion="cry", look=0.0)
    c.restore(); vignette(c, 0.65)


def shot_bell(c, t, p):
    # the tower bell rings 13 times; rings of light; a counter ticks up
    c.save(); shake(c, t, T("bell")["start"], 6); cam(c, 2.2, W / 2, 560, slack=0)
    town_night(c, t, minutes=12 * 60, jitter=4.0)
    c.restore()
    M.bell_rings(c, W / 2, 900, t, 1.0)
    n = min(13, 1 + int((t - T("bell")["start"]) / 0.2))
    ftext(c, str(n), W / 2, 1650, 150, font="Luckiest Guy", fill=(1, 0.86, 0.15) if n < 13 else (1, 0.35, 0.35), stroke=(0.2, 0.05, 0.3), sw=18)
    vignette(c, 0.55)


def shot_crack(c, t, p):
    # one by one the jars crack; light leaks out of every fracture
    c.save(); shake(c, t, CRACK + 0.3, 10); cam(c, lerp(1.0, 1.25, sm(p)), 540, 900)
    shop_in(c, t, dim=0.35)
    for i, (x, y) in enumerate([(235, 620), (545, 900), (855, 620), (390, 1180), (700, 1180), (545, 620)]):
        k = sm((p - i * 0.12) * 4)
        if k > 0:
            M.cracks(c, x, y - 60, 1.2, k, seed=i)
            glow(c, x, y - 60, 160 * k, JAR, 0.6 * k)
    c.restore(); vignette(c, 0.5)


def shot_end(c, t, p):
    c.save(); cam(c, 1.2, 540, 900); shop_in(c, t, dim=0.5)
    for i, (x, y) in enumerate([(235, 620), (545, 900), (855, 620)]): M.cracks(c, x, y - 60, 1.2, 1, seed=i)
    c.restore(); vignette(c, 0.6)
    end_q(c, t, p, "VILLAIN OR FATHER?", "PART 4", "TOMORROW!", art=art_clock)


K.SHOTS.update(open=shot_open, tea=shot_tea, angry=shot_angry, photo=shot_photo, tara=shot_tara, jars=shot_jars, math=shot_math,
               dying=shot_dying, cannot=shot_cannot, bell=shot_bell, crack=shot_crack, end=shot_end)
K.HARD_CUTS |= {"angry", "math", "bell", "crack"}
K.KEY |= {"midnight", "open", "together", "watch", "stealing", "photo", "daughter", "tara", "days", "three", "minutes", "day", "dying", "tired", "stop", "thirteen", "crack", "villain", "father"}
K.HOOK = ("THE MINUTE THIEF", "PART 3", 0.4, 2.3)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sys.path.insert(0, "/home/claude/shortd/series/the-minute-thief/source")
        sr = K.SR
        import numpy as np
        def bell(base=196.0, dur=1.2):
            tt = np.arange(int(dur * sr)) / sr; x = np.zeros_like(tt)
            for f, a, d in ((base, 1, 1.2), (base * 2.0, 0.6, 1.8), (base * 2.4, 0.4, 2.5), (base * 3.0, 0.25, 3.2)): x += a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d)
            return x / 2.2
        def crack():
            tt = np.arange(int(0.35 * sr)) / sr
            return np.random.default_rng(3).standard_normal(len(tt)) * np.exp(-tt * 18) * (1 + 0.5 * np.sin(2 * np.pi * 3000 * tt))
        cues = [(0.1, fx_creak(sr, 1.5), 0.6), (0.2, fx_chime(sr, base=440.0), 0.3)]
        cues += [(T("photo")["start"] + 0.3, fx_whoosh(sr, 0.5), 0.3), (T("tara")["start"] + 0.5, fx_chime(sr, dur=2.5, base=523.3), 0.4)]
        cues += [(T("jars")["start"] + 0.6 * i, fx_chime(sr, dur=0.6, base=1046.5 + 80 * i), 0.2) for i in range(5)]
        cues += [(T("math")["start"] + 0.2 + 0.95 * i, fx_thud(sr), 0.4) for i in range(3)]
        cues += [(T("bell")["start"] + 0.2 * i, bell(), 0.5) for i in range(13)]
        cues += [(CRACK + 0.2 + 0.31 * i, crack(), 0.6) for i in range(6)] + [(CRACK + 0.2, fx_drone(sr, 3.0), 0.5)]
        cues += [(T("end")["start"] + 1.4, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("tea")["start"], 1.0), ("magic", 7, T("tea")["start"] - 0.3, T("photo")["start"], 0.7),
                 ("sad", 5, T("photo")["start"] - 0.3, T("bell")["start"], 1.0), ("suspense", 23, T("bell")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", out_name="minute-thief-p3-v3.mp4")
    else:
        K.main()
