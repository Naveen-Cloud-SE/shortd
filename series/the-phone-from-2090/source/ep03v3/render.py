"""The Phone from 2090, Ep 3 (60 seconds until midnight), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
from v3kit import W, H, CYAN, RED, sm, lerp, cam, keys, shake, vignette, tint, glow, ftext
import cairocffi as cairo

D = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--dir" else "/home/claude/cine/ep3v3"
K.init(D)
T = K.T
C0 = T("count")["start"]


def secs(t):  # countdown starts at 60 when the phone announces it, runs 1.6x real time
    return max(0, 60 - max(0, t - C0) * 1.6) if t >= C0 else 60


def window_bolt(c, t, k=1.0, mood="happy", talking=True):
    """Bolt's face pressed to the hut window (window = 260,330 560x420)."""
    c.save(); c.rectangle(260, 330, 560, 420); c.clip()
    K.bolt(c, 540, lerp(900, 640, k), 1.05, t, mood=mood)
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.12); c.move_to(280, 350); c.line_to(420, 350); c.line_to(300, 700); c.close_path(); c.fill()


def shot_hook(c, t, p):
    # extreme close on the red countdown, pull back to Riya's red-lit face in the hut
    if t < 1.7:
        c.set_source_rgb(0.05, 0.0, 0.05); c.paint()
        c.save(); z = lerp(1.6, 1.2, sm(t / 1.7)); c.translate(W / 2, 760); c.scale(z, z); c.translate(-W / 2, -760)
        shake(c, t, 0.9, 10)
        K.countdown(c, t, 60 - t * 4, "UNTIL MIDNIGHT")
        c.restore(); vignette(c, 0.7, (0.2, 0, 0.05))
        return
    c.save(); cam(c, lerp(1.35, 1.05, sm((t - 1.7) / 2.3)), 540, 1000)
    K.hut_inside(c, t, glow_k=1, glow_col=RED)
    window_bolt(c, t, sm((t - 2.4) / 0.6), mood="serious")
    K.riya(c, 520, 2050, 1.35, t, emotion="shock", look=-0.5, sweat=0.8)
    K.phone(c, *K.hand_r(520, 2050, 1.35, 0.0), 0.75, t, alert=True, buzz=0.4)
    c.restore(); tint(c, RED, 0.12 + 0.06 * math.sin(t * 9)); vignette(c, 0.55)
    K.flash(c, t, 1.7)


def shot_hutin(c, t, p):
    # door bursts open, Riya stumbles in backwards and presses against the wall; heartbeat pulse
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1050)
    K.hut_inside(c, t)
    x = lerp(900, 520, sm(p * 1.6))
    K.riya(c, x, 1900, 1.2, t, emotion="shock", look=0.8, walk=1.4 if p < 0.6 else 0, sweat=0.7)
    K.phone(c, *K.hand_r(x, 1900, 1.2, 0.0), 0.68, t, glow_k=0.8)
    c.restore()
    beat = max(0, math.sin(t * 7.5)) ** 8
    vignette(c, 0.45 + 0.35 * beat, (0.25, 0, 0.08))


def shot_count(c, t, p):
    c.set_source_rgb(0.05, 0.0, 0.05); c.paint()
    c.save(); c.translate(W / 2, 760); z = lerp(0.9, 1.05, sm(p)); c.scale(z, z); c.translate(-W / 2, -760)
    shake(c, t, C0 + 0.1, 10)
    K.countdown(c, t, secs(t), "UNTIL MIDNIGHT")
    c.restore()
    ftext(c, "TIME-KEY ACTIVE", W / 2, 1660, 70, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.4, 0, 0.1), sw=14, a=sm((p - 0.3) * 4))
    vignette(c, 0.6, (0.25, 0, 0.05))


def shot_riyaq(c, t, p):
    c.save(); cam(c, 1.0, 540, 900)
    K.hut_inside(c, t, glow_k=0.6, glow_col=RED)
    K.riya(c, 540, 2600, 2.1, t, emotion="shock" if p < 0.4 else "neutral", look=0.3 * math.sin(t * 2), arm_out=0.9, sweat=0.6)
    hx, hy = K.hand_r(540, 2600, 2.1, 0.9)
    K.phone(c, hx, hy, 1.1, t, alert=True, rot=-0.15)
    ftext(c, f"00:{int(secs(t)):02d}", hx, hy - 210, 64, font="Luckiest Guy", fill=(1, 0.3, 0.35), stroke=(0.2, 0, 0.05), sw=10)
    c.restore(); vignette(c, 0.45)


