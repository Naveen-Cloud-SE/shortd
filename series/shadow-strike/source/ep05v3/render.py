"""Shadow Strike, Part 5 (light), v3 style. Cold open on the stranger caught in torchlight."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/shadow-strike/source")
from v3common import *
import shadowkit as S

K.init("/home/claude/cine/ss5")
T = K.T
WARM = (1, 0.95, 0.75)


def ac(c, z, fx=540, fy=1100): cam(c, z, fx, fy, slack=0, clamp_y=True)


def beams(c, t, k, y=1880, n=10, ty=1250):
    """Torch and phone beams from the crowd at the bottom, all aimed at the stranger."""
    for i in range(n):
        kk = max(0.0, min(1.0, k * 1.6 - i * 0.06))
        if kk <= 0: continue
        x = 60 + i * 107; yy = y + (i % 3) * 25; wob = 8 * math.sin(t * 3 + i)
        c.set_source_rgba(1, 1, 0.88, 0.11 * kk)
        c.move_to(x, yy - 40); c.line_to(470 + wob, ty); c.line_to(610 + wob, ty); c.close_path(); c.fill()
        glow(c, x, yy - 40, 170, WARM, 0.55 * kk)
        c.set_source_rgba(1, 1, 0.95, kk); c.arc(x, yy - 40, 16, 0, 7); c.fill()


def shot_no(c, t, p):
    # frame 1: he is already cornered, flickering in the beams
    c.save(); shake(c, t, 0.3, 5); ac(c, lerp(1.25, 1.05, sm(p)), 540, 1000)
    alley(c, t, gold=True, light=0.35 + 0.15 * p)
    stranger(c, 540, 2500, 1.9, t, emotion="shock", look=0.0, arm_out=0.8, fade=0.15 + 0.1 * math.sin(t * 20) ** 2)
    c.restore(); beams(c, t, 1.0, y=1980, ty=1450); vignette(c, 0.5, (0.05, 0.02, 0.12))


def shot_light(c, t, p):
    c.save(); ac(c, 1.0, 540, 900)
    night(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="smile", look=0.4, arm_out=0.6)
    c.restore(); glow(c, 760, 700, 260, WARM, 0.25 * sm(p)); vignette(c, 0.55)


def shot_lot(c, t, p):
    c.save(); ac(c, 1.0, 540, 900)
    night(c, t)
    stark(c, 540, 2600, 2.1, t, emotion="smile", arm_out=1.0)
    c.restore(); vignette(c, 0.55)


def shot_torches(c, t, p):
    # the town's shadows march in; people raise lights one by one
    c.save(); ac(c, lerp(1.0, 1.1, sm(p)), 540, 1150)
    night(c, t)
    shadow_crowd(c, t, y=1600, s=0.5, n=8, walk=1.0, drift=lerp(-220, 60, p), a=0.8, x0=40, dx=150)
    for i, (k, x) in enumerate([("villager", 140), ("teacher", 340), ("meera", 540), ("stark", 740), ("mayor", 940)]):
        ch(c, x, 1900 + (i % 2) * 20, 0.62, t, k, emotion="smile", arm_out=1.0)
        kk = sm(max(0, min(1, (p - 0.1 - 0.12 * i) / 0.15)))
        glow(c, x + 70, 1480, 140, WARM, 0.7 * kk)
        c.set_source_rgba(1, 1, 0.95, kk); c.arc(x + 70, 1480, 14, 0, 7); c.fill()
    c.restore(); vignette(c, 0.5)


def shot_lit(c, t, p):
    c.save(); ac(c, lerp(1.0, 1.2, sm(p)), 540, 1250)
    alley(c, t, gold=True, light=0.2 + 0.5 * sm(p))
    stranger(c, 540, 1500, 0.55, t, emotion="shock", look=0.0, fade=0.2 + 0.2 * p)
    c.restore(); beams(c, t, sm(p * 1.5)); vignette(c, 0.5, (0.05, 0.02, 0.12))


def shot_shrink(c, t, p):
    c.save(); ac(c, 1.0, 540, 1200)
    alley(c, t, gold=True, light=0.6)
    k = sm(min(1, p / 0.85))
    S.standing_shadow(c, 540, 1600, 0.9 * (1 - 0.65 * k), "stranger", t, a=0.95)
    c.restore(); beams(c, t, 1.0)
    if p > 0.85: tint(c, (1, 0.98, 0.9), 0.8 * (1 - (p - 0.85) / 0.15))
    vignette(c, 0.45, (0.05, 0.02, 0.12))


def shot_home(c, t, p):
    # the little shadow slides across the square and joins the old man's feet
    c.save(); ac(c, lerp(1.05, 1.2, sm(p)), 540, 1350)
    town(c, t)
    oldman(c, 420, 1800, 0.78, t, emotion="shock" if p < 0.7 else "smile", look=1.0)
    k = sm(min(1, p / 0.8))
    if k < 1: S.standing_shadow(c, lerp(980, 560, k), 1800, 0.5, "oldman", t, a=0.85, walk=1.0)
    else: flat_shadow(c, 420, 1800, 0.78, "oldman", t, a=0.45)
    c.restore(); vignette(c, 0.4)


def shot_friend(c, t, p):
    c.save(); ac(c, 1.0, 540, 900)
    town(c, t)
    oldman(c, 540, 2600, 2.1, t, emotion="smile", look=0.3)
    c.restore(); glow(c, 540, 900, 500, WARM, 0.2); vignette(c, 0.4)


def shot_gold(c, t, p):
    c.save(); ac(c, lerp(1.1, 1.0, sm(p)), 540, 1250)
    town(c, t)
    for x, k in ((260, "meera"), (540, "oldman"), (820, "stark")):
        flat_shadow(c, x, 1830, 0.72, k, t, a=0.42)
        ch(c, x, 1830, 0.72, t, k, emotion="smile", arm_out=1.0)
    c.restore()
    S.fx_sparkles(c, p, t, box=(0, 300, 1080, 1300))
    vignette(c, 0.35)


def shot_end(c, t, p):
    c.save(); ac(c, 1.0, 540, 1250); town(c, t)
    for x, k in ((330, "meera"), (750, "stark")):
        flat_shadow(c, x, 1830, 0.72, k, t, a=0.42); ch(c, x, 1830, 0.72, t, k, emotion="smile", arm_out=1.0)
    c.restore(); vignette(c, 0.4)
    end_q(c, t, p, "SAY HI TO YOUR SHADOW!", "THE END", "COMMENT BELOW!", follow="Follow for a new story every day", art=art_shadow)


K.SHOTS.update(no=shot_no, light=shot_light, lot=shot_lot, torches=shot_torches, lit=shot_lit, shrink=shot_shrink,
               home=shot_home, friend=shot_friend, gold=shot_gold, end=shot_end)
K.HARD_CUTS |= {"light", "lot", "lit", "home", "friend"}
K.KEY |= {"light!", "darkness!", "light.", "lot", "torches,", "town", "nowhere", "hide.", "shrank,", "shadow", "home,", "fifty",
          "friend.", "gold", "good", "morning", "hi", "today?"}
K.HOOK = ("SHADOW STRIKE", "FINAL PART", 0.3, 2.2)
subs_until_card("end", 0.5)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone
        sr = K.SR
        cues = [(0.0, fx_thud(sr), 0.7), (0.0, fx_drone(sr, 2.5), 0.5)]
        cues += [(T("light")["start"] - 0.1, fx_whoosh(sr, 0.4), 0.4), (T("lot")["start"] + 0.9, fx_chime(sr, base=660.0), 0.4)]
        cues += [(T("torches")["start"] + 0.5 + 0.45 * i, K.noise(0.06, 2000, 6000, 40 + i), 0.35) for i in range(5)]
        cues += [(T("lit")["start"], fx_whoosh(sr, 0.8), 0.5), (T("shrink")["start"] + 0.2, fx_rise(sr, 2.6), 0.4)]
        cues += [(T("shrink")["end"] - 0.3, fx_chime(sr), 0.5), (T("friend")["start"] + 0.4, fx_chime(sr, base=880.0), 0.3)]
        cues += [(T("gold")["start"] + 0.3 * i, fx_chime(sr, dur=0.4, base=880 + 80 * i), 0.18) for i in range(6)]
        cues += [(T("end")["start"] + 1.2, fx_chime(sr), 0.5)]
        music = [("suspense", 23, 0, T("torches")["start"], 1.0), ("magic", 7, T("torches")["start"] - 0.3, T("home")["start"], 0.9),
                 ("sad", 5, T("home")["start"] - 0.3, T("gold")["start"], 0.8), ("magic", 9, T("gold")["start"] - 0.3, K.TOTAL, 0.9)]
        K.mix(music, cues, amb="town", amb_quiet=("no", "lit", "shrink"), out_name="shadow-strike-p5-v3.mp4")
    else:
        K.main()
