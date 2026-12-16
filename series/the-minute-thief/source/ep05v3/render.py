"""The Minute Thief, Part 5 (the gift of time), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-minute-thief/source")
from v3common import *

K.init("/home/claude/cine/mt5")
T = K.T
WAKE = T("wake")["start"]


def frost(c, t, a=1.0):
    tint(c, (0.55, 0.75, 1.0), 0.18 * a)


def square(c, t, frozen=0.0, wilt=0.0, minutes=5 * 60 + 40, z=1.0, fx=540, fy=1000, crowd_emo="neutral", look=0.0):
    c.save(); cam(c, z, fx, fy)
    town_day(c, t, minutes=minutes, wilt=wilt)
    M.crowd(c, t, 1880, 0.7, frozen=frozen, emo=crowd_emo, look=look)
    c.restore()
    if frozen > 0: frost(c, t, frozen)


def shot_bell(c, t, p):
    # Stark at the top of the tower hauls the rope; the bell swings; rings of light
    c.save(); shake(c, t, 0.8, 8); cam(c, 2.2, W / 2, 560, slack=0)
    town_night(c, t, minutes=12 * 60 - 1, jitter=2)
    c.restore()
    M.bell_rings(c, W / 2, 900, t, sm(p * 2))
    c.save(); cam(c, 1.0, 540, 900); stark(c, 830, 2350, 1.3, t, emotion="angry", look=0.0, arm_out=0.5 + 0.5 * math.sin(t * 8), arm_l=0.5 + 0.5 * math.cos(t * 8)); c.restore()
    vignette(c, 0.45)


def shot_wake(c, t, p):
    k = sm(p * 1.5)
    square(c, t, frozen=1 - k, wilt=1, z=lerp(1.15, 1.0, sm(p)), crowd_emo="shock")
    r = sm(min(1, p * 1.4)) * 2300
    c.set_source_rgba(1, 0.85, 0.45, 0.8 * (1 - min(1, p * 1.4))); c.set_line_width(40); c.arc(540, 600, r, 0, 7); c.stroke()
    vignette(c, 0.35)


def shot_confess(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.06, sm(p)), 540, 900)
    town_day(c, t, minutes=5 * 60 + 40, wilt=1)
    kaal(c, 540, 2550, 2.0, t, emotion="sad", look=0.0, arm_out=0.3)
    c.restore(); vignette(c, 0.45)


def shot_silence(c, t, p):
    # crowd stares; slow push; the teacher steps forward from the line
    square(c, t, wilt=1, z=lerp(1.0, 1.25, sm(p)), fy=1500, crowd_emo="neutral", look=0.01)
    c.save(); cam(c, lerp(1.0, 1.25, sm(p)), 540, 1500)
    teacher(c, 540, lerp(1900, 1990, sm((p - 0.5) * 2)), lerp(0.75, 0.95, sm((p - 0.5) * 2)), t, emotion="neutral", look=0.0)
    c.restore(); vignette(c, 0.45)


def shot_give(c, t, p):
    # the teacher holds out a glowing minute in her palm
    c.save(); cam(c, 1.0, 540, 900)
    town_day(c, t, wilt=1)
    teacher(c, 540, 2600, 2.1, t, emotion="smile", look=0.2, arm_out=1.0)
    hx, hy = K.hand_r(540, 2600, 2.1, 1.0)
    glow(c, hx, hy - 50, 220, JAR, 0.8); glow(c, hx, hy - 50, 50, (1, 1, 0.85), 1)
    c.restore(); K.sparkles(c, hx, hy - 50, t, n=20, rad=200, col=JAR, a=0.8); vignette(c, 0.4)


def shot_another(c, t, p):
    # one by one, hands raise with glowing minutes along the crowd
    square(c, t, wilt=1, z=1.25, fy=1500, crowd_emo="smile", look=0.01)
    c.save(); cam(c, 1.25, 540, 1500)
    for i in range(7):
        k = sm((p - i * 0.1) * 5)
        if k > 0: x = 60 + i * 160; glow(c, x + 60, 1880 - 560 * 0.7 - 120 * k, 60, JAR, 0.9 * k)
    c.restore(); vignette(c, 0.35)


def shot_sky(c, t, p):
    # thousands of golden minutes rise like fireflies over the town
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, lerp(1200, 800, sm(p)))
    town_night(c, t, minutes=12 * 60, jitter=0)
    c.restore()
    for i in range(120):
        ph = ((t - T("sky")["start"]) * 0.2 + (i * 0.618) % 1) % 1
        x = (i * 89) % W + 40 * math.sin(t + i); y = lerp(1900, -100, ph)
        glow(c, x, y, 18 + i % 10, JAR, 0.9 * math.sin(math.pi * ph))
    vignette(c, 0.35)


def shot_fixed(c, t, p):
    # timelapse: the tower clock spins right; flowers spring back up
    k = sm(p * 1.3)
    c.save(); cam(c, 1.0, 540, 1050)
    town_day(c, t, minutes=5 * 60 + 40 + 20 * k, wilt=1 - k)
    c.restore(); K.sparkles(c, 540, 1400, t, n=40, rad=500, col=(1, 0.9, 0.6), a=k); vignette(c, 0.3)


def shot_sun(c, t, p):
    # Tara steps out of the doorway into sunlight
    c.save(); cam(c, lerp(1.1, 1.0, sm(p)), 540, 1100)
    town_day(c, t, minutes=6 * 60)
    glow(c, 860, 260, 900, (1, 0.9, 0.55), 0.45)
    tara(c, lerp(300, 540, sm(p * 1.5)), 1950, 1.15, t, emotion="smile", look=0.4, walk=1 if p < 0.65 else 0)
    c.restore(); K.sparkles(c, 540, 1300, t, n=30, rad=500, col=(1, 0.9, 0.6), a=0.7); vignette(c, 0.3)


def shot_thanks(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    town_day(c, t, minutes=6 * 60)
    tara(c, 540, 2600, 2.1, t, emotion="smile", look=0.0, arm_out=0.8 + 0.2 * math.sin(t * 7), arm_l=0.8 + 0.2 * math.cos(t * 7))
    c.restore(); vignette(c, 0.3)


def shot_watch(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1250)
    M.table_watch(c, t, note=True)
    grade(c, top=(0.95, 0.85, 1.0), mid=(1.0, 0.92, 0.85), low=(1.0, 0.88, 0.75))
    c.restore(); vignette(c, 0.35)


def shot_note(c, t, p):
    c.save(); cam(c, 2.0, 760, 1320)
    M.table_watch(c, t, note=True)
    c.restore(); glow(c, 540, 960, 700, (1, 0.9, 0.6), 0.15 + 0.15 * K.talk("kaal", t)); vignette(c, 0.45)


def art_end(c, t):
    for i in range(12):
        ph = (t * 0.3 + i / 12) % 1; glow(c, -250 + i * 45, lerp(700, 0, ph), 22, JAR, 0.9 * math.sin(math.pi * ph))
    M.clock_face(c, 0, 300, 160, 6 * 60 + t * 2, t=t)


def shot_end(c, t, p):
    c.save(); cam(c, 1.0, 540, 1050); town_day(c, t, minutes=6 * 60); c.restore(); vignette(c, 0.35)
    end_q(c, t, p, "WHO WOULD YOU GIVE A MINUTE?", "NEW STORY", "TOMORROW!", follow="Follow Beyond Fiction TV", art=art_end, split=0.6)


K.SHOTS.update(bell=shot_bell, wake=shot_wake, confess=shot_confess, silence=shot_silence, give=shot_give, another=shot_another, sky=shot_sky,
               fixed=shot_fixed, sun=shot_sun, thanks=shot_thanks, watch=shot_watch, note=shot_note, end=shot_end)
K.HARD_CUTS |= {"wake", "give", "sky", "watch"}
K.KEY |= {"bell", "woke", "sorry", "needed", "teacher", "given", "another", "whole", "golden", "fireflies", "fixed", "bloomed", "sunlight", "thank", "watch", "noticing", "one", "minute", "you"}
K.HOOK = ("THE MINUTE THIEF", "FINAL PART", 0.4, 2.4)
subs_until_card("end", 0.6)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        import numpy as np
        sr = K.SR
        def bell(base=196.0, dur=2.0):
            tt = np.arange(int(dur * sr)) / sr; x = np.zeros_like(tt)
            for f, a, d in ((base, 1, 1.2), (base * 2.0, 0.6, 1.8), (base * 2.4, 0.4, 2.5), (base * 3.0, 0.25, 3.2)): x += a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d)
            return x / 2.2
        cues = [(0.3 + 0.8 * i, bell(), 0.7) for i in range(4)]
        cues += [(WAKE - 0.1, fx_whoosh(sr, 1.0), 0.6), (WAKE + 0.3, fx_rise(sr, 1.0), 0.4)]
        cues += [(T("give")["start"] + 0.2, fx_chime(sr, base=880.0), 0.6)] + [(T("another")["start"] + 0.3 * i, fx_chime(sr, dur=0.6, base=880 + 60 * i), 0.25) for i in range(7)]
        cues += [(T("sky")["start"] + 0.2, fx_rise(sr, 3.5), 0.5)] + [(T("sky")["start"] + 0.4 * i, fx_chime(sr, dur=0.8, base=1046.5 + 90 * (i % 5)), 0.12) for i in range(9)]
        cues += [(T("fixed")["start"] + 0.12 * i, K.tone(2000, 0.02, 0.4), 1.0) for i in range(20)]
        cues += [(T("thanks")["start"] - 0.2, fx_chime(sr), 0.5), (T("note")["start"] + 2.5, fx_chime(sr, base=880.0), 0.5), (T("end")["start"] + 1.4, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("give")["start"], 0.9), ("magic", 17, T("give")["start"] - 0.3, T("watch")["start"], 1.0),
                 ("sad", 5, T("watch")["start"] - 0.3, T("end")["start"], 0.8), ("magic", 4, T("end")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", out_name="minute-thief-p5-v3.mp4")
    else:
        K.main()