def shot_window(c, t, p):
    # tap-tap: Bolt's face rises into the window, Riya spins round
    c.save(); z, fx, fy = keys(p, [(0, 1.0, 540, 950), (0.25, 1.0, 540, 950), (0.6, 1.25, 540, 700), (1, 1.3, 540, 680)]); cam(c, z, fx, fy)
    K.hut_inside(c, t, glow_k=0.6)
    window_bolt(c, t, sm(p * 3), mood="worried")
    K.riya(c, 300, 2000, 1.15, t, emotion="shock", look=0.7, sweat=0.5)
    K.phone(c, *K.hand_r(300, 2000, 1.15, 0.0), 0.6, t, alert=True)
    c.restore(); vignette(c, 0.4)


def shot_riyaask(c, t, p):
    # Riya close in the foreground, Bolt soft behind the glass
    c.save(); cam(c, lerp(1.0, 1.08, sm(p)), 540, 900)
    K.hut_inside(c, t, glow_k=0.5)
    window_bolt(c, t, 1, mood="worried")
    K.riya(c, 380, 2650, 2.0, t, emotion="angry" if p < 0.6 else "sad", look=0.8, arm_out=0.0)
    c.restore(); vignette(c, 0.5)


def shot_town(c, t, p):
    # the phone projects the town; buildings flicker and dissolve into red sparks
    c.set_source_rgb(0.06, 0.03, 0.12); c.paint()
    c.save(); cam(c, lerp(1.0, 1.1, sm(p)), 540, 1000)
    K.hut_inside(c, t, glow_k=1, glow_col=RED)
    tint(c, (0.05, 0.0, 0.1), 0.55)
    px, py = 540, 1500
    g = cairo.LinearGradient(0, py, 0, 500); g.add_color_stop_rgba(0, *CYAN, 0.5); g.add_color_stop_rgba(1, *CYAN, 0.05)
    c.set_source(g); c.move_to(px - 40, py); c.line_to(px + 40, py); c.line_to(px + 460, 520); c.line_to(px - 460, 520); c.close_path(); c.fill()
    fade = sm((p - 0.35) / 0.55)
    c.push_group(); c.save(); c.translate(90, -60); c.scale(0.85, 0.85); K.city_skyline(c, t, y0=1200); c.restore(); pat = c.pop_group()
    c.save(); c.set_source(pat); c.paint_with_alpha((1 - fade) * (0.75 + 0.25 * math.sin(t * 30)))
    c.restore()
    if fade > 0: K.sparkles(c, W / 2, 800, t, n=60, rad=500, col=(1, 0.35, 0.35), a=fade)
    K.phone(c, px, py, 1.0, t, alert=True, glow_k=1.2)
    c.restore(); vignette(c, 0.55)
    ftext(c, "THE WHOLE TOWN?!", W / 2, 330, 84, font="Luckiest Guy", fill=(1, 0.4, 0.45), stroke=(0.25, 0, 0.08), sw=14, a=sm((p - 0.55) * 5))


def shot_glowup(c, t, p):
    # the phone flares white-cyan; light rays sweep; Riya shields her eyes
    c.save(); cam(c, lerp(1.0, 1.3, sm(p)), 560, lerp(1000, 900, sm(p)))
    K.hut_inside(c, t)
    K.riya(c, 380, 2000, 1.2, t, emotion="shock", look=0.6, arm_l=sm(p * 2))
    k = sm(p * 1.3)
    px, py = 760, 1330
    for i in range(14):
        a = i * math.pi / 7 + t * 0.6
        c.set_source_rgba(0.8, 1, 1, 0.12 * k); c.move_to(px, py); c.line_to(px + 1600 * math.cos(a - 0.05), py + 1600 * math.sin(a - 0.05)); c.line_to(px + 1600 * math.cos(a + 0.05), py + 1600 * math.sin(a + 0.05)); c.fill()
    glow(c, px, py, 200 + 600 * k, (0.85, 1, 1), 0.8 * k)
    K.phone(c, px, py, 0.9, t, glow_k=1.5)
    K.sparkles(c, px, py, t, n=40, rad=420, col=(0.7, 1, 1), a=k)
    c.restore()
    if p > 0.85: tint(c, (0.9, 1, 1), (p - 0.85) / 0.15 * 0.9)


