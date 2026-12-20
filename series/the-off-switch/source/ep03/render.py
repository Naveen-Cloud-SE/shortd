"""The Off Switch, Ep 3 (finale, v3 style). Meera grabs the crystal and switches off every power on Earth."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools"); sys.path.insert(0, "/home/claude/offswitch")
import v3kit as K
from v3kit import W, H, CYAN, RED, GOLD, sm, lerp, cam, shake, vignette, tint, glow, ftext
K.init("/home/claude/offswitch/ep03")
from offkit import *
T = K.T


def hunter(c, x, y, s, t, emotion="angry", hands=1.0, gem=1.0, crack=0.0, **kw):
    glow(c, x, y - 460 * s, 520 * s, RED, 0.3 * hands)
    K.char(c, x, y, s, t, kind="hunter", who="hunter", emotion=emotion, light=0.8, **kw)
    for hx, hy in (K.hand_r(x, y, s, kw.get("arm_out", 0.3)), K.hand_l(x, y, s, kw.get("arm_l", 0.0))): glow(c, hx, hy, 90 * s, RED, 0.8 * hands)
    if gem > 0: crystal(c, x, y - 470 * s, 0.75 * s, t, gem, crack)


def dark_street(c, t, red=0.0, lamps=0.15):
    street(c, t, lamps=lamps, windows=0.15, sky_dim=0.35)
    if red: tint(c, RED, 0.10 * red)


def shot_hook(c, t, p):
    # frame 1: her hand inches from the blazing crystal in his chest
    c.save(); shake(c, t, 0.0, 5); cam(c, lerp(1.75, 1.6, sm(p)), 540, 1320)
    dark_street(c, t, red=1)
    hunter(c, 700, 1880, 1.0, t + 0.9, emotion="angry", look=-0.3)
    meera(c, 360, 1900, 1.0, t + 0.9, emotion="angry", look=0.8, arm_out=0.6 + 0.4 * sm(p))
    c.restore(); vignette(c, 0.55, (0.15, 0, 0.04))


def shot_offer(c, t, p):
    c.save(); cam(c, lerp(1.4, 1.55, sm(p)), 600, 1150)
    dark_street(c, t, red=0.8)
    hunter(c, 620, 1880, 1.0, t, emotion="smile", look=-0.4, arm_out=1.0)
    c.restore(); tint(c, RED, 0.06); vignette(c, 0.55, (0.15, 0, 0.04))


def shot_crystal(c, t, p):
    # push in on the crystal
    c.save(); cam(c, lerp(1.6, 3.0, sm(p)), 540, lerp(1350, 1410, sm(p)))
    dark_street(c, t, red=0.6)
    hunter(c, 540, 1880, 1.0, t, emotion="neutral", look=0.0, arm_out=0.4)
    c.restore(); vignette(c, 0.6)


def shot_source(c, t, p):
    c.save(); cam(c, lerp(1.75, 1.9, sm(p)), 540, 1110)
    dark_street(c, t)
    glow(c, 540, 1000, 600, GOLD, 0.12)
    meera(c, 540, 1880, 1.0, t, emotion="shock", look=0.3, light=1.0)
    c.restore(); vignette(c, 0.55)


def shot_grab(c, t, p):
    # she lunges past his hand and grabs the crystal; it cracks; white flash
    c.save(); shake(c, t, T("grab")["start"] + 1.1, 14); cam(c, lerp(1.3, 1.45, sm(p)), 560, 1250)
    dark_street(c, t, red=0.6)
    k = sm((p - 0.35) * 3)
    hunter(c, 680, 1880, 1.0, t, emotion="shock" if k > 0.3 else "smile", look=-0.5, arm_out=1.0, crack=k)
    meera(c, lerp(260, 380, k), 1880, 1.0, t, emotion="angry", look=0.8, arm_out=1.0)
    if k > 0.5: ripple(c, 680, 1410, (k - 0.5) * 1.5, col=(1, 0.95, 0.7))
    c.restore(); vignette(c, 0.45)
    K.flash(c, t, T("grab")["start"] + 1.15, col=(1, 0.95, 0.8), dur=0.25, a=0.9)


def shot_out(c, t, p):
    # the whole city: a golden wave rolls out, flyers float gently down, fires go out
    c.save(); cam(c, lerp(0.95, 1.05, sm(p)), 540, 960)
    street(c, t, lamps=0.0, windows=0.1, sky_dim=0.2)
    ripple(c, 540, 1500, 0.2 + p * 0.9, col=(1, 0.9, 0.6))
    for i, (x, y0) in enumerate(((160, 380), (420, 260), (760, 330), (960, 480))):
        flyer(c, x, lerp(y0, y0 + 550, sm(p)), 0.27, t + i, kind=("flyer", "tara", "kabir", "stark")[i], col=GOLD,
              falling=0.3 * sm(p), trail=1 - sm(p * 2))
    K.char(c, 700, 1880, 0.7, t, kind="hunter", who="x", emotion="sad", light=0.7)
    meera(c, 420, 1880, 0.7, t, emotion="neutral", look=0.6)
    c.restore(); vignette(c, 0.4)


def shot_saved(c, t, p):
    # morning colours: Arjun runs in and hugs her
    c.save(); cam(c, lerp(1.25, 1.4, sm(p)), 540, 1180)
    K.night_sky(c, t, top=(0.25, 0.30, 0.65), mid=(0.65, 0.45, 0.75), low=(1.0, 0.65, 0.55), hor=(1.0, 0.82, 0.55), moon=False, h=1300)
    street(c, t, lamps=0.0, windows=0.6) if False else None
    c.set_source_rgb(0.30, 0.24, 0.38); c.rectangle(-600, 1300, W + 1200, 900); c.fill()
    meera(c, 400, 1880, 1.0, t, emotion="smile", look=0.6, arm_out=0.6)
    arjun(c, lerp(900, 680, sm(p * 2)), 1880, 0.95, t, emotion="smile", look=-0.7, arm_out=1.0, arm_l=1.0, walk=t * 2 * (1 - sm(p * 2)))
    K.sparkles(c, 540, 900, t, n=24, rad=420, a=0.6)
    c.restore(); vignette(c, 0.3)


def shot_glow(c, t, p):
    # midnight again: a clock strikes 12 and her hand begins to glow gold
    c.save(); cam(c, lerp(1.6, 2.1, sm(p)), 560, lerp(1150, 1300, sm(p)))
    street(c, t, lamps=1.0, windows=0.8)
    meera(c, 540, 1880, 1.0, t, emotion="shock", look=0.6, arm_out=0.7)
    hx, hy = K.hand_r(540, 1880, 1.0, 0.7); k = sm((p - 0.3) * 2)
    glow(c, hx, hy, 160, GOLD, 0.8 * k); K.sparkles(c, hx, hy, t, n=18, rad=120, a=k)
    c.restore(); vignette(c, 0.5)
    ftext(c, "12:00", W / 2, 300, 130, font="Luckiest Guy", fill=GOLD, stroke=(0.3, 0.1, 0.4), sw=16, a=1 - sm((p - 0.5) * 4))


def shot_question(c, t, p):
    c.save(); cam(c, lerp(1.6, 1.75, sm(p)), 540, 1120)
    street(c, t, lamps=1.0, windows=0.8)
    meera(c, 540, 1880, 1.0, t, emotion="smile", look=0.2, arm_out=0.7)
    hx, hy = K.hand_r(540, 1880, 1.0, 0.7); glow(c, hx, hy, 160, GOLD, 0.8)
    c.restore(); vignette(c, 0.5)
    k = sm(p * 4)
    c.save(); c.translate(W / 2, 360); sc = 0.7 + 0.3 * k; c.scale(sc, sc)
    ftext(c, "KEEP THE POWER?", 0, -20, 120, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.3, 0.1, 0.4), sw=18, a=k)
    ftext(c, "YES", -170, 120, 110, font="Luckiest Guy", fill=GOLD, stroke=(0.1, 0.1, 0.3), sw=14, a=k)
    ftext(c, "NO", 170, 120, 110, font="Luckiest Guy", fill=RED, stroke=(0.2, 0, 0.05), sw=14, a=k); c.restore()
    ftext(c, "Comment below", W / 2, 610, 60, a=sm((p - 0.3) * 4))


def end_art(c, t):
    K.char(c, 0, 560, 0.55, t, kind="meera_os", who="x", emotion="smile")
    glow(c, 80, 290, 120, GOLD, 0.7)


def shot_end(c, t, p): K.end_card(c, t, p, "NEW STORY", "TOMORROW!", follow="Follow Beyond Fiction TV", art=end_art)


K.SHOTS.update(hook=shot_hook, offer=shot_offer, crystal=shot_crystal, source=shot_source, grab=shot_grab, out=shot_out,
               saved=shot_saved, glow=shot_glow, question=shot_question, end=shot_end)
K.HARD_CUTS |= {"offer", "crystal", "out", "glow", "question"}
K.KEY |= {"touch", "power", "hand", "rule", "crystal", "powers", "grabbed", "out", "saved", "midnight", "glow", "keep"}
K.CUT_WORDS = {"crystal": GOLD}
K.NO_SUBS |= {"end", "question"}
K.HOOK = ("ONE TOUCH.", "EVERY POWER. GONE.", -0.5, 2.1)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone
        sr = K.SR
        cues = [(0.0, fx_drone(sr, 2.2), 0.6), (0.0, fx_thud(sr), 0.7)]
        cues += [(T("offer")["start"] - 0.05, fx_thud(sr), 0.6), (T("crystal")["start"], fx_rise(sr, 1.8), 0.5), (T("crystal")["start"] + 0.3, fx_chime(sr, base=523.25), 0.4)]
        cues += [(T("grab")["start"] + 0.7, fx_whoosh(sr, 0.5), 0.9), (T("grab")["start"] + 1.1, fx_thud(sr), 1.0), (T("grab")["start"] + 1.1, K.noise(0.5, 600, 6000, 5), 0.6)]
        cues += [(T("out")["start"], fx_drone(sr, 2.5), 0.4), (T("out")["start"] + 0.2, fx_whoosh(sr, 2.0), 0.6)]
        cues += [(T("saved")["start"] - 0.1, fx_chime(sr, base=660.0), 0.5)]
        for i in range(4): cues += [(T("glow")["start"] + 0.1 + i * 0.35, K.tone(392, 0.4, 0.4), 1.0)]
        cues += [(T("glow")["start"] + 1.3, fx_rise(sr, 1.2), 0.5), (T("glow")["start"] + 1.5, fx_chime(sr, base=880.0), 0.5)]
        cues += [(T("question")["start"] - 0.05, fx_thud(sr), 0.5), (T("end")["start"] - 0.2, fx_chime(sr, dur=2.0, base=880.0), 0.6)]
        music = [("suspense", 31, 0, T("out")["start"], 1.0), ("magic", 17, T("out")["start"] - 0.3, T("glow")["start"], 0.9),
                 ("suspense", 7, T("glow")["start"] - 0.2, T("end")["start"], 0.9), ("magic", 4, T("end")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", amb_quiet=("crystal", "source"), out_name="off-switch-ep3.mp4")
    else:
        K.main()
