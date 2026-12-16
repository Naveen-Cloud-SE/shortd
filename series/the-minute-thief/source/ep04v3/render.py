"""The Minute Thief, Part 4 (frozen), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-minute-thief/source")
from v3common import *

K.init("/home/claude/cine/mt4")
T = K.T
FREEZE = T("frozen")["start"] - 0.2


def frost(c, t, a=1.0):
    tint(c, (0.55, 0.75, 1.0), 0.18 * a)
    for i in range(36):
        x = (i * 157) % W; y = (i * 263) % 1600
        al = a * (0.25 + 0.35 * max(0, math.sin(t * 2.2 + i * 1.3)))
        c.set_source_rgba(0.85, 0.96, 1.0, al); c.set_line_width(2.5)
        c.move_to(x - 8, y); c.line_to(x + 8, y); c.move_to(x, y - 8); c.line_to(x, y + 8); c.stroke()


def shot_burst(c, t, p):
    # CRACK: jars shatter, a storm of golden minutes fills the shop
    c.save(); shake(c, t, 0.15, 16); cam(c, lerp(1.2, 1.0, sm(p)), 540, 900)
    shop_in(c, t, dim=0.3)
    k = sm(p * 1.3)
    for x, y in [(235, 560), (545, 840), (855, 560), (390, 1120), (700, 1120)]: jar_burst(c, t, x, y, k, n=18)
    c.restore(); vignette(c, 0.45)
    K.flash(c, t, 0.15, col=(1, 0.95, 0.7), dur=0.2, a=0.8)


def town_frozen(c, t, z=1.0, fx=540, fy=1000):
    c.save(); cam(c, z, fx, fy)
    town_day(c, FREEZE, minutes=5 * 60 + 47, gold=1)
    M.crowd(c, FREEZE, 1880, 0.7, frozen=1.0)
    c.restore()


def shot_frozen(c, t, p):
    town_frozen(c, t, z=lerp(1.25, 1.0, sm(p)), fy=lerp(1500, 1050, sm(p)))
    frost(c, t, sm((t - FREEZE) / 0.6))
    vignette(c, 0.4)
    k = (t - FREEZE) / 1.0
    if 0 < k < 1.1:
        r = sm(min(1, k)) * 2300; c.set_source_rgba(0.85, 0.95, 1.0, 0.75 * (1 - min(1, k))); c.set_line_width(36); c.arc(540, 1000, r, 0, 7); c.stroke()


def shot_stopped(c, t, p):
    town_frozen(c, t, z=1.0)
    frost(c, t)
    c.save(); cam(c, 1.0, 540, 900)
    stark(c, 540, 2600, 2.1, t, emotion="shock", look=-0.6 if (t % 1.0) < 0.5 else 0.6, arm_out=0.8, arm_l=0.8, sweat=1.0)
    c.restore(); vignette(c, 0.45)


def shot_light(c, t, p):
    # night-blue frozen street; one warm window glows upstairs
    c.save(); z, fx, fy = keys(p, [(0, 1.0, 540, 1000), (1, 1.8, 820, 1080)]); cam(c, z, fx, fy)
    town_night(c, FREEZE, minutes=12 * 60 + 1, jitter=0)
    glow(c, 820, 1080, 260, (1, 0.85, 0.45), 0.8); c.set_source_rgb(1, 0.88, 0.55); c.rectangle(790, 1045, 60, 70); c.fill()
    c.restore(); frost(c, t, 0.6); vignette(c, 0.5)


def shot_bed(c, t, p):
    c.save(); cam(c, lerp(1.1, 1.0, sm(p)), 540, 1150)
    tara_room(c, t)
    glow(c, 540, 1300, 700, (1, 0.85, 0.6), 0.3)
    M.tara_in_bed(c, 540, 1600, 0.8, t, emotion="neutral", look=0.0, talk=K.talk("tara", t))
    c.restore(); vignette(c, 0.4)


def shot_quiet(c, t, p):
    c.save(); cam(c, 1.6, 540, 1150, slack=0, clamp_y=True)
    tara_room(c, t)
    M.tara_in_bed(c, 540, 1600, 0.8, t, emotion="sad", look=0.4, talk=K.talk("tara", t))
    c.restore(); glow(c, 540, 900, 500, (1, 0.85, 0.6), 0.2); vignette(c, 0.45)


def shot_sorry(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 900)
    tara_room(c, t)
    kaal(c, 540, 2550, 2.0, t, emotion="cry", look=0.3, arm_out=0.4)
    c.restore(); glow(c, 900, 900, 600, (1, 0.85, 0.6), 0.25); vignette(c, 0.5)


def shot_real(c, t, p):
    c.save(); cam(c, 1.45, 540, 1150, slack=0, clamp_y=True)
    tara_room(c, t)
    M.tara_in_bed(c, 540, 1600, 0.8, t, emotion="smile" if p > 0.5 else "sad", look=0.2, talk=K.talk("tara", t))
    c.restore(); glow(c, 540, 1000, 600, (1, 0.85, 0.6), 0.3); vignette(c, 0.45)
    ftext(c, "REAL TIME", W / 2, 300, 100, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.35, 0.15, 0.35), sw=16, a=sm((p - 0.5) * 4))


def shot_cried(c, t, p):
    # wide: father kneels by the bed; warm lamp; a single golden minute floats up
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1200)
    tara_room(c, t)
    M.tara_in_bed(c, 470, 1600, 0.8, t, emotion="smile", look=0.6)
    kaal(c, 860, 2000, 1.0, t, emotion="cry", look=-0.6, arm_out=0.5)
    py = lerp(1400, 700, sm(p)); glow(c, 650, py, 60, JAR, 0.9)
    c.restore(); vignette(c, 0.45)


def shot_idea(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    tara_room(c, t)
    stark(c, 540, 2600, 2.1, t, emotion="smile", look=0.3, arm_out=sm(p * 3))
    c.restore(); M.bulb(c, 820, 520, 1.3, sm((p - 0.1) * 4)); vignette(c, 0.4)


def shot_town(c, t, p):
    town_frozen(c, t, z=lerp(1.0, 1.1, sm(p)))
    frost(c, t)
    c.save(); cam(c, 1.0, 540, 900)
    meera(c, 540, 2600, 2.1, t, emotion="angry", look=0.5, arm_out=0.6)
    c.restore(); vignette(c, 0.45)


def shot_end(c, t, p):
    town_frozen(c, t, z=1.05); frost(c, t)
    for i in range(14):
        ph = (t * 0.3 + i / 14) % 1; glow(c, 100 + i * 70, lerp(1600, 300, ph), 30, JAR, 0.8 * math.sin(math.pi * ph))
    vignette(c, 0.45)
    end_q(c, t, p, "WOULD YOU GIVE ONE MINUTE?", "FINAL PART", "TOMORROW!", art=art_clock)


K.SHOTS.update(burst=shot_burst, frozen=shot_frozen, stopped=shot_stopped, light=shot_light, bed=shot_bed, quiet=shot_quiet, sorry=shot_sorry,
               real=shot_real, cried=shot_cried, idea=shot_idea, town=shot_town, end=shot_end)
K.HARD_CUTS |= {"frozen", "light", "quiet", "idea"}
K.KEY |= {"crack!", "burst", "froze", "moving!", "stopped!", "upstairs", "tara", "quiet", "quiet?", "star", "stolen", "real", "cried", "give", "whole", "town", "midnight", "minute"}
K.HOOK = ("THE MINUTE THIEF", "PART 4", 0.5, 2.4)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        import numpy as np
        sr = K.SR
        def crack():
            tt = np.arange(int(0.35 * sr)) / sr
            return np.random.default_rng(3).standard_normal(len(tt)) * np.exp(-tt * 18) * (1 + 0.5 * np.sin(2 * np.pi * 3000 * tt))
        cues = [(0.1, crack(), 1.0), (0.15, fx_thud(sr), 0.8), (0.4, fx_rise(sr, 1.6), 0.6)] + [(0.3 + 0.1 * i, fx_chime(sr, dur=0.5, base=1046.5 + 120 * i), 0.15) for i in range(8)]
        cues += [(FREEZE, fx_whoosh(sr, 1.0), 0.9), (FREEZE + 0.1, fx_thud(sr), 0.8), (FREEZE + 0.4, fx_drone(sr, T("bed")["start"] - FREEZE), 0.4)]
        cues += [(T("light")["start"] + 1.2, fx_chime(sr, base=659.0), 0.4)]
        cues += [(T("idea")["start"] + 0.3, fx_chime(sr, base=880.0), 0.7), (T("idea")["start"] + 0.35, fx_boing(sr), 0.3)]
        cues += [(T("end")["start"] + 1.6, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("bed")["start"], 1.0), ("sad", 5, T("bed")["start"] - 0.3, T("idea")["start"], 1.0),
                 ("magic", 17, T("idea")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", amb_quiet=("frozen", "stopped", "light", "town", "end"), out_name="minute-thief-p4-v3.mp4")
    else:
        K.main()
