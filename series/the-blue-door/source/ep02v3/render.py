"""The Blue Door, Part 2 (the keeper), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-blue-door/source")
from v3common import *

K.init("/home/claude/cine/bd2")
T = K.T


def shot_dark(c, t, p):
    # darkness; the eyes, then a little flame flickers on and grows into Lumo
    c.set_source_rgb(0.03, 0.02, 0.08); c.paint()
    c.save(); cam(c, lerp(1.25, 1.4, sm(p)), 700, 700)
    room(c, t, dim=0.92 - 0.3 * sm((p - 0.5) * 2))
    k = sm((p - 0.4) * 2.2)
    B.eyes(c, 760, 620, 1.4, 1 - k, t)
    if k > 0:
        glow(c, 760, 640, 400 * k, GOLD_L, 0.6 * k)
        lumo(c, 760, 660, 1.2 * k + 0.01, t, emotion="scared", a=k)
    c.restore(); vignette(c, 0.6)


def shot_hello(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 980)
    room(c, t, dim=0.35)
    glow(c, 540, 980, 700, GOLD_L, 0.45)
    lumo(c, 540 + 30 * math.sin(t * 9) * (1 - p), 980, 2.6, t, emotion="scared" if p < 0.5 else "happy")
    c.restore(); vignette(c, 0.45)


def shot_point(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    room(c, t, dim=0.3)
    kabir(c, 540, 2600, 2.1, t, emotion="shock", look=0.6, arm_out=1.0, sweat=0.4)
    c.restore(); vignette(c, 0.4)


def shot_intro(c, t, p):
    # Lumo puffs up proudly, flame flares, sparkles burst
    c.save(); cam(c, lerp(1.1, 1.0, sm(p)), 540, 950)
    room(c, t, dim=0.15)
    glow(c, 540, 950, 800, GOLD_L, 0.55)
    lumo(c, 540, 950 - 40 * sm(p * 3), 2.4 + 0.3 * sm(p * 3), t, emotion="happy")
    c.restore(); K.sparkles(c, 540, 950, t, n=40, rad=520, col=GOLD_L, a=sm(p * 3)); vignette(c, 0.35)
    ftext(c, "KEEPER OF LOST THINGS", W / 2, 300, 72, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.45, 0.2, 0.05), sw=14, a=sm((p - 0.4) * 4))


def shot_close(c, t, p):
    # Lumo drifts toward Meera; light softens
    c.save(); cam(c, lerp(1.0, 1.2, sm(p)), lerp(540, 420, sm(p)), lerp(1200, 1050, sm(p)))
    room(c, t, dim=0.2)
    meera(c, 360, 1900, 1.1, t, emotion="shock" if p < 0.5 else "neutral", look=0.7)
    lx, ly = lerp(900, 560, sm(p)), lerp(800, 1050, sm(p))
    glow(c, lx, ly, 400, (1, 0.88, 0.6), 0.5)
    lumo(c, lx, ly, 0.9, t, emotion="soft")
    c.restore(); vignette(c, 0.4)


def shot_eyes(c, t, p):
    # extreme close-up of Meera's eyes, Lumo's glow on her face
    c.save(); cam(c, 1.6, 540, 760)
    room(c, t, dim=0.25)
    meera(c, 540, 2600, 2.1, t, emotion="shock", look=0.3)
    c.restore()
    glow(c, 900, 900, 600, (1, 0.85, 0.5), 0.35); vignette(c, 0.55)


def shot_ask(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    room(c, t, dim=0.2)
    meera(c, 520, 2600, 2.1, t, emotion="shock", look=0.5)
    lumo(c, 930, 1250, 0.9, t, emotion="soft")
    c.restore(); vignette(c, 0.45)


def shot_memory(c, t, p):
    # sepia memory: young Mom finding the same blue door, glowing figure
    c.save(); cam(c, lerp(1.0, 1.12, sm(p)), 540, 1050)
    golden_town(c, t, glowa=1.6, sign=False)
    mom_light(c, 360, 1900, 1.0, t, a=1.0, emotion="smile", look=0.7, arm_out=0.6 * sm(p * 2))
    c.restore()
    B.sepia(c, 0.22)
    g = cairo.RadialGradient(W / 2, H / 2, 380, W / 2, H / 2, 1100); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.35, 0.18, 0.05, 0.85)
    c.set_source(g); c.paint()
    ftext(c, "LONG AGO...", W / 2, 260, 80, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.4, 0.2, 0.05), sw=14, a=sm(p * 6))


def shot_smile(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.05, sm(p)), 540, 900)
    room(c, t, dim=0.1)
    meera(c, 540, 2600, 2.1, t, emotion="smile", look=-0.2)
    c.restore(); dust(c, t, a=0.6); vignette(c, 0.35)


def shot_flicker(c, t, p):
    # shelves strobe; items blink out one by one
    fl = 1 if math.sin(t * 23) > 0.2 else 0.5
    c.save(); shake(c, t, T("flicker")["start"] + 0.5, 8); cam(c, lerp(1.0, 1.15, sm(p)), 540, 900)
    room(c, t, dim=0.15 + 0.4 * sm(p), shelf=fl)
    meera(c, 360, 1800, 0.75, t, emotion="shock", look=0.0)
    kabir(c, 730, 1805, 0.73, t, emotion="shock", look=0.0, sweat=0.8)
    lumo(c, 540, 1150, 0.7, t, emotion="scared")
    c.restore(); vignette(c, 0.5)


def shot_panic(c, t, p):
    c.save(); shake(c, t, T("panic")["start"], 6); cam(c, lerp(1.0, 1.1, sm(p)), 540, 980)
    room(c, t, dim=0.5 + 0.2 * sm(p), shelf=1 if math.sin(t * 17) > 0 else 0.4)
    glow(c, 540, 980, 600, (1, 0.75, 0.45), 0.4)
    lumo(c, 540, 980, 2.4, t, emotion="scared")
    c.restore(); vignette(c, 0.6)
    ftext(c, "THE ROOM IS FADING!", W / 2, 300, 80, font="Luckiest Guy", fill=(1, 0.4, 0.45), stroke=(0.3, 0.02, 0.08), sw=14, a=sm((p - 0.3) * 4))


def shot_end(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    room(c, t, dim=0.75, shelf=0.4)
    meera(c, 360, 1800, 0.75, t, emotion="sad", look=0.0)
    kabir(c, 730, 1805, 0.73, t, emotion="shock", look=0.0)
    lumo(c, 540, 1150, 0.7, t, emotion="sad")
    c.restore(); vignette(c, 0.6)
    end_q(c, t, p, "CAN THEY SAVE IT?", "PART 3", "TOMORROW!", art=art_door)


K.SHOTS.update(dark=shot_dark, hello=shot_hello, point=shot_point, intro=shot_intro, close=shot_close, eyes=shot_eyes, ask=shot_ask,
               memory=shot_memory, smile=shot_smile, flicker=shot_flicker, panic=shot_panic, end=shot_end)
K.HARD_CUTS |= {"point", "eyes", "memory", "flicker"}
K.KEY |= {"tiny", "sorry", "lamp", "lumo", "keeper", "lost", "soft", "eyes", "mom", "keeper", "blue", "flicker", "fading", "never", "save"}
K.HOOK = ("THE BLUE DOOR", "PART 2", 1.0, 2.9)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        cues = [(0.1, fx_drone(sr, 2.0), 0.4), (1.3, fx_rise(sr, 1.4), 0.6), (1.8, fx_chime(sr, base=880.0), 0.5)]
        cues += [(T("point")["start"] - 0.1, fx_boing(sr), 0.5), (T("intro")["start"] + 0.3, fx_chime(sr), 0.6)]
        cues += [(T("memory")["start"] - 0.2, fx_whoosh(sr, 0.8), 0.5), (T("memory")["start"] + 0.3, fx_chime(sr, dur=2.0, base=659.0), 0.4)]
        for i in range(6): cues += [(T("flicker")["start"] + 0.2 + 0.35 * i, K.noise(0.08, 2000, 6000, 30 + i), 0.5)]
        cues += [(T("panic")["start"] - 0.2, fx_drone(sr, 4.0), 0.6), (T("end")["start"] + 1.0, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("hello")["start"], 0.9), ("bouncy", 8, T("hello")["start"] - 0.3, T("close")["start"], 0.9),
                 ("magic", 17, T("close")["start"] - 0.3, T("flicker")["start"], 1.0), ("suspense", 23, T("flicker")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", out_name="blue-door-p2-v3.mp4")
    else:
        K.main()
