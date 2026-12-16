"""The Minute Thief, Part 1, v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-minute-thief/source")
from v3common import *

K.init("/home/claude/cine/mt1")
T = K.T
STARK_WHO[0] = "kabir"


def shot_tower(c, t, p):
    # extreme close on the tower clock, minute hand jittering, then a red "-3 MIN"
    tower_cu(c, t, p, 5 * 60 + 57, jitter=2.0, z0=2.6, z1=2.2)
    vignette(c, 0.45)
    big_label(c, "-3 MIN", 1680, p, t0=0.45)


def shot_noticed(c, t, p):
    c.save(); cam(c, lerp(1.15, 1.0, sm(p)), 540, 1150)
    town_day(c, t)
    stark(c, lerp(-80, 420, sm(p * 1.6)), 1950, 1.2, t, emotion="neutral", look=0.6, walk=1 if p < 0.6 else 0)
    c.restore(); vignette(c, 0.35)


def shot_watch(c, t, p):
    # split: wristwatch says 6:00, tower says 5:57
    c.set_source_rgb(0.1, 0.08, 0.15); c.paint()
    c.save(); c.rectangle(0, 0, W, H / 2); c.clip()
    c.save(); c.translate(0, -300); town_day(c, t); c.restore()
    glow(c, 540, 560, 420, (1, 0.95, 0.8), 0.5)
    M.wrist(c, 540, 600, 1.5, t, 6 * 60)
    c.restore()
    c.save(); c.rectangle(0, H / 2, W, H / 2); c.clip(); c.translate(0, H / 2 - 420)
    c.save(); cam(c, 2.0, W / 2, 590, slack=0); town_day(c, t, minutes=5 * 60 + 57, jitter=1.0); c.restore(); c.restore()
    c.set_source_rgb(1, 1, 1); c.rectangle(0, H / 2 - 4, W, 8); c.fill()
    ftext(c, "6:00", 860, 300, 90, font="Luckiest Guy", fill=(0.5, 1, 0.6), stroke=(0.05, 0.2, 0.1), sw=14)
    ftext(c, "5:57", 860, 1100, 90, font="Luckiest Guy", fill=(1, 0.35, 0.35), stroke=(0.25, 0.05, 0.1), sw=14, a=sm((p - 0.4) * 4))


def shot_tired(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    town_day(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="smile", look=0.6)
    c.restore(); vignette(c, 0.35)


def shot_next(c, t, p):
    tower_cu(c, t, p, 5 * 60 + 54 - 3 * sm(p), jitter=3.0, z0=2.3, z1=2.6)
    tint(c, (0.4, 0.1, 0.2), 0.15); vignette(c, 0.55, (0.2, 0, 0.05))
    big_label(c, "-6 MIN", 1680, p, t0=0.3)


def shot_flowers(c, t, p):
    # flowers droop in fast-forward; the sun races across
    c.save(); cam(c, 1.6, 540, 1330, slack=0)
    town_day(c, t * 3, wilt=sm(p * 1.2))
    c.restore()
    tint(c, (0.5, 0.35, 0.2), 0.12 * sm(p)); vignette(c, 0.45)


def shot_know(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 900)
    town_day(c, t, wilt=1)
    stark(c, 540, 2600, 2.1, t, emotion="angry" if p > 0.5 else "shock", look=0.3 * math.sin(t))
    c.restore(); vignette(c, 0.45)


def shot_shop(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1000)
    shop_out(c, t)
    c.restore(); vignette(c, 0.45)
    ftext(c, "MISTER KAAL", W / 2, 1650, 90, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.25, 0.1, 0.3), sw=14, a=sm((p - 0.3) * 4))


def shot_peek(c, t, p):
    # two heads rise into frame at the bottom of the window, eyes wide
    c.save(); cam(c, 1.3, 420, 1100)
    shop_out(c, t)
    rise = sm(p * 2)
    stark(c, 320, lerp(2500, 2150, rise), 1.1, t, emotion="shock", look=0.3)
    meera(c, 540, lerp(2520, 2170, rise), 1.1, t, emotion="shock", look=-0.2)
    c.restore(); vignette(c, 0.5)


def shot_jars(c, t, p):
    # through the glass: shelves of glowing jars; camera drifts across them
    c.save(); z, fx, fy = keys(p, [(0, 1.5, 300, 700), (1, 1.5, 780, 1000)]); cam(c, z, fx, fy, slack=0)
    shop_in(c, t)
    c.restore(); K.sparkles(c, W / 2, 900, t, n=40, rad=700, col=JAR, a=0.7); vignette(c, 0.4)


def shot_minutes(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    shop_out(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="shock", look=0.0)
    c.restore(); glow(c, 540, 900, 700, JAR, 0.3); vignette(c, 0.45)


def shot_turn(c, t, p):
    # Kaal at his bench turns his head, eyes glinting, straight at camera
    c.save(); shake(c, t, T("turn")["start"] + 1.2, 6); cam(c, lerp(1.0, 1.35, sm(p)), 540, 900)
    shop_in(c, t, dim=0.35)
    kaal(c, 540, 2550, 2.0, t, emotion="neutral", look=lerp(-0.9, 0.0, sm((p - 0.3) * 3)))
    c.restore(); vignette(c, 0.65)


def shot_end(c, t, p):
    c.save(); cam(c, 1.3, 540, 820); shop_in(c, t, dim=0.5); kaal(c, 540, 2550, 2.0, t, emotion="neutral", look=0.0); c.restore(); vignette(c, 0.7)
    end_q(c, t, p, "IS HE A THIEF?", "PART 2", "TOMORROW!", art=art_clock)


K.SHOTS.update(tower=shot_tower, noticed=shot_noticed, watch=shot_watch, tired=shot_tired, next=shot_next, flowers=shot_flowers, know=shot_know,
               shop=shot_shop, peek=shot_peek, jars=shot_jars, minutes=shot_minutes, turn=shot_turn, end=shot_end)
K.HARD_CUTS |= {"watch", "next", "shop", "jars", "turn"}
K.KEY |= {"three", "slow", "stark", "six", "five", "tired", "wilted", "stealing", "time", "kaal", "jars", "glowing", "minutes", "minutes?", "straight", "thief"}
K.HOOK = ("THE MINUTE THIEF", "PART 1", 0.4, 2.3)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        tick = K.tone(2000, 0.025, 0.5); tock = K.tone(1500, 0.025, 0.5)
        cues = [(0.1 + 0.5 * i, tick if i % 2 == 0 else tock, 0.5) for i in range(int(T("noticed")["start"] / 0.5))]
        cues += [(1.3, fx_thud(sr), 0.6), (T("watch")["start"] + 1.5, K.tone(880, 0.12, 0.25), 1.0)]
        cues += [(T("next")["start"] - 0.1, fx_thud(sr), 0.7)] + [(T("next")["start"] + 0.45 * i, tick, 0.6) for i in range(6)]
        cues += [(T("flowers")["start"] + 0.3, fx_drone(sr, 2.5), 0.4), (T("shop")["start"] - 0.1, fx_chime(sr, base=440.0), 0.4)]
        cues += [(T("jars")["start"] - 0.1, fx_chime(sr, base=880.0), 0.5), (T("jars")["start"] + 1.0, fx_rise(sr, 2.0), 0.4)]
        cues += [(T("turn")["start"] + 1.1, fx_thud(sr), 0.9), (T("turn")["start"] + 1.0, fx_drone(sr, 3.5), 0.6), (T("end")["start"] + 1.4, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("tired")["start"], 0.9), ("bouncy", 8, T("tired")["start"] - 0.3, T("next")["start"], 0.8),
                 ("suspense", 23, T("next")["start"] - 0.3, T("jars")["start"], 1.0), ("magic", 17, T("jars")["start"] - 0.3, T("turn")["start"], 1.0),
                 ("suspense", 41, T("turn")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", amb_quiet=("jars", "turn", "end"), out_name="minute-thief-p1-v3.mp4")
    else:
        K.main()
