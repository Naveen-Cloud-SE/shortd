"""The Minute Thief, Part 2 (run), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-minute-thief/source")
from v3common import *

K.init("/home/claude/cine/mt2")
T = K.T


def street(c, t, scroll=0.0):
    c.save(); c.translate(-scroll % 400 - 200, 0); c.scale(1.0, 1.0)
    town_night(c, t, minutes=6 * 60 - 9, jitter=1.0)
    c.restore()


def shot_door(c, t, p):
    # the shop door swings open; Kaal's long shadow; he looms in warm backlight
    c.save(); shake(c, t, 0.15, 6); cam(c, lerp(1.25, 1.05, sm(p)), 540, 900)
    shop_in(c, t, dim=0.4)
    glow(c, 540, 700, 800, JAR, 0.4)
    kaal(c, 540, 2550, 2.0, t, emotion="neutral", look=0.0, arm_out=0.4)
    c.restore(); vignette(c, 0.6)


def shot_run(c, t, p):
    # tracking: both kids sprint down the night street, speed lines
    c.save(); cam(c, 1.05, 540, 1150)
    town_night(c, t)
    c.restore()
    bob = abs(math.sin(t * 13)) * 20
    c.save(); cam(c, 1.05, 540, 1150)
    stark(c, 420, 1950 - bob, 1.05, t, emotion="shock", look=0.8, walk=1.8, sweat=0.8)
    meera(c, 680, 1960 - abs(math.sin(t * 13 + 1)) * 20, 1.03, t, emotion="shock", look=0.8, walk=1.8)
    c.restore()
    for i in range(8):
        y = 700 + 120 * i; x0 = 300 - ((t * 1500 + i * 280) % 700)
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(7); c.move_to(x0, y); c.line_to(x0 + 180, y); c.stroke()
    vignette(c, 0.45)


def shot_run2(c, t, p):
    c.save(); shake(c, t, T("run2")["start"], 5); cam(c, 1.0, 540, 900)
    town_night(c, t)
    meera(c, 540, 2600 - abs(math.sin(t * 13)) * 30, 2.1, t, emotion="shock", look=-0.8, walk=1.5, sweat=0.8)
    c.restore(); vignette(c, 0.5)


def shot_ticks(c, t, p):
    # clocks in every window tick louder: ripple rings pulse from each clock
    c.save(); cam(c, lerp(1.0, 1.2, sm(p)), 540, 900)
    town_night(c, t, jitter=3.0)
    for i, (x, y) in enumerate([(540, 550), (180, 1000), (900, 980), (300, 1250), (780, 1260)]):
        M.clock_face(c, x, y, 70 if i else 0.1, 6 * 60 + t * 20, t=t)
        r = 80 + ((t * 2 + i * 0.3) % 1) * 160
        c.set_source_rgba(1, 0.9, 0.5, 0.7 * (1 - (r - 80) / 160)); c.set_line_width(6); c.arc(x, y, r, 0, 7); c.stroke()
    c.restore(); tint(c, (0.3, 0.05, 0.25), 0.15 + 0.1 * max(0, math.sin(t * 12))); vignette(c, 0.55)


def shot_home(c, t, p):
    # they burst through Stark's front door and slam it
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 960)
    M.wood_door(c, t)
    grade(c, top=(0.85, 0.80, 1.0), mid=(1.0, 0.9, 0.85), low=(1.0, 0.85, 0.75))
    stark(c, 330, 2000, 1.1, t, emotion="shock", look=0.8, sweat=1.0)
    meera(c, 760, 2010, 1.08, t, emotion="shock", look=-0.8, sweat=0.6)
    c.restore(); vignette(c, 0.4)


def shot_safe(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    M.wood_door(c, t)
    grade(c, top=(0.85, 0.80, 1.0), mid=(1.0, 0.9, 0.85), low=(1.0, 0.85, 0.75))
    stark(c, 540, 2600, 2.1, t, emotion="smile", look=-0.3, sweat=0.6)
    c.restore(); vignette(c, 0.35)


def shot_gone(c, t, p):
    # morning: an empty wrist; a ghostly outline where the watch was
    c.set_source_rgb(1, 0.92, 0.75); c.paint()
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 960)
    town_day(c, t, minutes=6 * 60 + 20)
    c.restore()
    tint(c, (0.1, 0.05, 0.15), 0.25)
    glow(c, 540, 1000, 500, (1, 0.95, 0.8), 0.45)
    M.wrist(c, 540, 1000, 2.0, t, 6 * 60, watch=False)
    c.set_source_rgba(1, 1, 1, 0.6 * (0.6 + 0.4 * math.sin(t * 4))); c.set_line_width(6); c.set_dash([18, 12])
    c.arc(540, 1000, 120, 0, 7); c.stroke(); c.set_dash([])
    ftext(c, "?", 540, 1000, 160, font="Luckiest Guy", fill=(1, 0.35, 0.35), stroke=(0.25, 0.05, 0.1), sw=16, a=sm((p - 0.4) * 4))
    vignette(c, 0.45)


def shot_door2(c, t, p):
    c.save(); z, fx, fy = keys(p, [(0, 1.0, 540, 960), (1, 1.6, 540, 620)]); cam(c, z, fx, fy)
    M.wood_door(c, t, note_lines=["Come back", "tonight.", "Alone."], note_a=sm(p * 3))
    grade(c, top=(0.85, 0.80, 1.0), mid=(1.0, 0.9, 0.85), low=(1.0, 0.85, 0.75))
    c.restore(); vignette(c, 0.4)


def shot_note(c, t, p):
    # extreme close-up of the note; the words glow as Kaal's voice reads them
    c.set_source_rgb(0.2, 0.1, 0.08); c.paint()
    c.save(); cam(c, 2.4, 540, 620); M.wood_door(c, t, note_lines=["Come back", "tonight.", "Alone."]); c.restore()
    glow(c, 540, 960, 800, JAR, 0.15 + 0.2 * K.talk("kaal", t)); vignette(c, 0.65)


def shot_together(c, t, p):
    c.save(); cam(c, lerp(1.1, 1.0, sm(p)), 540, 1100)
    town_day(c, t, minutes=6 * 60 + 25)
    stark(c, 360, 1950, 1.1, t, emotion="neutral", look=0.7)
    meera(c, 720, 1960, 1.1, t, emotion="angry", look=-0.7, arm_out=0.6)
    c.restore(); vignette(c, 0.35)


def shot_tower(c, t, p):
    tower_cu(c, t, p, 5 * 60 + 48, jitter=3.0, z0=2.2, z1=2.7)
    tint(c, (0.4, 0.05, 0.15), 0.15); vignette(c, 0.55, (0.2, 0, 0.05))
    big_label(c, "-12 MIN", 1680, p, t0=0.3)


def shot_end(c, t, p):
    c.save(); cam(c, 1.3, 420, 1000); shop_out(c, t); c.restore(); vignette(c, 0.55)
    end_q(c, t, p, "SHOULD THEY GO BACK?", "PART 3", "TOMORROW!", art=art_clock)


K.SHOTS.update(door=shot_door, run=shot_run, run2=shot_run2, ticks=shot_ticks, home=shot_home, safe=shot_safe, gone=shot_gone,
               door2=shot_door2, note=shot_note, together=shot_together, tower=shot_tower, end=shot_end)
K.HARD_CUTS |= {"run", "home", "gone", "note", "tower"}
K.KEY |= {"children", "ran", "faster", "run!", "look", "tick", "louder", "safe", "gone", "note", "tonight", "alone", "together", "twelve", "back", "back?"}
K.HOOK = ("THE MINUTE THIEF", "PART 2", 0.5, 2.3)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        tick = K.tone(2000, 0.025, 0.5); tock = K.tone(1500, 0.025, 0.5)
        cues = [(0.05, fx_creak(sr, 1.0), 0.8), (0.2, fx_thud(sr), 0.5)]
        cues += [(T("run")["start"] - 0.2 + 0.2 * i, K.noise(0.05, 120, 1500, 40 + i), 0.5) for i in range(int((T("ticks")["start"] - T("run")["start"]) / 0.2))]
        cues += [(T("ticks")["start"] + 0.25 * i, tick if i % 2 == 0 else tock, 0.4 + 0.05 * i) for i in range(13)]
        cues += [(T("home")["start"] + 0.2, fx_thud(sr), 1.0), (T("gone")["start"] + 0.8, fx_drone(sr, 2.0), 0.4)]
        cues += [(T("door2")["start"] + 0.3, K.noise(0.2, 2000, 6000, 3), 0.4), (T("note")["start"] - 0.1, fx_thud(sr), 0.6)]
        cues += [(T("tower")["start"] - 0.1, fx_thud(sr), 0.8)] + [(T("tower")["start"] + 0.4 * i, tick, 0.6) for i in range(6)]
        cues += [(T("end")["start"] + 1.3, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("home")["start"], 1.0), ("bouncy", 8, T("home")["start"] - 0.3, T("gone")["start"], 0.7),
                 ("suspense", 23, T("gone")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", out_name="minute-thief-p2-v3.mp4")
    else:
        K.main()
