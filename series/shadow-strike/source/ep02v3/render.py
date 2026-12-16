"""Shadow Strike, Part 2 (silent witnesses), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/shadow-strike/source")
from v3common import *
import shadowkit as S

K.init("/home/claude/cine/ss2")
T = K.T


def shot_vault(c, t, p):
    # the vault door swings; empty shelves; a single coin spins and falls
    c.save(); cam(c, lerp(1.25, 1.0, sm(p)), 540, 950)
    vault(c, t)
    k = sm(p * 1.4)
    x = lerp(540, 700, k); y = lerp(500, 1650, k * k)
    c.save(); c.translate(x, y); c.scale(max(0.1, abs(math.cos(t * 9))), 1)
    c.set_source_rgb(*GOLD); c.arc(0, 0, 40, 0, 7); c.fill(); c.set_source_rgb(0.75, 0.55, 0.15); c.set_line_width(5); c.arc(0, 0, 32, 0, 7); c.stroke(); c.restore()
    c.restore(); vignette(c, 0.45)
    ftext(c, "EMPTY!", W / 2, 1680, 120, font="Luckiest Guy", fill=(1, 0.35, 0.35), stroke=(0.25, 0.05, 0.1), sw=16, a=sm((p - 0.5) * 4))


def shot_mayor(c, t, p):
    # the mayor in front of a little security monitor showing static
    c.save(); shake(c, t, T("mayor")["start"], 5); cam(c, 1.0, 540, 900)
    bank(c, t)
    mayor(c, 540, 2600, 2.1, t, emotion="angry", look=0.0, arm_out=0.6, arm_l=0.6, sweat=1.0)
    c.restore()
    from shortkit import rrect
    c.set_source_rgb(0.15, 0.15, 0.2); rrect(c, 690, 250, 330, 250, 20); c.fill()
    import random
    rnd = random.Random(int(t * 20))
    for i in range(70): c.set_source_rgba(1, 1, 1, rnd.random() * 0.8); c.rectangle(705 + rnd.random() * 300, 265 + rnd.random() * 220, 14, 5); c.fill()
    ftext(c, "NO SIGNAL", 855, 375, 40, font="Luckiest Guy", fill=(1, 0.35, 0.35), stroke=(0.1, 0, 0), sw=6)
    vignette(c, 0.4)


def shot_did(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 900)
    bank(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="smile" if p > 0.5 else "neutral", look=-0.4)
    c.restore(); vignette(c, 0.4)


def shot_always(c, t, p):
    # montage: shadows behind a wall, under a lamp, under a bench, each with watching eyes
    seg = min(2, int(p * 3))
    c.save()
    if seg == 0:
        cam(c, 1.3, 540, 900, slack=0, clamp_y=True); wall(c, t); S.standing_shadow(c, 760, 1500, 0.7, "villager", t, a=0.7)
    elif seg == 1:
        cam(c, 1.4, 930, 1150); night(c, t); S.standing_shadow(c, 860, 1500, 0.7, "teacher", t, a=0.8)
    else:
        cam(c, 1.2, 540, 1200); town(c, t); S.standing_shadow(c, 320, 1880, 0.7, "dad", t, a=0.8); S.standing_shadow(c, 760, 1880, 0.7, "mom", t, a=0.8)
    c.restore(); vignette(c, 0.45)
    K.flash(c, t, T("always")["start"] - 0.3 + (T("always")["end"] - T("always")["start"] + 0.6) / 3, dur=0.08, a=0.5)
    K.flash(c, t, T("always")["start"] - 0.3 + 2 * (T("always")["end"] - T("always")["start"] + 0.6) / 3, dur=0.08, a=0.5)


def shot_asked(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    town(c, t)
    stark(c, 540, 2600, 2.1, t, emotion="shock" if p < 0.4 else "smile", look=0.3, arm_out=0.7 * sm(p * 3))
    c.restore(); vignette(c, 0.4)


def shot_kneel(c, t, p):
    # Meera kneels beside her flat shadow on the pavement
    c.save(); cam(c, lerp(1.0, 1.25, sm(p)), 540, 1500, slack=0, clamp_y=True)
    wall(c, t)
    meera(c, 380, lerp(1950, 2050, sm(p * 2)), 1.0, t, emotion="sad", look=0.7)
    flat_shadow(c, 380, 1950, 1.0, "meera", t, a=0.6)
    c.restore(); vignette(c, 0.4)


def shot_listening(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    wall(c, t)
    meera(c, 540, 2600, 2.1, t, emotion="smile", look=0.5)
    c.restore(); glow(c, 540, 900, 700, (1, 0.9, 0.7), 0.15); vignette(c, 0.4)


def shot_draws(c, t, p):
    # her shadow climbs the wall and begins sketching in white chalk
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 1050, slack=0, clamp_y=True)
    wall(c, t)
    S.standing_shadow(c, 230, 1500, 0.9, "meera", t, a=0.9, arm_out=0.8 + 0.2 * math.sin(t * 8))
    S.fx_wall_draw(c, p * 0.5, t, x=640, y=1150, s=0.95)
    c.restore(); vignette(c, 0.4)


def shot_figure(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 640, 900, slack=0, clamp_y=True)
    wall(c, t)
    S.standing_shadow(c, 230, 1500, 0.9, "meera", t, a=0.9)
    S.fx_wall_draw(c, 0.5 + 0.5 * p, t, x=640, y=1150, s=0.95)
    c.restore(); vignette(c, 0.45)


def shot_end(c, t, p):
    c.save(); cam(c, 1.15, 640, 900, slack=0, clamp_y=True); wall(c, t); S.fx_wall_draw(c, 1, t, x=640, y=1150, s=0.95, done=True); c.restore(); vignette(c, 0.5)
    end_q(c, t, p, "WHO HAS NO SHADOW?", "PART 3", "TOMORROW!", art=art_shadow)


K.SHOTS.update(vault=shot_vault, mayor=shot_mayor, did=shot_did, always=shot_always, asked=shot_asked, kneel=shot_kneel,
               listening=shot_listening, draws=shot_draws, figure=shot_figure, end=shot_end)
K.HARD_CUTS |= {"mayor", "always", "kneel", "draws"}
K.KEY |= {"gold", "gone", "nothing!", "shadows", "always", "thief", "asked", "knelt", "listening", "draw", "tall", "coat", "no", "shadow", "shadow?"}
K.HOOK = ("SHADOW STRIKE", "PART 2", 0.5, 2.4)
subs_until_card("end", 0.55)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        cues = [(0.1, fx_creak(sr, 1.4), 0.7), (1.3, K.tone(1200, 0.4, 0.3, -300), 1.0), (2.0, fx_thud(sr), 0.5)]
        cues += [(T("mayor")["start"] + 0.1, K.noise(2.5, 500, 6000, 7) * 0.4, 0.3)]
        cues += [(T("always")["start"] + 1.0 * i, fx_whoosh(sr, 0.4), 0.4) for i in range(3)]
        cues += [(T("draws")["start"] + 0.2 + 0.4 * i, K.noise(0.25, 2000, 7000, 60 + i), 0.25) for i in range(12)]
        cues += [(T("figure")["start"] + 1.8, fx_drone(sr, 2.0), 0.5), (T("end")["start"] + 1.3, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("did")["start"], 1.0), ("magic", 7, T("did")["start"] - 0.3, T("kneel")["start"], 0.8),
                 ("magic", 17, T("kneel")["start"] - 0.3, T("figure")["start"], 0.9), ("suspense", 23, T("figure")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="town", out_name="shadow-strike-p2-v3.mp4")
    else:
        K.main()
