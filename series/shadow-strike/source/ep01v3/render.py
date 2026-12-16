"""Shadow Strike, Part 1 (the note), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/shadow-strike/source")
from v3common import *

K.init("/home/claude/cine/ss1")
T = K.T


def shot_nofollow(c, t, p):
    # Meera walks on; her shadow stays behind on the path
    c.save(); cam(c, lerp(1.1, 1.0, sm(p)), 540, 1150)
    home(c, t)
    x = lerp(380, 820, sm(p * 1.3))
    flat_shadow(c, 380, 1880, 1.0, "meera", t, a=0.5)
    meera(c, x, 1880, 1.0, t, emotion="smile", look=0.7, walk=1 if p < 0.75 else 0)
    c.restore(); vignette(c, 0.35)


def shot_why(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    home(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="shock", look=-0.8 if (t % 1.2) < 0.6 else -0.3)
    c.restore(); vignette(c, 0.4)


def shot_stood(c, t, p):
    # the flat shadow peels up off the ground into a standing figure and holds out a note
    k = sm(p * 1.5)
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1150)
    home(c, t)
    meera(c, 300, 1900, 1.0, t, emotion="shock", look=0.8)
    c.save(); c.translate(740, 1900); c.scale(1, max(0.08, k)); c.translate(-740, -1900)
    walking_shadow(c, 740, 1900, 1.0, "meera", t, a=0.92, arm_out=sm((p - 0.6) * 4))
    c.restore()
    if p > 0.6: note(c, 560, 1350, 0.25, ["We quit."], a=sm((p - 0.6) * 4))
    c.restore(); vignette(c, 0.4)


def shot_note(c, t, p):
    c.set_source_rgb(0.15, 0.1, 0.2); c.paint()
    c.save(); cam(c, 1.0, 540, 950); home(c, t); c.restore(); tint(c, (0.1, 0.05, 0.2), 0.45)
    note(c, 540, 900, lerp(0.9, 1.05, sm(p)), ["We quit.", "Nobody listens", "to shadows."], rot=-0.04 + 0.02 * math.sin(t))
    vignette(c, 0.5)


def shot_mine(c, t, p):
    c.save(); shake(c, t, T("mine")["start"], 6); cam(c, 1.0, 540, 900)
    town(c, t)
    stark(c, 540 + 30 * math.sin(t * 9) * (1 - p), 2600, 2.1, t, emotion="shock", look=0.0, arm_out=0.8, arm_l=0.8, sweat=1.0)
    c.restore(); vignette(c, 0.4)


def shot_walking(c, t, p):
    # wide street: shadows stride away while their people stand confused
    c.save(); cam(c, lerp(1.1, 1.0, sm(p)), 540, 1250)
    town(c, t)
    for i, kind in enumerate(["teacher", "dad", "mom", "villager"]):
        x = 140 + i * 260
        ch(c, x, 1900, 0.75, t, kind, who="none", emotion="shock", look=0.6)
        walking_shadow(c, x + 80 + 260 * sm(p * 1.2), 1880, 0.7, kind, t + i, a=0.9, walk=1.0)
    c.restore(); vignette(c, 0.35)


def shot_square(c, t, p):
    # the old square: a silent crowd of shadows, all eyes, camera drifts across
    c.save(); z, fx, fy = keys(p, [(0, 1.3, 300, 1350), (1, 1.3, 780, 1350)]); cam(c, z, fx, fy, slack=0)
    town(c, t, minutes=9 * 60)
    shadow_crowd(c, t, y=1700, s=0.62, n=9, x0=40, dx=125)
    c.restore(); tint(c, (0.15, 0.08, 0.3), 0.2); vignette(c, 0.45)


def shot_strike(c, t, p):
    c.save(); cam(c, 1.1, 540, 1050)
    town(c, t, minutes=9 * 60)
    shadow_crowd(c, t, y=1600, s=0.45, n=8)
    stark(c, 540, 2600, 2.1, t, emotion="angry", look=0.3)
    c.restore(); vignette(c, 0.4)
    for i, (x, y) in enumerate([(200, 700), (880, 760)]):  # protest signs held by shadows
        c.save(); c.translate(x, y + 10 * math.sin(t * 3 + i)); c.rotate(-0.08 + 0.16 * i)
        c.set_source_rgb(*SH); c.rectangle(-8, 0, 16, 260); c.fill(); c.set_source_rgb(0.95, 0.93, 1)
        from shortkit import rrect
        rrect(c, -130, -110, 260, 120, 12); c.fill()
        c.restore()
        ftext(c, ["ON STRIKE!", "LISTEN!"][i], x, y - 50, 44, font="Luckiest Guy", fill=SH, stroke=(1, 1, 1), sw=4, shadow=False)


def shot_bank(c, t, p):
    # one shadow lifts an arm; whip-pan to the bank, its door hanging open
    if p < 0.4:
        c.save(); cam(c, 1.6, 700, 1350, slack=0); town(c, t, minutes=9 * 60); shadow_crowd(c, t, y=1700, s=0.62, n=9, x0=40, dx=125)
        walking_shadow(c, 760, 1720, 0.7, "dad", t, a=0.95, arm_out=sm(p * 6)); c.restore()
    else:
        c.save(); cam(c, lerp(1.0, 1.25, sm((p - 0.4) / 0.6)), 540, 1100)
        bank(c, t, open_k=1.0)
        glow(c, 540, 1100, 300, (1, 0.8, 0.4), 0.35)
        c.restore()
        if p < 0.48: K.flash(c, p, 0.4, col=(1, 1, 1), dur=0.08, a=0.7)
    vignette(c, 0.45)
    ftext(c, "WIDE OPEN...", W / 2, 1680, 90, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.1, 0.4), sw=14, a=sm((p - 0.6) * 4))


def shot_end(c, t, p):
    c.save(); cam(c, 1.25, 540, 1100); bank(c, t, open_k=1.0); flat_shadow(c, 540, 1500, 0.7, "stranger", t, a=0.4); c.restore(); vignette(c, 0.5)
    end_q(c, t, p, "WHAT DID THEY SEE?", "PART 2", "TOMORROW!", art=art_shadow)


K.SHOTS.update(nofollow=shot_nofollow, why=shot_why, stood=shot_stood, note=shot_note, mine=shot_mine, walking=shot_walking,
               square=shot_square, strike=shot_strike, bank=shot_bank, end=shot_end)
K.HARD_CUTS |= {"why", "note", "mine", "square"}
K.KEY |= {"shadow", "shadow's", "moving?", "note", "quit", "listens", "gone!", "away", "silent", "strike?", "strike", "bank", "open", "shadows", "see"}
K.HOOK = ("SHADOW STRIKE", "PART 1", 0.6, 2.6)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        cues = [(0.3, fx_drone(sr, 2.0), 0.3), (T("why")["start"] - 0.1, fx_boing(sr), 0.3)]
        cues += [(T("stood")["start"] + 0.2, fx_rise(sr, 1.5), 0.6), (T("stood")["start"] + 1.9, K.noise(0.3, 1500, 5000, 2), 0.4)]
        cues += [(T("note")["start"] - 0.1, K.noise(0.25, 1000, 5000, 5), 0.5)]
        cues += [(T("walking")["start"] + 0.25 * i, K.noise(0.04, 100, 800, 50 + i), 0.4) for i in range(12)]
        cues += [(T("square")["start"], fx_drone(sr, 3.0), 0.5), (T("bank")["start"] + 1.4, fx_whoosh(sr, 0.5), 0.7), (T("bank")["start"] + 1.6, fx_creak(sr, 1.4), 0.6)]
        cues += [(T("end")["start"] + 1.3, fx_chime(sr), 0.5)]
        music = [("bouncy", 8, 0, T("stood")["start"], 0.8), ("suspense", 13, T("stood")["start"] - 0.3, T("mine")["start"], 0.9),
                 ("bouncy", 21, T("mine")["start"] - 0.3, T("square")["start"], 0.8), ("suspense", 23, T("square")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", out_name="shadow-strike-p1-v3.mp4")
    else:
        K.main()
