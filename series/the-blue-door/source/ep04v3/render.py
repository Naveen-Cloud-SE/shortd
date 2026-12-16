"""The Blue Door, Part 4 (Mom's song), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-blue-door/source")
from v3common import *

K.init("/home/claude/cine/bd4")
T = K.T
SUN = T("sunrise")["start"] - 0.1


def box_macro(c, t, p, key_k=None, slow=1.0, dim=0.55, z=1.0):
    c.save(); cam(c, z, 540, 1150)
    room(c, t, dim=dim)
    c.set_source_rgb(0.74, 0.50, 0.30); c.rectangle(-300, 1160, W + 600, 40); c.fill()
    glow(c, 540, 1000, 420, GOLD_L, 0.55)
    music_box(c, 540, 1160, 2.3, t * slow, notes=slow > 0.2)
    if key_k is not None:
        ky = 1160 - 2.3 * 110 - 330 * key_k
        glow(c, 540, ky - 60, 260 + 200 * key_k, GOLD_L, 0.7)
        item(c, "key", 540, ky, 2.2, 0)
    c.restore()


def shot_hook(c, t, p):
    box_macro(c, t, p, key_k=0.0, slow=lerp(1.0, 0.3, p), z=lerp(1.0, 1.15, sm(p)))
    vignette(c, 0.55)


def shot_plead(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.06, sm(p)), 540, 900)
    room(c, t, dim=0.5)
    kabir(c, 540, 2600, 2.1, t, emotion="sad", look=-0.3, arm_out=0.7)
    c.restore(); vignette(c, 0.5)


def shot_brave(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 880)
    room(c, t, dim=0.45)
    meera(c, 540, 2600, 2.1, t, emotion="cry" if p < 0.4 else "smile", look=0.3)
    c.restore(); glow(c, 900, 1400, 500, GOLD_L, 0.25); vignette(c, 0.5)


def shot_pull(c, t, p):
    # the key slides free; everything else darkens; a single last note hangs in the air
    box_macro(c, t, p, key_k=sm(p * 1.3), slow=0.1, dim=0.7, z=lerp(1.0, 1.2, sm(p)))
    tint(c, (0.05, 0.02, 0.1), 0.35 * sm(p)); vignette(c, 0.7)


def shot_mom(c, t, p):
    # Mom appears in warm light; Meera small, looking up
    c.set_source_rgb(0.08, 0.04, 0.10); c.paint()
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 600, 1000)
    room(c, t, dim=0.8)
    k = sm(p * 2)
    glow(c, 700, 1100, 900, GOLD_L, 0.5 * k)
    mom_light(c, 700, 1950, 1.3, t, a=k, emotion="smile", look=-0.6, arm_out=0.4)
    meera(c, 250, 2000, 1.0, t, emotion="shock", look=0.8)
    c.restore(); K.sparkles(c, 700, 1000, t, n=30, rad=500, col=GOLD_L, a=k * 0.8); vignette(c, 0.5)


def shot_love(c, t, p):
    c.save(); cam(c, 1.05, 540, 880)
    room(c, t, dim=0.6)
    meera(c, 540, 2600, 2.1, t, emotion="cry", look=0.4)
    c.restore(); glow(c, 950, 700, 700, GOLD_L, 0.45); vignette(c, 0.5)


def shot_sunrise(c, t, p):
    # the whole room ignites like sunrise
    k = sm(p * 1.4)
    c.save(); cam(c, lerp(1.25, 1.0, sm(p)), 540, 1000)
    room(c, t, dim=0.7 * (1 - k))
    for i in range(16):
        a = i * math.pi / 8 + t * 0.2
        c.set_source_rgba(1, 0.9, 0.5, 0.12 * k); c.move_to(540, 900); c.line_to(540 + 1800 * math.cos(a - 0.05), 900 + 1800 * math.sin(a - 0.05)); c.line_to(540 + 1800 * math.cos(a + 0.05), 900 + 1800 * math.sin(a + 0.05)); c.fill()
    glow(c, 540, 900, 300 + 900 * k, (1, 0.9, 0.55), 0.7 * k)
    meera(c, 360, 1800, 0.75, t, emotion="shock", look=0.2)
    kabir(c, 730, 1805, 0.73, t, emotion="shock", look=-0.2)
    c.restore(); K.sparkles(c, 540, 900, t, n=60, rad=800, col=GOLD_L, a=k); gold_wash(c, k)
    K.flash(c, t, SUN + 0.4, col=(1, 0.95, 0.75), dur=0.25, a=0.7)


def shot_saved(c, t, p):
    c.save(); cam(c, 1.0, 540, 1000)
    room(c, t)
    glow(c, 540, 950, 700, GOLD_L, 0.55)
    lumo(c, 540, 950 - 120 * abs(math.sin(t * 6)), 2.4, t, emotion="happy")
    c.restore(); K.sparkles(c, 540, 950, t, n=40, rad=550, col=GOLD_L, a=0.9); vignette(c, 0.3)


def shot_door(c, t, p):
    c.save(); cam(c, lerp(1.2, 1.0, sm(p)), 540, 1100)
    room(c, t)
    door(c, 540, 1500, 1.1, t, open_k=sm(p * 1.5), inside=True, glowa=1.4)
    c.restore(); K.sparkles(c, 540, 1100, t, n=30, rad=500, col=BLUE_L, a=sm(p * 2)); vignette(c, 0.3)


def shot_come(c, t, p):
    c.save(); cam(c, 1.05, 540, 1100)
    room(c, t)
    door(c, 540, 1500, 1.1, t, open_k=1, inside=True, glowa=1.2)
    kabir(c, 300, 1950, 1.1, t, emotion="smile", look=0.8, arm_out=1.0)
    lumo(c, 820, 1200, 0.9, t, emotion="soft")
    c.restore(); vignette(c, 0.35)


def shot_cant(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.12, sm(p)), 540, 1000)
    room(c, t, dim=0.25)
    glow(c, 540, 1000, 600, (0.75, 0.82, 1.0), 0.35)
    lumo(c, 540, 1000, 2.4, t, emotion="sad")
    c.restore(); vignette(c, 0.5)


def shot_end(c, t, p):
    # the kids in the bright doorway look back; Lumo tiny and alone among the shelves
    c.save(); cam(c, 1.0, 540, 1050)
    room(c, t, dim=0.35)
    door(c, 760, 1700, 1.0, t, open_k=1, inside=True, glowa=1.3)
    meera(c, 700, 1880, 0.7, t, emotion="sad", look=-0.8)
    kabir(c, 880, 1885, 0.68, t, emotion="sad", look=-0.8)
    lumo(c, 260, 1250, 0.7, t, emotion="sad")
    c.restore(); vignette(c, 0.5)
    end_q(c, t, p, "UNLESS...", "FINAL PART", "TOMORROW!", art=art_door, split=0.6)


K.SHOTS.update(hook=shot_hook, plead=shot_plead, brave=shot_brave, pull=shot_pull, mom=shot_mom, love=shot_love, sunrise=shot_sunrise,
               saved=shot_saved, door=shot_door, come=shot_come, cant=shot_cant, end=shot_end)
K.HARD_CUTS |= {"pull", "mom", "saved"}
K.KEY |= {"key", "song", "slow", "letting", "go", "brave", "proud", "love", "sunrise", "saved!", "saved", "open", "please", "never", "leave", "unless", "place", "final"}
K.HOOK = ("THE BLUE DOOR", "PART 4", 0.9, 2.8)
K.SUBS_UNTIL["end"] = T("end")["start"] - 0.3 + 0.6 * (K.TOTAL - T("end")["start"] + 0.3)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        # the music box melody slowing down
        mel = [659.3, 784.0, 880.0, 784.0, 659.3, 587.3, 523.3, 587.3]
        cues = []
        tt = 0.2
        for i in range(14):
            if tt > T("pull")["start"] + 1.0: break
            cues.append((tt, K.tone(mel[i % 8] * (1 - 0.01 * i), 0.55, 0.2), 1.0)); tt += 0.28 + 0.025 * i * i
        cues += [(T("pull")["start"] + 0.5, K.noise(0.6, 1000, 5000, 9), 0.3), (T("pull")["start"] + 1.6, fx_drone(sr, 2.0), 0.4)]
        cues += [(T("mom")["start"] - 0.3, fx_chime(sr, dur=2.5, base=523.3), 0.6)]
        cues += [(SUN, fx_rise(sr, 1.0), 0.8), (SUN + 0.4, fx_chime(sr, base=880.0), 0.8), (SUN + 0.45, fx_thud(sr), 0.5)]
        cues += [(T("saved")["start"] + 0.1 + 0.5 * i, fx_boing(sr), 0.3) for i in range(2)]
        cues += [(T("door")["start"] - 0.1, fx_creak(sr, 1.5), 0.7), (T("end")["start"] + 2.0, fx_chime(sr), 0.5)]
        music = [("sad", 5, T("plead")["start"] - 0.3, T("sunrise")["start"], 1.0), ("magic", 17, T("sunrise")["start"] - 0.3, T("cant")["start"], 1.0),
                 ("sad", 21, T("cant")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", out_name="blue-door-p4-v3.mp4")
    else:
        K.main()
