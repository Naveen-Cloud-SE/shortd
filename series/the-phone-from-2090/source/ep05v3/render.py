"""The Phone from 2090, Ep 5 (finale), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
from v3kit import W, H, CYAN, RED, sm, lerp, cam, keys, shake, vignette, tint, glow, ftext
import cairocffi as cairo

K.init("/home/claude/cine/ep5v3")
T = K.T
PORTAL = (540, 520)
PURPLE = (0.65, 0.45, 1.0)


def secs(t):
    return max(0, 10 - (t - T("hook")["start"]) * 10 / (T("quiet")["start"] + 0.6 - T("hook")["start"]))


def shot_hook(c, t, p):
    if t < 1.6:
        c.set_source_rgb(0.05, 0.0, 0.05); c.paint()
        c.save(); z = lerp(1.5, 1.15, sm(t / 1.6)); c.translate(W / 2, 760); c.scale(z, z); c.translate(-W / 2, -760); shake(c, t, 0.4, 8)
        K.countdown(c, t, secs(t), "UNTIL MIDNIGHT"); c.restore(); vignette(c, 0.7, (0.2, 0, 0.05)); return
    c.save(); shake(c, t, 1.6, 16); cam(c, lerp(1.25, 1.05, sm((t - 1.6) / 2)), 540, lerp(700, 950, sm((t - 1.6) / 2)))
    K.beach(c, t, beam=0)
    K.red_ship(c, 540, 330, 1.4, t, beam=1.0, eye=0.6)
    for i in range(4): K.drone(c, 200 + i * 230, 620 + 40 * math.sin(t * 2 + i), 0.55, t + i)
    K.riya(c, 540, 1880, 1.0, t, emotion="shock", look=-0.2, sweat=0.8)
    K.phone(c, *K.hand_r(540, 1880, 1.0, 0.0), 0.6, t, glow_k=1)
    c.restore(); tint(c, RED, 0.12); vignette(c, 0.5, (0.2, 0, 0.05))
    K.flash(c, t, 1.6, col=(1, 0.5, 0.5))


def shot_villain(c, t, p):
    c.set_source_rgb(0.1, 0.0, 0.04); c.paint()
    c.save(); shake(c, t, T("villain")["start"], 8); cam(c, lerp(1.0, 1.1, sm(p)), 540, 900)
    K.night_sky(c, t, top=(0.12, 0.0, 0.05), mid=(0.35, 0.03, 0.10), low=(0.65, 0.10, 0.18), hor=(0.9, 0.3, 0.25), moon=False, h=1920)
    for i in range(6): K.drone(c, 120 + i * 170, 1250 + 80 * math.sin(i * 1.3 + t), 0.6, t + i)
    K.red_ship(c, 540, 800, 2.3, t, beam=0.4, eye=K.talk("villain", t) * 1.5 + 0.3)
    c.restore(); vignette(c, 0.55, (0.2, 0, 0.05))
    ftext(c, f"00:{int(secs(t)):02d}", W / 2, 250, 120, font="Luckiest Guy", fill=(1, 0.3, 0.35), stroke=(0.2, 0, 0.05), sw=16)


def shot_throw(c, t, p):
    # she hurls the phone; it arcs across the sky to Bolt in slow motion, with a cyan trail
    c.save(); cam(c, 1.0, 540, 1000)
    K.beach(c, t)
    K.red_ship(c, 900, 260, 0.8, t, eye=0.4)
    K.riya(c, 230, 1900, 1.05, t, emotion="angry", look=0.8, arm_out=1.0)
    K.bolt(c, 860, 1050, 0.8, t, mood="worried", wave=1.0)
    k = sm(p * 1.1)
    for j in range(12):
        kk = max(0, k - j * 0.03)
        x = lerp(420, 860, kk); y = lerp(1330, 880, kk) - 380 * math.sin(math.pi * kk)
        glow(c, x, y, 50 - 3 * j, CYAN, 0.5 * (1 - j / 12))
    x = lerp(420, 860, k); y = lerp(1330, 880, k) - 380 * math.sin(math.pi * k)
    K.phone(c, x, y, 0.75, t, glow_k=1.3, rot=t * 10)
    c.restore(); vignette(c, 0.35)


def shot_portal(c, t, p):
    # Bolt catches it, raises it high: the portal tears open in the sky
    c.save(); cam(c, lerp(1.15, 1.0, sm(p)), 540, lerp(1000, 900, sm(p)))
    K.beach(c, t)
    k = sm((p - 0.2) * 1.6)
    K.portal(c, *PORTAL, 380 * k, t, k)
    K.sparkles(c, *PORTAL, t, n=40, rad=500, col=(0.8, 0.6, 1.0), a=k, inward=True)
    K.red_ship(c, 860, 330, 0.8, t, eye=0.3)
    K.bolt(c, 540, 1150, 1.0, t, mood="happy", wave=1.0)
    K.phone(c, 720, 830, 0.7, t, glow_k=1.5)
    beam_k = k
    if beam_k > 0:
        c.set_source_rgba(*CYAN, 0.35 * beam_k); c.set_line_width(26); c.move_to(720, 800); c.line_to(*PORTAL); c.stroke()
    c.restore(); vignette(c, 0.35)


def shot_suck(c, t, p):
    # the portal swallows the red ship and every drone, spinning and shrinking
    c.save(); shake(c, t, T("suck")["start"], 10); cam(c, lerp(1.0, 1.1, sm(p)), 540, 800)
    K.beach(c, t)
    tint(c, PURPLE, 0.15)
    K.portal(c, *PORTAL, 420 + 30 * math.sin(t * 6), t, 1.0)
    for i in range(40):  # streaks pouring into the portal
        a = i * 2.399 + t * 2; r = 900 * ((t * 0.8 + i / 40) % 1)
        c.set_source_rgba(0.85, 0.7, 1, 0.5); c.set_line_width(4)
        c.move_to(PORTAL[0] + math.cos(a) * r, PORTAL[1] + math.sin(a) * r); c.line_to(PORTAL[0] + math.cos(a) * (r + 80), PORTAL[1] + math.sin(a) * (r + 80)); c.stroke()
    k = sm(p * 1.2)
    sx, sy = lerp(860, PORTAL[0], k), lerp(330, PORTAL[1], k)
    if k < 0.98:
        c.save(); c.translate(sx, sy); c.rotate(k * 9); c.translate(-sx, -sy); K.red_ship(c, sx, sy, 0.9 * (1 - k), t, eye=0.5); c.restore()
    for i in range(6):
        kd = sm((p - 0.05 * i) * 1.3)
        if kd < 0.98:
            dx = lerp(100 + i * 180, PORTAL[0], kd); dy = lerp(1100 - 60 * i, PORTAL[1], kd)
            c.save(); c.translate(dx, dy); c.rotate(kd * 6); c.translate(-dx, -dy); K.drone(c, dx, dy, 0.6 * (1 - kd), t + i); c.restore()
    K.bolt(c, 540, 1320, 0.8, t, mood="happy", wave=1.0)
    K.riya(c, 200, 1900, 0.95, t, emotion="shock", look=0.6)
    c.restore(); vignette(c, 0.4)


def shot_quiet(c, t, p):
    # portal shrinks to a point and winks out; the clock hits 00:00; calm stars
    c.save(); cam(c, lerp(1.1, 1.0, sm(p)), 540, 950)
    K.beach(c, t)
    k = 1 - sm(p * 2)
    if k > 0: K.portal(c, *PORTAL, 400 * k, t, k)
    if 0.45 < p < 0.65: glow(c, *PORTAL, 200, (1, 1, 1), (1 - abs(p - 0.55) / 0.1))
    K.bolt(c, 760, 1250, 0.8, t, mood="happy")
    K.riya(c, 320, 1900, 1.0, t, emotion="smile" if p > 0.6 else "shock", look=0.7)
    c.restore(); vignette(c, 0.35)
    ftext(c, "00:00", W / 2, 260, 150, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.2, 0.1, 0.4), sw=18, a=sm((p - 0.3) * 4))


def shot_final(c, t, p):
    c.set_source_rgb(0.04, 0.03, 0.12); c.paint()
    K.sparkles(c, W / 2, 760, t, n=50, rad=700, col=(1, 0.85, 0.5), a=0.5)
    c.save(); c.translate(W / 2, 760); z = lerp(0.9, 1.0, sm(p * 2)); c.scale(z, z); c.translate(-W / 2, -760)
    K.screen(c, t, "00:00", ["New message!", "You did it!", "Thank you, Riya.", "Love, Riya 2090"], 0.3 + 4.2 * sm(p / 0.8))
    c.restore()
    ftext(c, "♥", W / 2, 1450, 130, font="Lilita One", fill=(1, 0.4, 0.5), stroke=(0.4, 0.05, 0.15), sw=10, a=sm((p - 0.7) * 5))


def shot_goodbye(c, t, p):
    # Bolt rises up the beam to his ship, waving
    c.save(); cam(c, 1.0, 540, lerp(1050, 850, sm(p)))
    K.beach(c, t, beam=1)
    K.beam_light(c, 540, 420, 1640, 60, 330, 1.0, t)
    K.bolt(c, 540, lerp(1250, 820, sm(p)), 0.75, t, mood="happy", wave=1.0)
    K.ship(c, 540, 380, 1.3, t)
    K.riya(c, 250, 2000, 1.15, t, emotion="smile", look=0.7, arm_out=0.4)
    c.restore(); vignette(c, 0.3)


def shot_riyabye(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 900)
    K.beach(c, t)
    k = sm(p * 1.2)
    sx, sy = lerp(540, 1150, k), lerp(330, -150, k)
    for j in range(16): glow(c, sx - (sx - 540) * j / 16 * 0.4, sy - (sy - 330) * j / 16 * 0.4, 30, (0.8, 1, 1), 0.4 * (1 - j / 16))
    K.ship(c, sx, sy, 0.6 * (1 - 0.6 * k), t)
    K.riya(c, 540, 2600, 2.1, t, emotion="smile", look=0.4, arm_out=0.6 + 0.25 * math.sin(t * 7))
    c.restore(); vignette(c, 0.3)


def shot_end(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1000)
    K.beach(c, t)
    K.riya(c, 540, 1880, 0.9, t, emotion="smile", look=0.0)
    K.phone(c, *K.hand_r(540, 1880, 0.9, 0.0), 0.5, t, glow_k=0.6)
    c.restore(); vignette(c, 0.3)
    c.save(); c.translate(W / 2, 520); sc = 0.6 + 0.4 * sm(p * 4); c.scale(sc, sc)
    ftext(c, "THE END", 0, 0, 170, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.45, 0.08, 0.45), sw=22, a=sm(p * 4)); c.restore()


def end_art(c, t):
    K.ship(c, 0, 80, 0.8, t)
    K.bolt(c, -200, 400, 0.45, t, mood="happy", wave=1)
    K.phone(c, 170, 460, 0.8, t, glow_k=1.2)


def shot_end2(c, t, p): K.end_card(c, t, p, "NEW STORY", "TOMORROW!", follow="Follow Beyond Fiction TV", art=end_art)


K.SHOTS.update(hook=shot_hook, villain=shot_villain, throw=shot_throw, portal=shot_portal, suck=shot_suck, quiet=shot_quiet,
               final=shot_final, goodbye=shot_goodbye, riyabye=shot_riyabye, end=shot_end, end2=shot_end2)
K.HARD_CUTS |= {"villain", "throw", "final"}
K.KEY |= {"ten", "midnight", "red", "phone", "catch", "portal", "drone", "quiet", "did", "thank", "love", "trusting", "goodbye", "end", "tomorrow", "ninety"}
K.CUT_WORDS = {"red": RED}
K.NO_SUBS |= {"end", "end2"}
K.HOOK = ("THE PHONE FROM", "2090 · FINALE", 1.9, 3.6)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone
        sr = K.SR
        tick = K.tone(1800, 0.03, 0.5)
        cues = [(0.05 + 0.4 * i, tick, 0.6) for i in range(4)] + [(1.6, fx_thud(sr), 1.0), (1.6, fx_drone(sr, 4.5), 0.5)]
        cues += [(T("villain")["start"] - 0.1, fx_thud(sr), 0.7)]
        cues += [(T("throw")["start"] - 0.1, fx_whoosh(sr, 1.1), 0.9), (T("portal")["start"] - 0.2, K.noise(0.08, 300, 3000, 4), 0.8)]
        cues += [(T("portal")["start"] + 0.4, fx_rise(sr, 2.0), 0.8), (T("portal")["start"] + 1.0, fx_chime(sr, base=660.0), 0.5)]
        cues += [(T("suck")["start"] - 0.2, fx_whoosh(sr, 3.0), 1.0), (T("suck")["start"], fx_drone(sr, 3.4), 0.6), (T("suck")["end"] - 0.3, fx_thud(sr), 0.8)]
        for k in range(12): cues += [(T("quiet")["start"] + 0.9 + 0.0 * k, K.tone(523.25, 2.2, 0.15), 1.0)] if k == 0 else []
        cues += [(T("quiet")["start"] + 1.0, fx_chime(sr, dur=2.5, base=523.25), 0.7)]
        cues += [(T("final")["start"] - 0.3, K.tone(988, 0.12, 0.25), 1.0), (T("final")["start"] - 0.15, K.tone(1319, 0.2, 0.25), 1.0)]
        cues += [(T("goodbye")["start"] - 0.2, fx_rise(sr, 2.5), 0.4), (T("riyabye")["start"] + 0.6, fx_chime(sr), 0.4)]
        cues += [(T("end")["start"] - 0.2, fx_chime(sr, dur=2.0, base=880.0), 0.6)]
        music = [("suspense", 13, 0, T("portal")["start"], 1.0), ("bouncy", 8, T("portal")["start"] - 0.3, T("quiet")["start"], 0.9),
                 ("magic", 17, T("quiet")["start"] - 0.3, T("goodbye")["start"], 0.8), ("sad", 5, T("goodbye")["start"] - 0.3, T("end")["start"], 0.9),
                 ("magic", 4, T("end")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="beach", amb_quiet=("final",), out_name="2090-ep5-v3.mp4")
    else:
        K.main()
