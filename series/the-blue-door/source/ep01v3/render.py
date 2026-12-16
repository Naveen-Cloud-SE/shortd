"""The Blue Door, Part 1, v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-blue-door/source")
from v3common import *

K.init("/home/claude/cine/bd1")
T = K.T


def shot_hook(c, t, p):
    # slow push down the street onto the glowing blue door; whispers of light
    c.save(); z, fx, fy = keys(p, [(0, 1.0, 540, 1000), (1, 1.45, 540, 1080)]); cam(c, z, fx, fy)
    golden_town(c, t, glowa=1.4)
    c.restore()
    dust(c, t, a=0.5, col=BLUE_L); vignette(c, 0.45)


def shot_intro(c, t, p):
    # low angle: Meera strides in, chin up
    c.save(); cam(c, lerp(1.25, 1.1, sm(p)), 540, 1150)
    golden_town(c, t)
    x = lerp(-100, 380, sm(p * 1.5))
    meera(c, x, 1950, 1.25, t, emotion="smile", look=0.7, walk=1.0 if p < 0.65 else 0)
    c.restore(); vignette(c, 0.35)


def shot_kabir(c, t, p):
    # Kabir skids in, panicking, arms flailing
    c.save(); shake(c, t, T("kabir")["start"], 6); cam(c, 1.05, 540, 1100)
    golden_town(c, t)
    meera(c, 330, 1880, 1.0, t, emotion="neutral", look=0.8)
    x = lerp(1250, 760, sm(p * 2.5))
    kabir(c, x, 1890, 1.0, t, emotion="shock", look=-0.8, arm_out=0.5 + 0.5 * math.sin(t * 12), arm_l=0.5 + 0.5 * math.cos(t * 12), walk=1.5 if p < 0.4 else 0, sweat=1.0)
    c.restore(); vignette(c, 0.35)


def shot_doors(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.06, sm(p)), 540, 900)
    golden_town(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="smile", look=-0.4)
    c.restore(); vignette(c, 0.35)


def shot_probably(c, t, p):
    # comedy punch-in: side-eye
    c.save(); cam(c, 1.18, 560, 830)
    golden_town(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="neutral", look=0.9)
    c.restore(); vignette(c, 0.35)


def shot_open(c, t, p):
    # the handle turns; gold light floods out; kids lit gold
    c.save(); shake(c, t, T("open")["start"] + 0.6, 8); cam(c, lerp(1.2, 1.0, sm(p)), 540, 1100)
    k = sm((p - 0.15) * 2)
    golden_town(c, t, door_open=k, glowa=1.5)
    for i in range(12):
        a = -math.pi / 2 + (i - 5.5) * 0.16
        c.set_source_rgba(1, 0.9, 0.5, 0.14 * k); c.move_to(540, 1100); c.line_to(540 + 1900 * math.cos(a - 0.04), 1100 + 1900 * math.sin(a - 0.04) * -1 * -1); c.line_to(540 + 1900 * math.cos(a + 0.04), 1100 + 1900 * math.sin(a + 0.04)); c.fill()
    glow(c, 540, 1100, 700 * k + 1, GOLD_L, 0.6 * k)
    meera(c, 330, 1900, 1.0, t, emotion="shock", look=0.6)
    kabir(c, 760, 1905, 0.98, t, emotion="shock", look=-0.6, sweat=0.6)
    c.restore(); gold_wash(c, k); vignette(c, 0.3)


def shot_room(c, t, p):
    # reveal: tilt up the towering shelves of lost things
    c.save(); z, fx, fy = keys(p, [(0, 1.3, 540, 1300), (1, 1.0, 540, 900)]); cam(c, z, fx, fy)
    room(c, t)
    meera(c, 360, 1800, 0.75, t, emotion="shock", look=0.3)
    kabir(c, 730, 1805, 0.73, t, emotion="shock", look=-0.3)
    c.restore(); K.sparkles(c, W / 2, 700, t, n=40, rad=600, col=GOLD_L, a=0.6); vignette(c, 0.3)


def shot_ball(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.06, sm(p)), 540, 900)
    room(c, t)
    kabir(c, 520, 2600, 2.1, t, emotion="smile", look=0.2, arm_out=1.0)
    hx, hy = K.hand_r(520, 2600, 2.1, 1.0)
    glow(c, hx, hy - 30, 220, GOLD_L, 0.5)
    item(c, "ball", hx, hy - 40, 2.2, t)
    c.restore(); K.sparkles(c, hx, hy, t, n=20, rad=220, col=GOLD_L, a=0.8); vignette(c, 0.3)


def shot_musicbox(c, t, p):
    # push in to the music box glowing on its shelf; notes float
    c.save(); z, fx, fy = keys(p, [(0, 1.0, 540, 950), (1, 1.6, 540, 1080)]); cam(c, z, fx, fy)
    room(c, t, dim=0.25)
    c.set_source_rgb(0.74, 0.50, 0.30); c.rectangle(300, 1160, 480, 36); c.fill()
    glow(c, 540, 1000, 420, GOLD_L, 0.6)
    music_box(c, 540, 1160, 1.2, t)
    c.restore(); vignette(c, 0.5)


def shot_cry(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.05, sm(p)), 540, 900)
    room(c, t, dim=0.2)
    meera(c, 540, 2600, 2.1, t, emotion="cry" if p > 0.3 else "sad", look=0.0, arm_out=0.6)
    hx, hy = K.hand_r(540, 2600, 2.1, 0.6)
    music_box(c, hx - 40, hy + 40, 0.9, t)
    c.restore(); vignette(c, 0.45)


def shot_closing(c, t, p):
    # from inside: the door swings shut behind them, the daylight wedge narrows
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1050)
    room(c, t, dim=0.15 + 0.35 * sm(p))
    door(c, 540, 1500, 1.1, t, open_k=1 - sm(p * 1.1), inside=True, glowa=1.2)
    meera(c, 230, 1950, 1.05, t, emotion="shock", look=0.8)
    kabir(c, 880, 1955, 1.03, t, emotion="shock", look=-0.8, sweat=0.7)
    c.restore(); vignette(c, 0.45)


def shot_locked(c, t, p):
    c.save(); shake(c, t, T("locked")["start"] - 0.2, 20); cam(c, 1.0, 540, 900)
    room(c, t, dim=0.55)
    door(c, 540, 1500, 1.1, t, open_k=0, inside=True, glowa=0.6)
    kabir(c, 540, 2600, 2.1, t, emotion="shock", look=0.0, arm_out=0.8, arm_l=0.8, sweat=1.0)
    c.restore(); vignette(c, 0.6)
    K.flash(c, t, T("locked")["start"] - 0.25)


def shot_twist(c, t, p):
    # darkness; two soft eyes open in the shelves
    c.set_source_rgb(0.03, 0.02, 0.08); c.paint()
    c.save(); cam(c, lerp(1.0, 1.25, sm(p)), 700, 700)
    room(c, t, dim=0.92)
    a = sm((p - 0.25) * 3)
    B.eyes(c, 760, 620, 1.4, a, t)
    glow(c, 760, 620, 260, (1, 0.8, 0.4), 0.25 * a)
    c.restore(); vignette(c, 0.7)


def shot_end(c, t, p):
    c.set_source_rgb(0.03, 0.02, 0.08); c.paint()
    c.save(); cam(c, 1.25, 700, 700); room(c, t, dim=0.92); B.eyes(c, 760, 620, 1.4, 1, t); c.restore(); vignette(c, 0.7)
    end_q(c, t, p, "WHO IS IT?", "PART 2", "TOMORROW!", art=art_door)


K.SHOTS.update(hook=shot_hook, intro=shot_intro, kabir=shot_kabir, doors=shot_doors, probably=shot_probably, open=shot_open, room=shot_room,
               ball=shot_ball, musicbox=shot_musicbox, cry=shot_cry, closing=shot_closing, locked=shot_locked, twist=shot_twist, end=shot_end)
K.HARD_CUTS |= {"intro", "probably", "open", "locked", "twist"}
K.KEY |= {"nobody", "blue", "door", "meera", "eats", "probably", "golden", "lost", "cricket", "ball", "music", "box", "mom", "forever", "close", "locked", "welcome", "home", "who"}
K.HOOK = ("THE BLUE DOOR", "PART 1", 1.0, 2.9)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        cues = [(0.1, fx_chime(sr, base=660.0), 0.5), (T("intro")["start"] - 0.25, fx_whoosh(sr, 0.5), 0.4)]
        cues += [(T("kabir")["start"] - 0.3 + 0.18 * i, K.noise(0.06, 150, 1500, 20 + i), 0.6) for i in range(5)]
        cues += [(T("probably")["start"] - 0.2, fx_boing(sr), 0.5)]
        cues += [(T("open")["start"] + 0.1, fx_creak(sr, 1.4), 0.8), (T("open")["start"] + 0.6, fx_rise(sr, 1.8), 0.7), (T("open")["start"] + 0.8, fx_chime(sr), 0.6)]
        cues += [(T("room")["start"] + 0.3, fx_chime(sr, base=880.0), 0.4), (T("ball")["start"] + 0.2, fx_boing(sr), 0.4)]
        cues += [(T("closing")["start"] + 0.2, fx_creak(sr, 2.4), 0.8), (T("locked")["start"] - 0.25, fx_thud(sr), 1.0)]
        cues += [(T("twist")["start"] - 0.2, fx_drone(sr, 3.5), 0.6), (T("twist")["start"] + 2.0, fx_chime(sr, base=440.0), 0.4)]
        cues += [(T("end")["start"] + 0.9, fx_chime(sr), 0.5)]
        music = [("magic", 7, 0, T("kabir")["start"], 0.9), ("bouncy", 8, T("kabir")["start"] - 0.3, T("open")["start"], 0.9),
                 ("magic", 17, T("open")["start"] - 0.3, T("musicbox")["start"], 1.0), ("sad", 5, T("musicbox")["start"] - 0.3, T("closing")["start"], 0.9),
                 ("suspense", 23, T("closing")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", amb_quiet=("musicbox", "cry", "twist", "end"), out_name="blue-door-p1-v3.mp4")
    else:
        K.main()