def shot_end(c, t, p):
    # a silhouette steps out of the light
    c.set_source_rgb(0.85, 1, 1); c.paint()
    k = sm(p * 1.4)
    glow(c, W / 2, 1100, 900, CYAN, 0.6)
    c.push_group(); K.char(c, W / 2, lerp(1950, 1880, k), lerp(1.0, 1.25, k), t, kind="riya2090", who="future", emotion="smile", walk=0.6 if p < 0.7 else 0); pat = c.pop_group()
    c.save(); c.set_source_rgba(0.06, 0.12, 0.25, 0.92); c.mask(pat); c.restore()
    ftext(c, "WHO IS IT?", W / 2, 360, 120, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.1, 0.2, 0.5), sw=18, a=sm((p - 0.3) * 4))


def end_art(c, t):
    K.glow(c, 0, 250, 420, CYAN, 0.6)
    c.push_group(); K.char(c, 0, 480, 0.6, t, kind="riya2090", who="none", emotion="smile"); pat = c.pop_group()
    c.set_source_rgba(0.06, 0.12, 0.25, 0.95); c.mask(pat)
    K.phone(c, 0, 520, 0.8, t, glow_k=1.2)


def shot_end2(c, t, p): K.end_card(c, t, p, "EPISODE 4", "TOMORROW!", art=end_art)


K.SHOTS.update(hook=shot_hook, hutin=shot_hutin, count=shot_count, riyaq=shot_riyaq, window=shot_window, riyaask=shot_riyaask,
               town=shot_town, glowup=shot_glowup, end=shot_end, end2=shot_end2)
K.HARD_CUTS |= {"count", "window", "glowup", "end"}
K.KEY |= {"sixty", "trust", "racing", "time-key", "midnight", "history", "run", "town", "disappear", "glow", "brighter", "someone", "coming"}
K.NO_SUBS |= {"end2"}
K.HOOK = ("THE PHONE FROM", "2090 · EP 3", 2.0, 3.8)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone
        sr = K.SR
        tick = K.tone(1800, 0.03, 0.5)
        cues = [(0.05 + 0.5 * i, tick, 0.6) for i in range(4)]
        cues += [(1.7, fx_thud(sr), 0.9), (1.65, fx_whoosh(sr, 0.6), 0.5)]
        cues += [(T("hutin")["start"] - 0.3, K.noise(0.25, 200, 2000, 3), 0.8), (T("hutin")["start"] + 0.2, fx_thud(sr), 0.6)]  # door bang
        for i in range(10): cues += [(T("hutin")["start"] + 0.4 + i * 0.84, K.tone(55, 0.12, 0.9), 1.0), (T("hutin")["start"] + 0.58 + i * 0.84, K.tone(50, 0.1, 0.7), 1.0)]  # heartbeat
        cues += [(C0 - 0.3, K.tone(880, 0.15, 0.3), 1.0), (C0 - 0.1, K.tone(660, 0.25, 0.3), 1.0)]
        cues += [(C0 + 0.6 * i, tick, 0.5) for i in range(int((T("riyaq")["end"] - C0) / 0.6))]
        cues += [(T("window")["start"] - 0.25 + 0.18 * k, K.noise(0.05, 800, 3000, 7 + k), 0.9) for k in range(3)]  # tap tap tap
        for k, f in enumerate((880, 1320)): cues += [(T("window")["start"] + 0.3 + 0.09 * k, K.tone(f, 0.08, 0.25), 1.0)]
        cues += [(T("town")["start"] + 0.6, fx_drone(sr, 3.0), 0.5), (T("town")["start"] + 1.5, fx_whoosh(sr, 1.5), 0.4)]
        cues += [(T("glowup")["start"] - 0.2, fx_rise(sr, 2.8), 0.8), (T("end")["start"] - 0.25, fx_thud(sr), 0.7), (T("end")["start"] - 0.2, fx_chime(sr, base=880.0), 0.5)]
        cues += [(T("end2")["start"] - 0.3, fx_chime(sr), 0.5)]
        music = [("suspense", 13, 0, T("count")["start"], 1.0), ("suspense", 41, T("count")["start"] - 0.3, T("town")["start"], 0.9),
                 ("magic", 17, T("town")["start"] - 0.3, T("end")["start"], 0.9), ("suspense", 29, T("end")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", amb_quiet=("count",), out_name="2090-ep3-v3.mp4")
    else:
        K.main()
