"""Shadow Strike, Part 3 (no shadow), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/shadow-strike/source")
from v3common import *
import shadowkit as S

K.init("/home/claude/cine/ss3")
T = K.T
KINDS = ["villager", "teacher", "mayor", "mom", "dad", "arjun"]


def square(c, t, z=1.0, fx=540, fy=1250, back=0.0):
    c.save(); cam(c, z, fx, fy)
    town(c, t, minutes=12 * 60)
    for i, k in enumerate(KINDS):
        x = 120 + i * 168
        if back > 0: flat_shadow(c, x, 1880, 0.72, k, t + i, a=0.5 * min(1, max(0, back * 6 - i)))
        ch(c, x, 1880, 0.72, t + i, k, who="none", emotion="smile" if back > 0.8 else "neutral", look=0.3 * math.sin(i))
    c.restore()


def shot_agree(c, t, p):
    # the shadow crowd nods; an hourglass "1 HOUR" appears
    c.save(); cam(c, lerp(1.25, 1.1, sm(p)), 540, 1350, slack=0)
    town(c, t, minutes=12 * 60)
    shadow_crowd(c, t, y=1700, s=0.62, n=9, x0=40, dx=125)
    c.restore(); tint(c, (0.15, 0.08, 0.3), 0.15); vignette(c, 0.45)
    ftext(c, "1 HOUR", W / 2, 1680, 120, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.1, 0.4), sw=16, a=sm((p - 0.5) * 4))


def shot_sun(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    town(c, t, minutes=12 * 60)
    stark(c, 540, 2600, 2.1, t, emotion="angry", look=0.0, arm_out=1.0)
    c.restore(); glow(c, 860, 260, 800, (1, 0.9, 0.5), 0.35); vignette(c, 0.35)


def shot_found(c, t, p):
    square(c, t, z=lerp(1.0, 1.1, sm(p)), back=p)
    vignette(c, 0.35)


def shot_baker(c, t, p):
    # quick cuts on three townsfolk greeting their returning shadows
    seg = min(2, int(p * 3))
    kind = ["villager", "teacher", "mayor"][seg]
    c.save(); cam(c, 1.0, 540, 1100)
    town(c, t, minutes=12 * 60)
    flat_shadow(c, 540, 2000, 1.2, kind, t, a=0.5)
    ch(c, 540, 2000, 1.2, t, kind, who="none", emotion="smile", look=0.0)
    c.restore(); vignette(c, 0.35)
    ftext(c, ["THE BAKER", "THE TEACHER", "THE MAYOR"][seg], W / 2, 330, 90, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.1, 0.4), sw=14)


def shot_who(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    town(c, t, minutes=12 * 60)
    meera(c, 540, 2600, 2.1, t, emotion="neutral", look=-0.7 if (t % 1.4) < 0.7 else 0.7)
    c.restore(); vignette(c, 0.4)


def shot_tall(c, t, p):
    # the crowd parts; the stranger steps out
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1150)
    town(c, t, minutes=12 * 60)
    for i, k in enumerate(KINDS):
        x = 120 + i * 168 + (-120 if i < 3 else 120) * sm(p * 2)
        flat_shadow(c, x, 1880, 0.72, k, t + i, a=0.5)
        ch(c, x, 1880, 0.72, t + i, k, who="none", emotion="shock", look=(0.8 if i < 3 else -0.8))
    stranger(c, 540, lerp(1900, 1950, sm(p)), lerp(0.85, 1.05, sm(p)), t, emotion="smile", look=0.0, fade=1 - sm(p * 2.5))
    c.restore(); tint(c, (0.2, 0.1, 0.35), 0.12); vignette(c, 0.45)


def shot_nothing(c, t, p):
    # tilt from his face down to the sunny ground: no shadow; a dashed outline where it should be
    c.save(); z, fx, fy = keys(p, [(0, 1.6, 540, 900), (0.4, 1.6, 540, 900), (1, 1.6, 600, 1750)]); cam(c, z, fx, fy, slack=0)
    town(c, t, minutes=12 * 60)
    stranger(c, 540, 1950, 1.05, t, emotion="smile", look=0.0)
    c.restore(); vignette(c, 0.45)
    if p > 0.6:
        a = sm((p - 0.6) * 4)
        c.set_source_rgba(1, 0.85, 0.3, 0.7 * a); c.set_line_width(7); c.set_dash([18, 12])
        c.save(); c.translate(700, 1250); c.scale(1, 0.3); c.arc(0, 0, 230, 0, 7); c.restore(); c.stroke(); c.set_dash([])
        ftext(c, "?", 720, 1230, 150, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.2, 0.1, 0.35), sw=16, a=a)


def shot_him(c, t, p):
    c.save(); shake(c, t, T("him")["start"], 8); cam(c, 1.0, 540, 900)
    town(c, t, minutes=12 * 60)
    stark(c, 540, 2600, 2.1, t, emotion="shock", look=0.6, arm_out=1.0, sweat=0.8)
    c.restore(); vignette(c, 0.4)


def shot_alley(c, t, p):
    # he smiles, turns and strolls into the dark alley mouth
    c.save(); cam(c, lerp(1.0, 1.3, sm(p)), 540, 1100, slack=0, clamp_y=True)
    alley(c, t, gold=False)
    y = lerp(1900, 1380, sm(p)); s = lerp(1.0, 0.45, sm(p))
    stranger(c, 540, y, s, t, emotion="smile", look=0.0, walk=1.0, fade=sm((p - 0.7) * 3))
    c.restore(); vignette(c, 0.55)


def shot_end(c, t, p):
    c.save(); cam(c, 1.3, 540, 1100, slack=0, clamp_y=True); alley(c, t, gold=False)
    for ex in (520, 560): glow(c, ex, 1050, 12, (1, 1, 1), 0.9)
    c.restore(); vignette(c, 0.6)
    end_q(c, t, p, "FOLLOW HIM?", "PART 4", "TOMORROW!", art=art_shadow)


K.SHOTS.update(agree=shot_agree, sun=shot_sun, found=shot_found, baker=shot_baker, who=shot_who, tall=shot_tall, nothing=shot_nothing,
               him=shot_him, alley=shot_alley, end=shot_end)
K.HARD_CUTS |= {"sun", "baker", "nothing", "him", "alley"}
K.KEY |= {"thief", "hour", "sunlight!", "shadow", "baker", "teacher", "mayor", "who", "tall", "coat", "nothing", "nothing.", "him!", "dark", "alley", "follow"}
K.HOOK = ("SHADOW STRIKE", "PART 3", 0.5, 2.4)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        cues = [(T("agree")["start"] + 2.3, fx_chime(sr, base=660.0), 0.4)]
        cues += [(T("found")["start"] + 0.4 * i, fx_chime(sr, dur=0.4, base=880 + 80 * i), 0.2) for i in range(6)]
        cues += [(T("baker")["start"] - 0.3 + 0.8 * i, fx_whoosh(sr, 0.3), 0.3) for i in range(3)]
        cues += [(T("tall")["start"] + 0.5, fx_drone(sr, 3.0), 0.5), (T("nothing")["start"] + 1.6, fx_thud(sr), 0.7), (T("nothing")["start"] + 1.7, K.tone(220, 1.2, 0.2, -60), 1.0)]
        cues += [(T("alley")["start"] + 0.4 * i, K.noise(0.05, 150, 1000, 70 + i), 0.3) for i in range(6)] + [(T("end")["start"] + 1.3, fx_chime(sr), 0.5)]
        music = [("magic", 7, 0, T("who")["start"], 0.8), ("suspense", 13, T("who")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", amb_quiet=("alley", "end"), out_name="shadow-strike-p3-v3.mp4")
    else:
        K.main()
