"""The Off Switch, Ep 2 (v3 style). Meera tries to switch the hunter off. It doesn't work."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools"); sys.path.insert(0, "/home/claude/offswitch")
import v3kit as K
from v3kit import W, H, CYAN, RED, GOLD, sm, lerp, cam, shake, vignette, tint, glow, ftext
K.init("/home/claude/offswitch/ep02")
from offkit import *
T = K.T


def hunter(c, x, y, s, t, emotion="angry", hands=1.0, **kw):
    glow(c, x, y - 460 * s, 520 * s, RED, 0.3 * hands)
    K.char(c, x, y, s, t, kind="hunter", who="hunter", emotion=emotion, light=0.8, **kw)
    for hx, hy in (K.hand_r(x, y, s, kw.get("arm_out", 0.3)), K.hand_l(x, y, s, kw.get("arm_l", 0.0))): glow(c, hx, hy, 90 * s, RED, 0.8 * hands)


def dark_street(c, t, red=0.0):
    street(c, t, lamps=0.15, windows=0.15, sky_dim=0.35)
    if red: tint(c, RED, 0.10 * red)


def shot_hook(c, t, p):
    # frame 1: Meera sprinting at the glowing hunter, her hand out
    c.save(); shake(c, t, 0.0, 6); cam(c, lerp(1.2, 1.05, sm(p)), 540, lerp(1050, 980, sm(p)))
    dark_street(c, t, red=1)
    hunter(c, 820, lerp(1650, 1700, sm(p)), 0.85, t + 0.9, arm_out=0.4)
    meera(c, lerp(260, 360, sm(p)), 1900, 1.0, t + 0.9, emotion="angry", look=0.8, arm_out=1.0, walk=t * 2.5)
    c.restore(); vignette(c, 0.5, (0.15, 0, 0.04))


def shot_run(c, t, p):
    # tracking: she runs across the dark street, lamps flicking off as she passes
    c.save(); cam(c, 1.0, lerp(400, 700, p), 1000)
    street(c, t, lamps=1.0, windows=0.2, out_from=(lerp(300, 800, p), 0.12), sky_dim=0.25)
    meera(c, lerp(300, 820, p), 1880, 0.85, t, emotion="angry", look=0.8, walk=t * 2.5)
    c.restore(); vignette(c, 0.45)


def shot_letsee(c, t, p):
    c.save(); cam(c, lerp(1.6, 1.75, sm(p)), 540, 1130)
    dark_street(c, t, red=0.5)
    meera(c, 540, 1880, 1.0, t, emotion="angry", look=0.4, arm_out=0.6)
    c.restore(); vignette(c, 0.55)


def shot_grab(c, t, p):
    # she grabs his arm: a white ripple... and his red glow doesn't even flicker
    c.save(); cam(c, lerp(1.25, 1.35, sm(p)), 560, 1150)
    dark_street(c, t, red=0.6)
    hunter(c, 740, 1880, 1.0, t, emotion="neutral", look=-0.5, arm_out=0.3)
    meera(c, 360, 1880, 0.95, t, emotion="angry" if p < 0.5 else "shock", look=0.7, arm_out=1.0)
    ripple(c, 560, 1350, (p * 1.2) % 1.2)
    c.restore(); vignette(c, 0.45)


def shot_notouch(c, t, p):
    c.save(); cam(c, lerp(1.6, 1.8, sm(p)), 540, 1120)
    dark_street(c, t, red=1)
    hunter(c, 540, 1880, 1.0, t, emotion="smile", look=-0.2, arm_out=0.2)
    c.restore(); tint(c, RED, 0.06); vignette(c, 0.6, (0.15, 0, 0.04))


def shot_whynot(c, t, p):
    c.save(); shake(c, t, T("whynot")["start"], 6); cam(c, lerp(1.8, 1.95, sm(p)), 540, 1100)
    dark_street(c, t)
    meera(c, 540, 1880, 1.0, t, emotion="shock", look=0.3, sweat=0.7)
    c.restore(); vignette(c, 0.55)


def shot_gave(c, t, p):
    # the reveal: he rises; golden threads run from his chest to every flyer in the sky
    c.save(); shake(c, t, T("gave")["start"], 10); cam(c, lerp(1.0, 0.92, sm(p)), 540, 980)
    dark_street(c, t, red=0.4)
    y = lerp(1880, 1500, sm(p * 1.3))
    pts = [(140, 420), (380, 300), (720, 360), (960, 520), (250, 700), (860, 760)]
    cx, cy = 540, y - 470 * 0.85
    for i, (fx, fy) in enumerate(pts):
        fy += 25 * math.sin(t * 2 + i)
        k = sm(p * 3 - i * 0.25)
        c.set_source_rgba(1, 0.82, 0.3, 0.6 * k); c.set_line_width(5); c.move_to(cx, cy); c.line_to(lerp(cx, fx, k), lerp(cy, fy, k)); c.stroke()
        flyer(c, fx, fy, 0.25, t + i, kind=("flyer", "tara", "kabir", "stark")[i % 4], col=GOLD, rot=-0.4)
    hunter(c, 540, y, 0.85, t, emotion="angry", arm_out=1.0, arm_l=1.0)
    crystal(c, cx, cy, 0.7, t, 1.0)
    meera(c, 150, 2000, 0.8, t, emotion="shock", look=0.9)
    c.restore(); vignette(c, 0.5)
    K.flash(c, t, T("gave")["start"], col=(1, 0.8, 0.5))


def shot_wants(c, t, p):
    # his glowing hand reaches toward the camera / toward her
    c.save(); cam(c, lerp(1.3, 1.6, sm(p)), 540, lerp(1150, 1050, sm(p)))
    dark_street(c, t, red=1)
    hunter(c, 540, 1880, 1.0, t, emotion="angry", look=0.0, arm_out=sm(p * 2))
    c.restore(); tint(c, RED, 0.10); vignette(c, 0.6, (0.15, 0, 0.04))


def shot_question(c, t, p):
    c.save(); cam(c, lerp(1.6, 1.75, sm(p)), 540, 1120)
    dark_street(c, t, red=0.5)
    meera(c, 540, 1880, 1.0, t, emotion="sad", look=0.4, sweat=0.4)
    c.restore(); vignette(c, 0.55)
    k = sm(p * 4)
    c.save(); c.translate(W / 2, 360); sc = 0.7 + 0.3 * k; c.scale(sc, sc)
    ftext(c, "TRUST HIM?", 0, -20, 140, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.2, 0, 0.05), sw=18, a=k)
    ftext(c, "YES", -170, 130, 110, font="Luckiest Guy", fill=GOLD, stroke=(0.1, 0.1, 0.3), sw=14, a=k)
    ftext(c, "NO", 170, 130, 110, font="Luckiest Guy", fill=RED, stroke=(0.2, 0, 0.05), sw=14, a=k); c.restore()
    ftext(c, "Comment below", W / 2, 620, 60, a=sm((p - 0.3) * 4))


def end_art(c, t):
    K.char(c, 0, 560, 0.55, t, kind="hunter", who="x", emotion="angry", light=0.8)
    glow(c, 0, 150, 300, RED, 0.3); crystal(c, 0, 230, 0.35, t)


def shot_end(c, t, p): K.end_card(c, t, p, "PART 3", "TOMORROW!", follow="Follow Beyond Fiction TV", art=end_art)


K.SHOTS.update(hook=shot_hook, run=shot_run, letsee=shot_letsee, grab=shot_grab, notouch=shot_notouch, whynot=shot_whynot,
               gave=shot_gave, wants=shot_wants, question=shot_question, end=shot_end)
K.HARD_CUTS |= {"grab", "whynot", "gave", "question"}
K.KEY |= {"switch", "power", "hunter", "fly", "nothing", "touch", "why", "gave", "powers", "off", "himself", "trust"}
K.CUT_WORDS = {"nothing": RED, "himself": RED}
K.NO_SUBS |= {"end", "question"}
K.HOOK = ("SHE STOPS ALL POWERS.", "EXCEPT HIS.", -0.5, 2.0)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone
        sr = K.SR
        cues = [(0.0, fx_thud(sr), 0.8), (0.0, fx_drone(sr, 2.0), 0.5)]
        for i in range(6): cues += [(T("run")["start"] + i * 0.28, K.noise(0.05, 100, 900, 9 + i), 0.6)]
        cues += [(T("grab")["start"] + 0.2, K.noise(0.08, 400, 3000, 3), 0.6), (T("grab")["start"] + 0.9, fx_thud(sr), 0.5)]
        cues += [(T("whynot")["start"] - 0.05, fx_thud(sr), 0.7)]
        cues += [(T("gave")["start"] - 0.1, fx_thud(sr), 1.0), (T("gave")["start"], fx_rise(sr, 2.5), 0.7), (T("gave")["start"] + 0.6, fx_chime(sr, base=440.0), 0.4)]
        cues += [(T("wants")["start"], fx_drone(sr, 2.5), 0.6)]
        cues += [(T("question")["start"] - 0.05, fx_thud(sr), 0.6), (T("end")["start"] - 0.2, fx_chime(sr, dur=2.0, base=880.0), 0.6)]
        music = [("suspense", 23, 0, T("gave")["start"], 1.0), ("suspense", 11, T("gave")["start"] - 0.2, T("end")["start"], 1.0),
                 ("magic", 4, T("end")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", amb_quiet=("notouch", "whynot"), out_name="off-switch-ep2.mp4")
    else:
        K.main()
