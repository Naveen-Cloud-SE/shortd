"""The Phone from 2090, Ep 4 (She met herself from the future), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
from v3kit import W, H, CYAN, RED, sm, lerp, cam, keys, shake, vignette, tint, glow, ftext
import cairocffi as cairo

K.init("/home/claude/cine/ep4v3")
T = K.T
FX, FY = 720, 1880          # Future Riya's feet in the hut two-shot


def fut(c, x, y, s, t, k=1.0, **kw): K.hologram(c, x, y, s, t, k=k, **kw)


def shot_hook(c, t, p):
    # the phone on the floor erupts with light; a figure of light rises; tilt up to her face
    c.save(); z, fx, fy = keys(p, [(0, 1.6, 600, 1700), (0.35, 1.5, 650, 1600), (1, 1.05, 620, 1150)]); cam(c, z, fx, fy)
    K.hut_inside(c, t, glow_k=1)
    k = sm((t - 0.3) / 1.2)
    px, py = 720, 1880
    for i in range(10):
        a = -math.pi / 2 + (i - 4.5) * 0.12
        c.set_source_rgba(0.8, 1, 1, 0.16 * k); c.move_to(px, py); c.line_to(px + 1800 * math.cos(a - 0.03), py + 1800 * math.sin(a - 0.03)); c.line_to(px + 1800 * math.cos(a + 0.03), py + 1800 * math.sin(a + 0.03)); c.fill()
    rise = sm((t - 0.6) / 1.6)
    if rise > 0:
        c.save(); c.rectangle(-600, -600, W + 1200, py + 600); c.clip()
        fut(c, FX, lerp(py + 900, py, rise), 1.08, t, k=rise, emotion="smile", look=-0.5)
        c.restore()
    K.phone(c, px, py, 0.7, t, glow_k=1.5, rot=1.4)
    K.sparkles(c, px, py - 500 * rise, t, n=40, rad=360, col=(0.7, 1, 1), a=k)
    K.riya(c, 230, 2080, 1.1, t, emotion="shock", look=0.8, sweat=0.5)
    c.restore(); vignette(c, 0.4)
    K.flash(c, t, 0.3, col=(0.85, 1, 1))


def shot_hello(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 900)
    K.hut_inside(c, t, glow_k=0.8)
    fut(c, 560, 2650, 2.1, t, emotion="smile", look=-0.3, arm_out=0.6 + 0.2 * math.sin(t * 6))
    K.sparkles(c, 560, 1200, t, n=24, rad=600, col=(0.7, 1, 1), a=0.6)
    c.restore(); vignette(c, 0.4)


def shot_versus(c, t, p):
    # face to face: Riya (left) and her older self (right)
    c.save(); cam(c, lerp(1.05, 1.15, sm(p)), lerp(540, 450, sm(p)), 1150)
    K.hut_inside(c, t, glow_k=0.6)
    fut(c, 800, 1950, 1.2, t, emotion="sad" if p > 0.6 else "neutral", look=-0.8)
    K.riya(c, 300, 2000, 1.2, t, emotion="angry" if p > 0.4 else "shock", look=0.8, arm_out=0.5 * sm(p * 3))
    K.phone(c, *K.hand_r(300, 2000, 1.2, 0.5 * sm(p * 3)), 0.6, t)
    c.restore(); vignette(c, 0.4)


def shot_truth(c, t, p):
    # memory panel: older Riya holding the phone, red drones swoop in and snatch it
    c.set_source_rgb(0.12, 0.02, 0.06); c.paint()
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 1000)
    K.beach(c, t, props=True, top=(0.15, 0.02, 0.08), mid=(0.40, 0.06, 0.15), low=(0.75, 0.18, 0.22), hor=(1.0, 0.45, 0.3))
    K.red_ship(c, 540, 300, 0.9, t, beam=0.6)
    grab = sm((p - 0.35) / 0.4)
    K.char(c, 420, 1880, 1.0, t, kind="riya2090", who="none", emotion="shock" if grab > 0 else "smile", look=0.6, arm_out=1 - grab)
    hx, hy = K.hand_r(420, 1880, 1.0, 1 - grab)
    ph = (lerp(hx, 700, grab), lerp(hy, 700, grab))
    K.phone(c, *ph, 0.6, t, alert=True)
    for i in range(3):
        dx = lerp(1300 + 200 * i, ph[0] + 120 * (i - 1), sm((p - 0.15) / 0.35))
        dy = lerp(500 - 80 * i, ph[1] - 80, sm((p - 0.15) / 0.35))
        K.drone(c, dx, dy, 0.8, t)
    c.restore()
    tint(c, (0.6, 0.1, 0.2), 0.18)
    g = cairo.RadialGradient(W / 2, H / 2, 380, W / 2, H / 2, 1100); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.2, 0.0, 0.08, 0.85)
    c.set_source(g); c.paint()
    ftext(c, "IN MY TIME...", W / 2, 260, 80, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.4, 0.02, 0.1), sw=14, a=sm(p * 6))


def shot_order(c, t, p):
    # she points to the window: Bolt is there
    c.save(); z, fx, fy = keys(p, [(0, 1.0, 540, 1050), (0.45, 1.0, 540, 1050), (1, 1.3, 540, 700)]); cam(c, z, fx, fy)
    K.hut_inside(c, t, glow_k=0.6)
    c.save(); c.rectangle(260, 330, 560, 420); c.clip(); K.bolt(c, 540, lerp(900, 640, sm((p - 0.3) * 3)), 1.05, t, mood="happy"); c.restore()
    fut(c, 820, 1950, 1.15, t, emotion="smile", look=-0.5, arm_l=sm(p * 4))
    K.riya(c, 280, 2000, 1.15, t, emotion="shock", look=0.4)
    c.restore(); vignette(c, 0.4)
    ftext(c, "TIME GUARD", W / 2, 1180, 92, font="Luckiest Guy", fill=CYAN, stroke=(0.05, 0.15, 0.35), sw=16, a=sm((p - 0.5) * 5))


def shot_promise(c, t, p):
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 1000)
    K.beach(c, t, beam=0.5)
    glow(c, 540, 950, 700, (1, 0.8, 0.5), 0.25)
    K.bolt(c, 540, 1000, 1.5, t, mood="happy", wave=0.4)
    c.restore(); vignette(c, 0.4)


def shot_redship(c, t, p):
    # wide beach: a red ship rips through the clouds; red beam sweeps the sand; drones pour out
    c.save(); shake(c, t, T("redship")["start"] + 1.4, 16); cam(c, lerp(1.25, 1.0, sm(p)), 540, lerp(700, 1000, sm(p)))
    K.beach(c, t, scroll=200)
    y = lerp(-300, 360, sm(p * 1.4))
    sweep = 540 + 400 * math.sin(t * 1.4)
    K.red_ship(c, 540, y, 1.2, t, beam=sm((p - 0.4) * 3))
    for i in range(4):
        dp = sm((p - 0.45 - 0.08 * i) * 3)
        if dp > 0: K.drone(c, 540 + (i - 1.5) * 260 * dp, y + 120 + 400 * dp, 0.6, t + i)
    K.ship(c, 180, 360, 0.5, t)
    c.restore()
    tint(c, RED, 0.10 + 0.08 * max(0, math.sin(t * 6))); vignette(c, 0.45, (0.2, 0, 0.05))


def shot_villain(c, t, p):
    # low angle under the red ship; its eye pulses with every word
    c.set_source_rgb(0.1, 0.0, 0.04); c.paint()
    c.save(); shake(c, t, T("villain")["start"], 8); cam(c, lerp(1.0, 1.12, sm(p)), 540, 900)
    K.night_sky(c, t, top=(0.12, 0.0, 0.05), mid=(0.35, 0.03, 0.10), low=(0.65, 0.10, 0.18), hor=(0.9, 0.3, 0.25), moon=False, h=1920)
    K.red_ship(c, 540, 820, 2.4, t, beam=0.5, eye=K.talk("villain", t) * 1.5 + 0.3)
    c.restore(); vignette(c, 0.55, (0.2, 0, 0.05))


def shot_end(c, t, p):
    # Riya clutches the phone; red light floods through the window
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 900)
    K.hut_inside(c, t, glow_k=1, glow_col=RED)
    K.riya(c, 540, 2600, 2.1, t, emotion="shock", look=-0.6 if (t % 1.2) < 0.6 else 0.6, sweat=1.0)
    K.phone(c, 760, 1500, 1.2, t, glow_k=1.2, buzz=0.3)
    c.restore()
    tint(c, RED, 0.12 + 0.1 * max(0, math.sin(t * 5))); vignette(c, 0.6, (0.2, 0, 0.05))
    ftext(c, "WHO GETS THE KEY?", W / 2, 330, 90, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.35, 0.0, 0.08), sw=16, a=sm((p - 0.2) * 4))


def end_art(c, t):
    K.red_ship(c, 160, 100, 0.8, t, eye=0.6)
    K.bolt(c, -230, 330, 0.55, t, mood="worried")
    K.phone(c, 30, 460, 0.9, t, glow_k=1.3)


def shot_end2(c, t, p): K.end_card(c, t, p, "FINAL EPISODE", "TOMORROW!", art=end_art)


K.SHOTS.update(hook=shot_hook, hello=shot_hello, versus=shot_versus, truth=shot_truth, order=shot_order, promise=shot_promise,
               redship=shot_redship, villain=shot_villain, end=shot_end, end2=shot_end2)
K.HARD_CUTS |= {"truth", "redship", "villain", "end"}
K.KEY |= {"light", "riya's", "face", "future", "messages", "dangerous", "wrong", "took", "guard", "key", "midnight", "promise", "safe", "red", "time-key", "first"}
K.CUT_WORDS = {"red": RED}
K.NO_SUBS |= {"end2"}
K.HOOK = ("THE PHONE FROM", "2090 · EP 4", 1.9, 3.7)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone
        sr = K.SR
        cues = [(0.2, fx_rise(sr, 1.8), 0.8), (0.3, fx_chime(sr, base=880.0), 0.6), (1.2, fx_chime(sr), 0.4)]
        cues += [(T("hello")["start"] - 0.3, K.tone(1320, 0.4, 0.15, 400), 1.0)]
        cues += [(T("truth")["start"] - 0.2, fx_whoosh(sr, 0.8), 0.6), (T("truth")["start"] + 1.6, fx_whoosh(sr, 1.0), 0.7)]
        for i in range(3): cues += [(T("truth")["start"] + 0.6 + i * 0.3, K.noise(0.4, 300, 2500, 11 + i), 0.15)]
        cues += [(T("order")["start"] + 1.0, K.tone(880, 0.08, 0.25), 1.0), (T("order")["start"] + 1.1, K.tone(1320, 0.08, 0.25), 1.0)]
        cues += [(T("promise")["start"] - 0.2, fx_chime(sr), 0.4)]
        cues += [(T("redship")["start"] - 0.2, fx_whoosh(sr, 1.5), 0.9), (T("redship")["start"] + 1.4, fx_thud(sr), 1.0), (T("redship")["start"] + 0.2, fx_drone(sr, 6.0), 0.6)]
        cues += [(T("villain")["start"] - 0.1, fx_thud(sr), 0.8)]
        cues += [(T("end")["start"] - 0.3, fx_drone(sr, 2.0), 0.5), (T("end2")["start"] - 0.3, fx_chime(sr), 0.5)]
        music = [("magic", 17, 0, T("truth")["start"], 0.9), ("sad", 5, T("truth")["start"] - 0.3, T("order")["start"], 0.9),
                 ("magic", 4, T("order")["start"] - 0.3, T("redship")["start"], 0.9), ("suspense", 23, T("redship")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", out_name="2090-ep4-v3.mp4")
    else:
        K.main()
