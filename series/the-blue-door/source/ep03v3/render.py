"""The Blue Door, Part 3 (the golden key), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-blue-door/source")
from v3common import *

K.init("/home/claude/cine/bd3")
T = K.T
FADE = 0.35   # the room is fading through this whole episode


def flick(t): return 1 if math.sin(t * 19) > -0.6 else 0.45


def shot_hook(c, t, p):
    # Kabir's panicked face, the shelves flickering behind him
    c.save(); shake(c, t, 0.2, 8); cam(c, lerp(1.15, 1.0, sm(p)), 540, 900)
    room(c, t, dim=FADE, shelf=flick(t))
    kabir(c, 540, 2600, 2.1, t, emotion="shock", look=0.0, arm_out=0.7, arm_l=0.7, sweat=1.0)
    c.restore(); vignette(c, 0.5)


def shot_key_talk(c, t, p):
    # Lumo, solemn; a ghostly golden key shimmers above him
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 1000)
    room(c, t, dim=FADE + 0.1)
    glow(c, 540, 1100, 600, GOLD_L, 0.45)
    lumo(c, 540, 1150, 2.0, t, emotion="soft")
    k = sm((p - 0.4) * 3)
    glow(c, 540, 560, 260, GOLD_L, 0.6 * k)
    c.save(); c.translate(540, 560); c.rotate(0.15 * math.sin(t * 2)); c.translate(-540, -560); item(c, "key", 540, 560, 2.6 * k + 0.01, t); c.restore()
    c.restore(); K.sparkles(c, 540, 560, t, n=24, rad=260, col=GOLD_L, a=k); vignette(c, 0.45)
    ftext(c, "THE GOLDEN KEY", W / 2, 300, 88, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.45, 0.2, 0.05), sw=14, a=k)


def shot_search(c, t, p):
    # quick montage: camera whips along shelves; items get tossed in the air
    seg = int(p * 3) % 3
    c.save(); cam(c, 1.35, [300, 760, 500][seg] + 60 * math.sin(t * 3), [700, 900, 1150][seg])
    room(c, t, dim=FADE * 0.7)
    for i, kind in enumerate(["teddy", "umbrella", "book", "clock", "shoe"]):
        ph = (t * 1.3 + i * 0.37) % 1
        item(c, kind, 200 + i * 170, 1300 - 700 * math.sin(math.pi * ph), 1.6, t + i)
    c.restore(); vignette(c, 0.4)


def shot_socks(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    room(c, t, dim=FADE * 0.7)
    kabir(c, 540, 2600, 2.1, t, emotion="smile" if p < 0.6 else "sad", look=0.3, arm_out=1.0, arm_l=1.0 if p > 0.4 else 0)
    hx, hy = K.hand_r(540, 2600, 2.1, 1.0); item(c, "sock", hx, hy - 30, 2.2, t)
    if p > 0.4:
        lx, ly = K.hand_l(540, 2600, 2.1, 1.0); item(c, "sock", lx, ly - 30, 2.2, t + 1)
    c.restore(); vignette(c, 0.4)


def shot_where(c, t, p):
    c.save(); cam(c, lerp(1.05, 1.15, sm(p)), 450, 1100)
    room(c, t, dim=FADE, shelf=flick(t))
    meera(c, 340, 1950, 1.15, t, emotion="sad", look=0.8)
    lumo(c, 820, 1150, 0.9, t, emotion="sad")
    c.restore(); vignette(c, 0.5)


def shot_hid(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 1000)
    room(c, t, dim=FADE + 0.1)
    glow(c, 540, 1000, 600, (1, 0.88, 0.6), 0.5)
    lumo(c, 540, 1000, 2.4, t, emotion="soft")
    c.restore(); vignette(c, 0.45)
    ftext(c, "ONLY HER DAUGHTER...", W / 2, 300, 80, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.45, 0.2, 0.05), sw=14, a=sm((p - 0.4) * 4))


def shot_look(c, t, p):
    # tilt down from Meera's face to the music box in her hands
    c.save(); z, fx, fy = keys(p, [(0, 1.5, 540, 1000), (0.4, 1.5, 540, 1000), (1, 1.5, 620, 1650)]); cam(c, z, fx, fy)
    room(c, t, dim=FADE)
    meera(c, 540, 2600, 2.1, t, emotion="shock", look=0.4, arm_out=0.5)
    glow(c, 720, 1830, 320, GOLD_L, 0.6)
    music_box(c, 720, 1960, 1.1, t, lid=0.6)
    c.restore(); vignette(c, 0.45)


def shot_found(c, t, p):
    # she lifts the tiny dancer: the key rises out in a burst of gold
    c.set_source_rgb(0.1, 0.05, 0.03); c.paint()
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 1100)
    room(c, t, dim=0.6)
    c.set_source_rgb(0.74, 0.50, 0.30); c.rectangle(-100, 1160, W + 200, 40); c.fill()
    music_box(c, 540, 1160, 2.3, t * 0.6, lid=1.0)
    k = sm((p - 0.3) * 2.2)
    ky = 1160 - 2.3 * 110 - 330 * k
    glow(c, 540, ky - 60, 300 + 300 * k, GOLD_L, 0.75 * min(1, 0.3 + k))
    item(c, "key", 540, ky, 2.4, 0)
    for i in range(10):
        a = -math.pi / 2 + (i - 4.5) * 0.25
        c.set_source_rgba(1, 0.9, 0.5, 0.18 * k); c.move_to(540, ky); c.line_to(540 + 1500 * math.cos(a - 0.04), ky + 1500 * math.sin(a - 0.04)); c.line_to(540 + 1500 * math.cos(a + 0.04), ky + 1500 * math.sin(a + 0.04)); c.fill()
    c.restore(); K.sparkles(c, 540, 700, t, n=40, rad=420, col=GOLD_L, a=k); vignette(c, 0.45)
    K.flash(c, t, T("found")["start"] + 0.6, col=(1, 0.95, 0.7), dur=0.2, a=0.6)


def shot_warn(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.12, sm(p)), 540, 1000)
    room(c, t, dim=FADE + 0.2)
    glow(c, 540, 1000, 600, (0.75, 0.82, 1.0), 0.35)
    lumo(c, 540, 1000, 2.4, t, emotion="sad")
    c.restore(); vignette(c, 0.55)


def shot_cry(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.05, sm(p)), 540, 880)
    room(c, t, dim=FADE + 0.15)
    meera(c, 540, 2600, 2.1, t, emotion="cry", look=0.0, arm_out=0.6)
    hx, hy = K.hand_r(540, 2600, 2.1, 0.6); glow(c, hx - 30, hy, 260, GOLD_L, 0.4); item(c, "key", hx - 30, hy - 30, 1.6, t)
    c.restore(); vignette(c, 0.6)


def art_choice(c, t):
    B.music_box(c, -200, 480, 0.8, t)
    glow(c, 220, 380, 200, GOLD_L, 0.6); B.item(c, "key", 220, 400, 1.8, t)


def shot_end(c, t, p):
    # split choice: the music box (left) vs the open blue door (right)
    c.set_source_rgb(0.06, 0.03, 0.10); c.paint()
    c.save(); c.rectangle(0, 0, W / 2, H); c.clip()
    c.save(); cam(c, 1.0, 270, 1000); room(c, t, dim=0.5); glow(c, 270, 1150, 420, GOLD_L, 0.6); music_box(c, 270, 1250, 1.4, t); c.restore(); c.restore()
    c.save(); c.rectangle(W / 2, 0, W / 2, H); c.clip()
    c.save(); golden_town(c, t, door_open=0.7, glowa=1.5, sign=False); c.restore(); c.restore()
    c.set_source_rgb(1, 1, 1); c.rectangle(W / 2 - 4, 0, 8, H); c.fill()
    vignette(c, 0.45)
    if p < 0.6:
        ftext(c, "MOM'S SONG", 270, 1650, 70, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.4, 0.15, 0.05), sw=12, a=sm(p * 5))
        ftext(c, "THE WAY HOME", 810, 1650, 70, font="Luckiest Guy", fill=(0.6, 0.85, 1.0), stroke=(0.05, 0.15, 0.4), sw=12, a=sm(p * 5))
    end_q(c, t, p, "WHAT WOULD YOU CHOOSE?", "PART 4", "TOMORROW!", art=art_choice, split=0.72)


K.SHOTS.update(hook=shot_hook, key_talk=shot_key_talk, search=shot_search, socks=shot_socks, where=shot_where, hid=shot_hid, look=shot_look,
               found=shot_found, warn=shot_warn, cry=shot_cry, end=shot_end)
K.HARD_CUTS |= {"search", "socks", "found", "end"}
K.KEY |= {"disappear", "golden", "key", "searched", "sock!", "sock", "mother", "daughter", "music", "box", "dancer", "song", "stops", "forever", "forever?", "choose"}
K.HOOK = ("THE BLUE DOOR", "PART 3", 0.8, 2.6)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        cues = [(0.1, fx_drone(sr, 2.4), 0.5), (T("key_talk")["start"] + 1.5, fx_chime(sr), 0.5)]
        cues += [(T("search")["start"] - 0.2 + 0.4 * i, fx_whoosh(sr, 0.35), 0.4) for i in range(8)]
        cues += [(T("socks")["start"] + 0.1, fx_boing(sr), 0.5), (T("socks")["start"] + 1.1, fx_boing(sr), 0.5)]
        cues += [(T("look")["start"] + 0.6, fx_chime(sr, dur=2.0, base=659.0), 0.4)]
        cues += [(T("found")["start"] + 0.5, fx_rise(sr, 1.5), 0.8), (T("found")["start"] + 1.1, fx_chime(sr, base=880.0), 0.8)]
        cues += [(T("warn")["start"] - 0.2, fx_drone(sr, 3.0), 0.5), (T("end")["start"] - 0.1, fx_thud(sr), 0.5), (T("end")["start"] + 2.3, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("search")["start"], 0.9), ("bouncy", 8, T("search")["start"] - 0.3, T("where")["start"], 1.0),
                 ("magic", 17, T("where")["start"] - 0.3, T("warn")["start"], 1.0), ("sad", 5, T("warn")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", out_name="blue-door-p3-v3.mp4")
    else:
        K.main()
