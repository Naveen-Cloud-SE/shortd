"""Shadow Strike, Part 4 (the alley), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/shadow-strike/source")
from v3common import *
import shadowkit as S

K.init("/home/claude/cine/ss4")
T = K.T
OUT = T("out")["start"] + 0.6


def ac(c, z, fx=540, fy=1100): cam(c, z, fx, fy, slack=0, clamp_y=True)


def shot_dark(c, t, p):
    # the kids creep into the alley; walls close in; light falls away
    c.save(); ac(c, lerp(1.0, 1.3, sm(p)), 540, lerp(1300, 1100, sm(p)))
    alley(c, t, gold=False)
    meera(c, 420, 1950, 1.0, t, emotion="shock", look=0.3, walk=0.6)
    stark(c, 680, 1960, 1.0, t, emotion="shock", look=-0.3, walk=0.6, sweat=0.6)
    c.restore(); vignette(c, 0.7, (0.05, 0.02, 0.12))


def shot_close(c, t, p):
    c.save(); ac(c, 1.0, 540, 900)
    alley(c, t, gold=False)
    meera(c, 540, 2600, 2.1, t, emotion="sad", look=-0.6 if (t % 1.3) < 0.65 else 0.6, sweat=0.6)
    c.restore(); vignette(c, 0.65, (0.05, 0.02, 0.12))


def shot_waiting(c, t, p):
    # far end: the stranger sits on the pile of gold, glinting
    c.save(); ac(c, lerp(1.0, 1.7, sm(p)), 540, lerp(1300, 1200, sm(p)))
    alley(c, t, gold=True)
    stranger(c, 540, 1330, 0.45, t, emotion="smile", look=0.0)
    glow(c, 540, 1320, 220, GOLD, 0.5)
    c.restore(); vignette(c, 0.6, (0.05, 0.02, 0.12))


def shot_found(c, t, p):
    c.save(); ac(c, 1.0, 540, 900)
    alley(c, t, gold=True)
    stranger(c, 540, 2600, 2.1, t, emotion="smile", look=0.0, arm_out=0.4)
    c.restore(); glow(c, 540, 1700, 500, GOLD, 0.25); vignette(c, 0.55, (0.05, 0.02, 0.12))


def shot_why(c, t, p):
    c.save(); ac(c, 1.0, 540, 900)
    alley(c, t, gold=False)
    stark(c, 540, 2600, 2.1, t, emotion="angry", look=0.0, arm_out=0.8)
    c.restore(); vignette(c, 0.55, (0.05, 0.02, 0.12))


def shot_one(c, t, p):
    # flashback panel: a young man walks on, his shadow tears free and stays behind (50 years ago)
    c.set_source_rgb(0.1, 0.07, 0.15); c.paint()
    c.save(); cam(c, 1.0, 540, 1150); town(c, t, minutes=9 * 60); c.restore()
    c.save(); c.set_operator(cairo.OPERATOR_SATURATE); c.set_source_rgba(0.5, 0.5, 0.5, 0.75); c.paint(); c.restore()
    import bluedoor as BD; BD.sepia(c, 0.35)
    c.save(); cam(c, 1.0, 540, 1150)
    k = sm(p * 1.3)
    ch(c, lerp(380, 860, k), 1880, 1.0, t, "oldman", who="none", emotion="smile", look=0.7, walk=1 if k < 1 else 0)
    S.standing_shadow(c, 380, 1880, 1.0, "oldman", t, a=0.9 * sm(p * 3), eyes=True)
    c.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 380, W / 2, H / 2, 1100); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.2, 0.1, 0.05, 0.85)
    c.set_source(g); c.paint()
    ftext(c, "50 YEARS AGO", W / 2, 300, 92, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.35, 0.2, 0.05), sw=14, a=sm(p * 6))


def shot_learned(c, t, p):
    # his body flickers between man and silhouette
    c.save(); ac(c, lerp(1.0, 1.1, sm(p)), 540, 900)
    alley(c, t, gold=True)
    flick = math.sin(t * 18) > 0.3
    if flick: S.standing_shadow(c, 540, 2600, 2.1, "stranger", t, a=0.95)
    else: stranger(c, 540, 2600, 2.1, t, emotion="smile", look=0.0)
    c.restore(); vignette(c, 0.55, (0.05, 0.02, 0.12))


def shot_never(c, t, p):
    # he rises, arms wide over the gold, laughing; purple glow swells
    c.save(); shake(c, t, T("never")["start"] + 1.5, 6); ac(c, lerp(1.1, 1.0, sm(p)), 540, 1100)
    alley(c, t, gold=True)
    glow(c, 540, 1100, 400 + 500 * sm(p), (0.6, 0.4, 1.0), 0.5)
    stranger(c, 540, 1950, 1.2, t, emotion="angry", look=0.0, arm_out=1.0, arm_l=1.0)
    c.restore(); vignette(c, 0.55, (0.05, 0.02, 0.12))


def shot_out(c, t, p):
    # the street lamps pop out one by one; total dark; only the kids' eyes
    c.save(); ac(c, 1.0, 540, 1100)
    night(c, t, lamps=1.0 if t < OUT else 0.0)
    meera(c, 420, 1900, 1.0, t, emotion="shock", look=0.3)
    stark(c, 680, 1910, 1.0, t, emotion="shock", look=-0.3, sweat=0.8)
    c.restore()
    if t >= OUT:
        tint(c, (0.02, 0.01, 0.06), min(0.92, (t - OUT) * 4))
        for ex in (395, 445, 655, 705): glow(c, ex, 1170, 14, (1, 1, 1), 0.9)
    vignette(c, 0.6)


def shot_end(c, t, p):
    c.set_source_rgb(0.02, 0.01, 0.06); c.paint()
    for ex in (395, 445, 655, 705): glow(c, ex, 1170, 14, (1, 1, 1), 0.9)
    glow(c, 540 + 300 * math.sin(t), 700, 60, (0.7, 0.5, 1.0), 0.5)
    end_q(c, t, p, "CAN A SHADOW BE STOPPED?", "FINAL PART", "TOMORROW!", art=art_shadow)


K.SHOTS.update(dark=shot_dark, close=shot_close, waiting=shot_waiting, found=shot_found, why=shot_why, one=shot_one,
               learned=shot_learned, never=shot_never, out=shot_out, end=shot_end)
K.HARD_CUTS |= {"close", "found", "one", "learned", "out"}
K.KEY |= {"dark", "swallow", "close", "waiting", "gold", "clever", "shadow?", "one", "fifty", "shadow", "man", "never", "again!", "out", "vanished", "stopped"}
K.HOOK = ("SHADOW STRIKE", "PART 4", 0.5, 2.4)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        cues = [(0.2, fx_drone(sr, 3.0), 0.5)] + [(0.3 + 0.55 * i, K.noise(0.05, 100, 900, 80 + i), 0.3) for i in range(6)]
        cues += [(T("waiting")["start"] + 0.5, K.noise(0.6, 2000, 7000, 3), 0.15), (T("found")["start"] - 0.1, fx_thud(sr), 0.5)]
        cues += [(T("one")["start"] - 0.2, fx_whoosh(sr, 0.8), 0.5), (T("one")["start"] + 1.2, K.noise(0.4, 300, 3000, 9), 0.4)]
        cues += [(T("learned")["start"] + 0.2 * i, K.tone(180, 0.06, 0.2), 1.0) for i in range(10)]
        cues += [(T("never")["start"] + 1.5, fx_thud(sr), 0.7), (T("never")["start"], fx_rise(sr, 3.0), 0.5)]
        cues += [(OUT - 0.5 + 0.25 * i, K.noise(0.08, 1000, 5000, 90 + i), 0.6) for i in range(3)] + [(OUT + 0.3, fx_thud(sr), 0.8), (OUT + 0.4, fx_drone(sr, 4.0), 0.6)]
        cues += [(T("end")["start"] + 1.4, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("one")["start"], 1.0), ("sad", 5, T("one")["start"] - 0.3, T("learned")["start"], 0.8),
                 ("suspense", 23, T("learned")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", out_name="shadow-strike-p4-v3.mp4")
    else:
        K.main()
