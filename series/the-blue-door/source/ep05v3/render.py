"""The Blue Door, Part 5 (the new keeper), v3 style."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/series/the-blue-door/source")
from v3common import *

K.init("/home/claude/cine/bd5")
T = K.T


def bedroom(c, t, door_k=0.0, box=True, z=1.0, fx=540, fy=960):
    c.save(); cam(c, z, fx, fy, slack=0, clamp_y=True); B.bedroom(c, t, door_k=door_k, box=box); grade(c); c.restore()
    glow(c, 300, 600, 500, (1, 0.85, 0.6), 0.2)


def grade(c):
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.78, 0.70, 1.0); g.add_color_stop_rgb(0.6, 0.95, 0.80, 0.95); g.add_color_stop_rgb(1, 1.0, 0.82, 0.70)
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill(); c.restore()


def night_town(c, t, z=1.0, fx=540, fy=1000):
    c.save(); cam(c, z, fx, fy); B.town_night(c, t); c.restore()


def shot_hook(c, t, p):
    c.save(); cam(c, lerp(1.12, 1.02, sm(p)), 540, 880)
    room(c, t, dim=0.15)
    meera(c, 540, 2600, 2.1, t, emotion="angry", look=0.0)
    c.restore(); glow(c, 980, 700, 600, GOLD_L, 0.35); vignette(c, 0.45)


def shot_no(c, t, p):
    c.save(); shake(c, t, T("no")["start"], 6); cam(c, 1.0, 540, 1000)
    room(c, t, dim=0.2)
    glow(c, 540, 1000, 600, GOLD_L, 0.45)
    lumo(c, 540 + 25 * math.sin(t * 10), 1000, 2.4, t, emotion="scared")
    c.restore(); vignette(c, 0.45)


def shot_idea(c, t, p):
    # Meera points through the open door to the town glowing outside
    c.save(); cam(c, lerp(1.0, 1.12, sm(p)), 620, 1100)
    room(c, t)
    door(c, 780, 1650, 1.0, t, open_k=1, inside=True, glowa=1.4)
    meera(c, 330, 1950, 1.15, t, emotion="smile", look=0.8, arm_out=sm(p * 3))
    lumo(c, 560, 1150, 0.7, t, emotion="soft")
    c.restore(); vignette(c, 0.35)


def shot_glow(c, t, p):
    fl = sm((p - 0.35) * 2.5)
    flick = 0.5 + 0.5 * (math.sin(t * 25) > 0) if p < 0.35 else 1
    c.save(); cam(c, lerp(1.0, 1.15, sm(p)), 540, 1000)
    room(c, t, dim=0.3 * (1 - fl))
    glow(c, 540, 1000, 500 + 700 * fl, GOLD_L, (0.35 + 0.45 * fl) * flick)
    lumo(c, 540, 1000, 2.0 + 0.6 * fl, t, emotion="soft" if fl < 0.5 else "happy", a=flick)
    c.restore(); K.sparkles(c, 540, 1000, t, n=60, rad=700, col=GOLD_L, a=fl); gold_wash(c, fl * 0.6); vignette(c, 0.35)


def shot_love(c, t, p):
    c.save(); cam(c, 1.0, 540, 1000)
    room(c, t)
    glow(c, 540, 1000, 700, GOLD_L, 0.55)
    lumo(c, 540 + 80 * math.sin(t * 3), 1000 - 100 * abs(math.sin(t * 5)), 2.3, t, emotion="happy")
    c.restore(); K.sparkles(c, 540, 1000, t, n=40, rad=550, col=GOLD_L, a=0.9); vignette(c, 0.3)
    ftext(c, "KEEPER OF THE", W / 2, 260, 76, font="Luckiest Guy", fill=(1, 1, 1), stroke=(0.45, 0.2, 0.05), sw=14, a=sm((p - 0.2) * 4))
    ftext(c, "OUTSIDE WORLD!", W / 2, 360, 92, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.45, 0.2, 0.05), sw=16, a=sm((p - 0.3) * 4))


ITEMS = ["glasses", "teddy", "ball", "keys", "book", "kite", "umbrella", "car", "clock", "shoe"]


def flying_items(c, t, t0, n=10):
    for i in range(n):
        ph = ((t - t0) * 0.25 + i / n) % 1
        x = lerp(-150 + 90 * i, 200 + 100 * ((i * 7) % 10), ph) + 120 * math.sin(ph * 6 + i)
        y = lerp(300 + 40 * (i % 5), 1200 - 40 * (i % 4), ph)
        for j in range(6): glow(c, x - 25 * j, y - 18 * j, 22 - 3 * j, GOLD_L, 0.4 * (1 - j / 6))
        glow(c, x, y, 90, GOLD_L, 0.45)
        item(c, ITEMS[i % len(ITEMS)], x, y, 1.0, t + i)


def shot_night(c, t, p):
    night_town(c, t, z=lerp(1.0, 1.1, sm(p)))
    flying_items(c, t, T("night")["start"])
    vignette(c, 0.35)


def shot_grandpa(c, t, p):
    # two little panels: grandpa gets his glasses, a girl hugs her teddy
    night_town(c, t, z=1.1)
    tint(c, (0.05, 0.03, 0.15), 0.45)
    for k, (kind, who, thing, yy) in enumerate([("oldman", "none", "glasses", 520), ("tara", "none", "teddy", 1240)]):
        a = sm((p - 0.45 * k) * 4)
        if a <= 0: continue
        c.save(); c.translate(0, 40 * (1 - a))
        from shortkit import rrect
        rrect(c, 70, yy - 300, 940, 600, 40); c.set_source_rgba(1, 0.95, 0.85, a); c.fill()
        c.save(); rrect(c, 90, yy - 280, 900, 560, 30); c.clip()
        g = cairo.LinearGradient(0, yy - 280, 0, yy + 280); g.add_color_stop_rgb(0, 0.35, 0.30, 0.65); g.add_color_stop_rgb(1, 0.85, 0.55, 0.55)
        c.set_source(g); c.paint()
        K.char(c, 380, yy + 640, 1.05, t, kind=kind, who=who, emotion="smile", look=0.6, arm_out=0.9)
        hx, hy = K.hand_r(380, yy + 640, 1.05, 0.9)
        glow(c, hx + 20, hy - 20, 160, GOLD_L, 0.6); item(c, thing, hx + 20, hy - 30, 1.6, t)
        c.restore(); c.restore()
    vignette(c, 0.35)


def shot_ball(c, t, p):
    night_town(c, t, z=1.0)
    kabir(c, 540, 2600, 2.1, t, emotion="smile", look=0.3, arm_out=1.0)
    hx, hy = K.hand_r(540, 2600, 2.1, 1.0); glow(c, hx, hy - 40, 220, GOLD_L, 0.55); item(c, "ball", hx, hy - 40, 2.2, t)
    vignette(c, 0.35)


def shot_window(c, t, p):
    # Meera's bedroom: push in on the window sill where the music box waits
    bedroom(c, t, z=lerp(1.0, 1.6, sm(p)), fx=lerp(540, 300, sm(p)), fy=lerp(960, 760, sm(p)))
    vignette(c, 0.35)


def shot_song(c, t, p):
    bedroom(c, t, z=1.0)
    meera(c, 700, 2000, 1.15, t, emotion="cry" if p < 0.5 else "smile", look=-0.8)
    K.sparkles(c, 300, 800, t, n=24, rad=300, col=GOLD_L, a=0.8)
    vignette(c, 0.35)


def shot_thanks(c, t, p):
    bedroom(c, t, z=1.5, fx=420, fy=700)
    K.light_figure(c, 300, 1300, 0.9, t, "mom", "none", k=0.35, emotion="smile", look=0.5)
    c.save(); cam(c, 1.0, 540, 900); meera(c, 700, 2650, 2.1, t, emotion="smile", look=-0.6); c.restore()
    vignette(c, 0.4)


def shot_wall(c, t, p):
    k = sm((p - 0.2) * 2)
    bedroom(c, t, door_k=k, z=lerp(1.0, 1.8, sm(p)), fx=lerp(540, 800, sm(p)), fy=lerp(960, 1080, sm(p)))
    c.save(); cam(c, lerp(1.0, 1.8, sm(p)), lerp(540, 800, sm(p)), lerp(960, 1080, sm(p)), slack=0, clamp_y=True)
    K.sparkles(c, 800, 1080, t, n=30, rad=250, col=BLUE_L, a=k)
    c.restore(); vignette(c, 0.4)


def shot_partner(c, t, p):
    c.save(); cam(c, 1.8, 800, 1080, slack=0, clamp_y=True)
    B.bedroom(c, t, door_k=1.0); grade(c)
    B.blue_door(c, 800, 1180, 0.42, t, open_k=sm(p * 3), glowa=1.5)
    lumo(c, 800 + 40 * sm(p * 2), 1100, 0.35, t, emotion="happy")
    c.restore(); vignette(c, 0.35)


def art_end(c, t):
    B.blue_door(c, -120, 520, 0.5, t, open_k=0.6)
    B.lumo(c, 170, 400, 0.6, t, emotion="happy")


def shot_end(c, t, p):
    c.save(); cam(c, 1.3, 760, 1100, slack=0, clamp_y=True); B.bedroom(c, t, door_k=1.0); grade(c); lumo(c, 860, 1100, 0.3, t); c.restore(); vignette(c, 0.4)
    end_q(c, t, p, "WHAT WOULD YOU WANT BACK?", "NEW STORY", "TOMORROW!", follow="Follow Beyond Fiction TV", art=art_end, split=0.62)


K.SHOTS.update(hook=shot_hook, no=shot_no, idea=shot_idea, glow=shot_glow, love=shot_love, night=shot_night, grandpa=shot_grandpa,
               ball=shot_ball, window=shot_window, song=shot_song, thanks=shot_thanks, wall=shot_wall, partner=shot_partner, end=shot_end)
K.HARD_CUTS |= {"no", "night", "window", "partner"}
K.KEY |= {"keeper", "forever!", "forever", "out", "there", "brighter", "outside", "love", "home", "glasses", "teddy", "cricket", "ball", "music", "box", "song", "mom", "blue", "door", "partner!", "back"}
K.HOOK = ("THE BLUE DOOR", "FINAL PART", 0.3, 2.0)
K.SUBS_UNTIL["end"] = T("end")["start"] - 0.3 + 0.62 * (K.TOTAL - T("end")["start"] + 0.3)
K.bounds()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "audio":
        from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
        sr = K.SR
        mel = [659.3, 784.0, 880.0, 784.0, 659.3, 587.3, 523.3, 587.3, 659.3, 784.0]
        cues = [(0.1, fx_chime(sr, base=660.0), 0.4), (T("no")["start"] - 0.1, fx_boing(sr), 0.3)]
        cues += [(T("glow")["start"] + 1.0, fx_rise(sr, 1.4), 0.8), (T("glow")["start"] + 2.0, fx_chime(sr, base=880.0), 0.7)]
        cues += [(T("night")["start"] + 0.2 * i, fx_chime(sr, dur=1.0, base=1046.5 + 60 * i), 0.15) for i in range(6)]
        cues += [(T("grandpa")["start"] + 0.2, fx_whoosh(sr, 0.5), 0.4), (T("grandpa")["start"] + 1.9, fx_whoosh(sr, 0.5), 0.4)]
        cues += [(T("song")["start"] - 0.2 + 0.35 * i, K.tone(mel[i], 0.5, 0.2), 1.0) for i in range(10)]
        cues += [(T("wall")["start"] + 0.8, fx_rise(sr, 1.2), 0.6), (T("wall")["start"] + 1.8, fx_chime(sr), 0.7)]
        cues += [(T("partner")["start"] - 0.15, fx_creak(sr, 0.6), 0.5), (T("end")["start"] + 1.4, fx_chime(sr), 0.5)]
        music = [("magic", 7, 0, T("night")["start"], 1.0), ("bouncy", 8, T("night")["start"] - 0.3, T("window")["start"], 1.0),
                 ("sad", 5, T("window")["start"] - 0.3, T("wall")["start"], 0.8), ("magic", 17, T("wall")["start"] - 0.3, K.TOTAL, 1.0)]
        K.mix(music, cues, amb="room", out_name="blue-door-p5-v3.mp4")
    else:
        K.main()
