"""What If You Swapped Lives With... (long video, 16:9). Shots for every script line."""
import sys, math
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
from longkit import *
from shortkit import text

FOLDER = "/home/claude/shortd/long/what-if-you-swapped-lives"


def T(ln, who): return ln["speaker"] == who


def sid(c, x, y, s, t, ln, talk, **kw):
    person(c, x, y, s=s, kind="sid", t=t, talk=talk if T(ln, "narrator") else 0.0, **kw)


def bixy(c, x, y, s, t, ln, talk, **kw):
    bot(c, x, y, s, t, talk=talk if T(ln, "bixy") else 0.0, **kw)


def machine(c, x, y, s, t, k=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.30, 0.32, 0.40); rrect(c, -170, -420, 340, 420, 40); c.fill()
    c.set_source_rgb(0.12, 0.13, 0.18); rrect(c, -130, -380, 260, 170, 20); c.fill()
    text(c, "LIFE SWAPPER", 0, -300, 34, rgb=(0.4, 1.0, 0.7))
    for i, col in enumerate(((0.95, 0.25, 0.25), (0.25, 0.75, 0.95), (0.98, 0.80, 0.20))):
        c.set_source_rgb(*col); c.arc(-90 + i * 90, -120, 34 + 4 * math.sin(t * 5 + i) * k, 0, 7); c.fill()
    glow(c, 0, -300, 200, (0.4, 1.0, 0.7), 0.35 * k)
    c.restore()


S = {}

# ------------------------------------------------ cold open
def open_shock(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.12, 700, 600); bedroom(c, t, night=False)
    sid(c, 700, 1000, 0.72, t, ln, talk, emotion="shock", sweat=1.0, arm_out=1.0); c.restore()
S["open_shock"] = open_shock


def open_three(c, p, t, ln, talk):
    bedroom(c, t, night=True)
    icons = [(300, "roach"), (740, "fly"), (1180, "ant"), (1620, "dog")]
    for i, (x, kind) in enumerate(icons):
        k = sm(p * 4 - i * 0.6)
        if k <= 0: continue
        c.save(); c.translate(x, 560); c.scale(k, k)
        c.set_source_rgba(1, 1, 1, 0.12); c.arc(0, 0, 200, 0, 7); c.fill()
        c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(6); c.arc(0, 0, 200, 0, 7); c.stroke()
        if kind == "roach": small_roach(c, -120, 60, 0.95, t, 0, rest=False)
        elif kind == "fly": fly(c, 0, 40, 0.75, t, sid=False)
        elif kind == "ant": ant(c, -60, 60, 0.6, t)
        else: dog(c, -40, 200, 0.5, t)
        text(c, "?", 160, -150, 110, rgb=YEL, stroke=10)
        c.restore()
    vignette(c, 0.5)
S["open_three"] = open_three


def open_bixy(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.05, 960, 540); bedroom(c, t)
    sid(c, 600, 1000, 0.66, t, ln, talk, emotion="neutral", look=0.6)
    bixy(c, 1220, 520, 0.62, t, ln, talk, wave=sm(p * 3)); c.restore()
S["open_bixy"] = open_bixy


def open_machine(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.06, 960, 560); bedroom(c, t)
    machine(c, 960, 860, 1.0, t)
    sid(c, 470, 1000, 0.64, t, ln, talk, emotion="sad" if T(ln, "narrator") else "neutral", look=0.6)
    bixy(c, 1470, 520, 0.58, t, ln, talk, emotion="happy")
    c.restore()
S["open_machine"] = open_machine


def title(c, p, t, ln, talk):
    c.set_source_rgb(0.06, 0.06, 0.10); c.paint()
    glow(c, LW / 2, LH / 2, 800, (0.95, 0.55, 0.2), 0.3)
    k = sm(p * 3)
    small_roach(c, 230, 860, 0.8 * k, t, 2, rest=False)
    fly(c, 720, 840, 0.5 * k, t, sid=False)
    ant(c, 1130, 900, 0.6 * k, t)
    dog(c, 1620, 960, 0.42 * k, t)
    c.save(); c.translate(LW / 2, 330); s = 0.85 + 0.15 * k; c.scale(s, s)
    text(c, "WHAT IF YOU", 0, -80, 110, rgb=(1, 1, 1), a=k, stroke=10)
    text(c, "SWAPPED LIVES WITH...", 0, 60, 120, rgb=YEL, a=k, stroke=12); c.restore()
S["title"] = title

S["ch1"] = lambda c, p, t, ln, talk: chapter_card(c, p, t, 1, "THE COCKROACH", "One day. Survive until midnight.")
S["ch2"] = lambda c, p, t, ln, talk: chapter_card(c, p, t, 2, "THE HOUSEFLY", "The world in slow motion.")
S["ch3"] = lambda c, p, t, ln, talk: chapter_card(c, p, t, 3, "THE ANT", "Day one at the colony.")
S["ch4"] = lambda c, p, t, ln, talk: chapter_card(c, p, t, 4, "MY DOG, BRUNO", "The one that made me cry.")


# ------------------------------------------------ story 1: cockroach
def floor_wake(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.10, 900, 750); giant_floor(c, t)
    crumb(c, 420, 840, 1.0)
    roach_sid(c, 1050, 900, 0.95, t, emotion="shock" if p > 0.25 else "neutral", talk=talk)
    c.restore()
    if p > 0.75: clock_badge(c, "7:00 AM")
S["floor_wake"] = floor_wake


def roach_reveal(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.08, 1200, 500); kitchen(c, t)
    roach(c, 1250, 1040, 0.80, t, talk=talk if T(ln, "roach") else 0.0)
    roach_sid(c, 380, 1020, 0.42, t, emotion="shock", talk=talk if T(ln, "narrator") else 0.0)
    c.restore()
S["roach_reveal"] = roach_reveal


def bixy_rule(c, p, t, ln, talk):
    giant_floor(c, t)
    roach_sid(c, 520, 960, 0.75, t, emotion="neutral" if T(ln, "bixy") else "shock", talk=talk if T(ln, "narrator") else 0.0)
    bixy(c, 1380, 520, 0.55, t, ln, talk)
    # holo countdown
    c.set_source_rgba(0.05, 0.10, 0.20, 0.75); rrect(c, 160, 110, 640, 130, 30); c.fill()
    text(c, "SWAP BACK AT 12:00 AM", 480, 175, 46, rgb=(0.6, 0.95, 1.0))
S["bixy_rule"] = bixy_rule


def slipper_shot(c, p, t, ln, talk):
    c.save()
    shake = 14 * math.sin(t * 50) * (1 if 0.45 < p < 0.7 else 0)
    c.translate(shake, 0); giant_floor(c, t)
    fall = sm((p - 0.3) / 0.3)
    slipper(c, 900, -300 + fall * 960, 1.6, 0.1)
    run = p > 0.35
    x = 900 + (sm((p - 0.4) / 0.5) * 900 if run else 0)
    roach_sid(c, x, 980, 0.6, t, emotion="shock", run=1.0 if run else 0.0)
    if run: speed_lines(c, t, 0.5, 700, 1000)
    c.restore()
    clock_badge(c, "8:00 AM")
    flash(c, 0.5 * (1 - abs(p - 0.6) * 10) if 0.5 < p < 0.7 else 0)
S["slipper"] = slipper_shot


def fact_speed(c, p, t, ln, talk):
    def a(c, t):
        roach_sid(c, 420 + 60 * math.sin(t * 2), 880, 0.55, t, emotion="happy", run=1.0); speed_lines(c, t, 0.35, 760, 900)
    fact_card(c, p, t, ln["big"], ln["small"], a)
S["fact_speed"] = fact_speed


def walls_shot(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.08, 960, 600); walls(c, t)
    for i in range(14):
        small_roach(c, 120 + (i * 263) % 1700, 300 + (i % 3) * 270, 0.55, t, i, rest=True)
    roach_sid(c, 960 + 200 * (1 - sm(p * 2)), 990, 0.6, t, emotion="shock" if p < 0.5 else "neutral", talk=talk)
    c.restore()
S["walls"] = walls_shot


def walls_bixy(c, p, t, ln, talk):
    walls(c, t)
    for i in range(10): small_roach(c, 150 + (i * 331) % 1500, 300 + (i % 3) * 270, 0.5, t, i, rest=True)
    bixy(c, 1500, 560, 0.5, t, ln, talk)
    zzz(c, 420, 330, t); zzz(c, 1000, 600, t + 1)
S["walls_bixy"] = walls_bixy


def roach_kitchen(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.06, 1100, 500); kitchen(c, t)
    # open fridge glow + cake
    c.set_source_rgb(1, 0.98, 0.85); rrect(c, 1560, 120, 300, 700, 30); c.fill()
    glow(c, 1710, 450, 400, (1, 1, 0.8), 0.4)
    c.set_source_rgb(0.98, 0.90, 0.85); rrect(c, 300, 430, 260, 120, 20); c.fill()
    c.set_source_rgb(0.95, 0.45, 0.6); rrect(c, 300, 420, 260, 30, 12); c.fill()
    roach(c, 1050, 1040, 0.78, t, phone=False, cake=sm(p * 2), talk=talk if T(ln, "roach") else 0.0)
    c.restore()
S["roach_kitchen"] = roach_kitchen


def flood(c, p, t, ln, talk):
    walls(c, t, flood=0.25 + 0.75 * sm(p * 1.5))
    roach_sid(c, 960 + 30 * math.sin(t), 760 + 10 * math.sin(t * 2), 0.6, t, emotion="shock" if p < 0.7 else "neutral", talk=talk)
    clock_badge(c, "12:00 PM")
S["flood"] = flood


def fact_breath(c, p, t, ln, talk):
    def a(c, t):
        c.set_source_rgba(0.3, 0.6, 0.9, 0.5); rrect(c, 200, 700, 480, 260, 30); c.fill()
        roach_sid(c, 440, 880, 0.45, t, emotion="happy" if T(ln, "bixy") else "shock")
        for i in range(5):
            y = 700 - ((t * 80 + i * 50) % 250)
            c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(3); c.arc(560 + 10 * math.sin(t + i), y, 8 + i, 0, 7); c.stroke()
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.10, 0.30, 0.50))
S["fact_breath"] = fact_breath


def old_roach_shot(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.06, 960, 800); giant_floor(c, t, dark=0.35)
    roach_sid(c, 600, 960, 0.6, t, emotion="sad" if p < 0.5 else "shock", talk=talk)
    old_roach(c, 1350, 960, 1.4, t, talk=talk if p > 0.4 else 0)
    c.restore(); clock_badge(c, "7:00 PM")
S["old_roach"] = old_roach_shot


def fact_food(c, p, t, ln, talk):
    def a(c, t):
        crumb(c, 420, 820, 0.6); old_roach(c, 520, 980, 1.0, t)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.35, 0.22, 0.12))
S["fact_food"] = fact_food


def fact_head(c, p, t, ln, talk):
    def a(c, t):
        roach_sid(c, 430, 900, 0.5, t, emotion="shock")
        text(c, "!!", 640, 680, 120, rgb=(1, 0.3, 0.3), stroke=8)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.32, 0.10, 0.18))
S["fact_head"] = fact_head


def midnight1(c, p, t, ln, talk):
    bedroom(c, t, night=True)
    # roach-Sid asleep on the bed under the blanket
    c.save(); c.translate(1450, 560); c.rotate(-1.45); roach(c, 0, 0, 0.42, t, phone=False, cake=1.0, sleep=True); c.restore()
    c.set_source_rgb(0.55, 0.72, 0.95); rrect(c, 1100, 600, 720, 120, 40); c.fill()
    zzz(c, 1250, 420, t)
    roach_sid(c, 500, 1000, 0.5, t, emotion="neutral", talk=talk if T(ln, "narrator") else 0)
    clock_badge(c, "11:59 PM" if not T(ln, "bixy") else "12:00 AM")
    if T(ln, "bixy"):
        k = (t - ln["start"]) / max(0.1, ln["end"] - ln["start"])
        flash(c, sm((k - 0.75) * 6) * 0.95)
S["midnight1"] = midnight1


def back1(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.05, 1.0, 900, 600); bedroom(c, t)
    sid(c, 760, 1000, 0.7, t, ln, talk, emotion="smile" if p > 0.4 else "shock")
    small_roach(c, 1500, 1010, 0.5, t, 3, rest=False)
    c.restore()
S["back1"] = back1


def fact_old(c, p, t, ln, talk):
    def a(c, t):
        small_roach(c, 330, 900, 1.0, t, 0, rest=False)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.20, 0.30, 0.18))
S["fact_old"] = fact_old


def back1_bixy(c, p, t, ln, talk):
    bedroom(c, t, night=p > 0.7)
    machine(c, 1000, 860, 0.9, t)
    sid(c, 520, 1000, 0.66, t, ln, talk, emotion="angry" if p < 0.7 else "sad", look=0.6)
    bixy(c, 1450, 520, 0.56, t, ln, talk)
S["back1_bixy"] = back1_bixy


# ------------------------------------------------ story 2: housefly
def ceiling(c, p, t, ln, talk):
    c.save(); c.translate(LW / 2, LH / 2); c.rotate(math.pi * (1 - sm(p * 2)) * 0.0); c.translate(-LW / 2, -LH / 2)
    kitchen(c, t)
    c.set_source_rgb(0.98, 0.95, 0.88); c.rectangle(0, 0, LW, 70); c.fill()
    fly(c, 960, 260, 0.75, t, sid=True, flying=False, upside=True, emotion="shock" if p < 0.5 else "happy")
    c.restore()
    if p < 0.4: clock_badge(c, "6:00 AM")
S["ceiling"] = ceiling


def fact_feet(c, p, t, ln, talk):
    def a(c, t):
        c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(180, 520, 520, 30); c.fill()
        fly(c, 440, 610, 0.6, t, sid=True, flying=False, upside=True)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.12, 0.30, 0.30))
S["fact_feet"] = fact_feet


def flyview(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.15, 1.0); kitchen(c, t)
    person(c, 600, 1060, 0.6, kind="dad", t=t, emotion="neutral")
    c.restore()
    hex_eye(c, t, 0.45 + 0.2 * sm(p * 3))
S["flyview"] = flyview


def newspaper_shot(c, p, t, ln, talk):
    kitchen(c, t)
    fly(c, 1300, 380, 0.45, t, sid=True, flying=False)
    person(c, 640, 1060, 0.7, kind="dad", t=t, emotion="angry", arm_out=sm(p * 2))
    newspaper(c, 860, 520, 0.9, -0.9 + 1.2 * sm(p * 1.5))
    clock_badge(c, "9:00 AM")
S["newspaper"] = newspaper_shot


def newspaper_slow(c, p, t, ln, talk):
    st = 3.0 + (t - 3.0) * 0.12  # slow-motion time for everyone but the fly
    kitchen(c, st)
    person(c, 640, 1060, 0.7, kind="dad", t=st, emotion="angry", arm_out=1.0)
    ang = -0.3 + 0.8 * (0.5 + 0.5 * math.sin(p * math.pi * 2.2))
    newspaper(c, 900, 460, 0.9, ang)
    fx = 1150 + 260 * math.sin(p * math.pi * 2.2 + 1.2)
    fly(c, fx, 360 + 60 * math.sin(t * 1.3), 0.5, t, sid=True, emotion="happy")
    c.set_source_rgba(0.5, 0.7, 1.0, 0.10); c.paint()  # cool slow-mo tint
    text(c, "SLOW MOTION", 260, 110, 50, rgb=(0.8, 0.9, 1.0), a=0.6 + 0.4 * math.sin(t * 4))
S["newspaper_slow"] = newspaper_slow


def fact_fps(c, p, t, ln, talk):
    def a(c, t):
        for i in range(6):  # film strip
            x = 160 + i * 95
            c.set_source_rgba(1, 1, 1, 0.25); rrect(c, x, 760, 80, 120, 10); c.fill()
        fly(c, 450, 690, 0.45, t, sid=True)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.20, 0.16, 0.40))
S["fact_fps"] = fact_fps


def sandwich_shot(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.08, 960, 640); kitchen(c, t)
    bin_(c, 1700, 1040, 1.0)
    sandwich(c, 760, 540, 0.9)
    fly(c, 760, 330, 0.5, t, sid=True, flying=not T(ln, "narrator") or p > 0.8, emotion="happy")
    if T(ln, "bixy"): bixy(c, 1500, 480, 0.45, t, ln, talk)
    c.restore(); clock_badge(c, "1:00 PM")
S["sandwich"] = sandwich_shot


def fact_taste(c, p, t, ln, talk):
    def a(c, t):
        sandwich(c, 430, 900, 0.45); fly(c, 430, 780, 0.4, t, sid=True, flying=False)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.40, 0.20, 0.10))
S["fact_taste"] = fact_taste


def fly_evening(c, p, t, ln, talk):
    kitchen(c, t, evening=True)
    fly(c, 900, 600, 0.7, t, sid=True, flying=False, emotion="shock")
    clock_badge(c, "6:00 PM")
    vignette(c, 0.5)
S["fly_evening"] = fly_evening


def fact_life(c, p, t, ln, talk):
    def a(c, t):
        for i in range(30):  # a month as 30 little day dots, one glowing
            x = 170 + (i % 10) * 52; y = 720 + (i // 10) * 60
            c.set_source_rgba(1, 1, 1, 0.9 if i == 0 else 0.25); c.arc(x, y, 18, 0, 7); c.fill()
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.30, 0.18, 0.30))
S["fact_life"] = fact_life


def back2(c, p, t, ln, talk):
    bedroom(c, t, night=False)
    sid(c, 700, 1000, 0.7, t, ln, talk, emotion="neutral" if p < 0.6 else "smile", look=0.5)
    # wall clock
    c.set_source_rgb(1, 1, 1); c.arc(1000, 260, 90, 0, 7); c.fill()
    c.set_source_rgb(0.2, 0.2, 0.25); c.set_line_width(8); c.arc(1000, 260, 90, 0, 7); c.stroke()
    c.move_to(1000, 260); c.line_to(1000 + 60 * math.sin(t), 260 - 60 * math.cos(t)); c.stroke()
    if T(ln, "bixy"): bixy(c, 1450, 520, 0.55, t, ln, talk)
S["back2"] = back2


# ------------------------------------------------ story 3: ant
def ant_wake(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.08, 960, 600); tunnel(c, t)
    for i in range(16):
        ant(c, (i * 233 + t * 60 * (1 if i % 2 else -1)) % (LW + 400) - 200, 420 + (i % 4) * 160, 0.45, t, walk=1.0, flip=i % 2 == 0)
    ant(c, 900, 880, 0.85, t, sid=True, emotion="shock" if p < 0.6 else "neutral")
    c.restore()
S["ant_wake"] = ant_wake


def ant_colony(c, p, t, ln, talk):
    tunnel(c, t)
    for i in range(20):
        k = ((t * 0.12 + i / 20) % 1)
        ant(c, -200 + k * (LW + 400), 600 + 60 * math.sin(i), 0.38, t, walk=1.0)
    ant(c, 860, 900, 0.7, t, sid=True, emotion="neutral", walk=0.3)
S["ant_colony"] = ant_colony


def fact_pher(c, p, t, ln, talk):
    def a(c, t):
        for i in range(12):
            c.set_source_rgba(0.95, 0.85, 0.3, 0.3 + 0.3 * math.sin(t * 3 - i)); c.arc(150 + i * 45, 860 - 20 * math.sin(i * 0.6), 9, 0, 7); c.fill()
        ant(c, 420, 840, 0.5, t, sid=True, walk=1.0)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.30, 0.22, 0.10))
S["fact_pher"] = fact_pher


def ant_trail(c, p, t, ln, talk):
    if p < 0.55:
        garden_trail(c, t)
        k = sm(p / 0.55)
        ant(c, 80 + k * 1250, 860 - 40 * math.sin(k * 6), 0.55, t, sid=True, walk=1.0)
    else:
        c.save(); cam(c, p, 1.0, 1.06, 900, 700); giant_floor(c, t)
        sugar_cube(c, 1150, 900, 1.6)
        ant(c, 500, 960, 0.75, t, sid=True, emotion="shock")
        c.restore()
S["ant_trail"] = ant_trail


def ant_lift(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.1, 900, 700); giant_floor(c, t)
    k = sm((p - 0.2) * 3)
    ant(c, 800, 960, 0.8, t, sid=True, emotion="happy" if k > 0.5 else "shock", lift=k)
    sugar_cube(c, 930, 760 - 40 * k, 0.8) if k > 0.02 else sugar_cube(c, 1150, 960, 1.6)
    c.restore()
    if k > 0.9: text(c, "EASY!", 1450, 300, 110, rgb=YEL, stroke=10)
S["ant_lift"] = ant_lift


def fact_strength(c, p, t, ln, talk):
    def a(c, t):
        ant(c, 420, 920, 0.5, t, sid=True, lift=1.0, emotion="happy"); sugar_cube(c, 480, 780, 0.45)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.40, 0.12, 0.12))
S["fact_strength"] = fact_strength


def ant_danger(c, p, t, ln, talk):
    shake = 10 * math.sin(t * 40) * (0.5 + 0.5 * math.sin(t * 6))
    c.save(); c.translate(0, shake); giant_floor(c, t)
    ant(c, 800, 960, 0.75, t, sid=True, emotion="shock", lift=0.0)
    sugar_cube(c, 1250, 960, 1.2)
    for k in range(4):
        r = 120 + ((t * 300 + k * 120) % 480)
        c.set_source_rgba(1, 1, 1, 0.6 * (1 - r / 600)); c.set_line_width(8)
        c.save(); c.translate(820, 980); c.scale(1, 0.3); c.arc(0, 0, r, 0, 7); c.restore(); c.stroke()
    c.restore()
S["ant_danger"] = ant_danger


def fact_ears(c, p, t, ln, talk):
    def a(c, t):
        ant(c, 420, 900, 0.5, t, sid=True)
        for k in range(3):
            r = 40 + ((t * 100 + k * 50) % 150)
            c.set_source_rgba(1, 1, 1, 1 - r / 190); c.set_line_width(5)
            c.save(); c.translate(420, 905); c.scale(1, 0.3); c.arc(0, 0, r * 2, 0, 7); c.restore(); c.stroke()
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.12, 0.28, 0.32))
S["fact_ears"] = fact_ears


def ant_slipper(c, p, t, ln, talk):
    giant_floor(c, t)
    hover = 60 * math.sin(t * 2)
    slipper(c, 1150, 150 + hover, 1.4, 0.15)
    sugar_cube(c, 1250, 960, 1.2)
    n = int(sm((p - 0.4) * 2.5) * 14)
    for i in range(n):
        ant(c, 120 + (i * 97) % 700, 900 + (i % 3) * 50, 0.4, t, walk=0.5)
    ant(c, 820, 960, 0.75, t, sid=True, emotion="shock" if p < 0.5 else "happy")
S["ant_slipper"] = ant_slipper


def ant_team(c, p, t, ln, talk):
    giant_floor(c, t)
    x = 1200 - 900 * sm(p)
    sugar_cube(c, x + 100, 740, 1.0)
    for i in range(10):
        ant(c, x - 120 + i * 45, 960 + (i % 2) * 20, 0.38, t, walk=1.0, lift=1.0, flip=True)
    ant(c, x - 200, 990, 0.55, t, sid=True, walk=1.0, lift=1.0, emotion="happy", flip=True)
    person(c, 1650, 1250, 0.9, kind="mom", t=t, emotion="shock")
S["ant_team"] = ant_team


def ant_home(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.05, 1.0, 960, 600); tunnel(c, t, light=0.5)
    sugar_cube(c, 960, 640, 0.6)
    for i in range(18): ant(c, 160 + (i * 131) % 1600, 780 + (i % 3) * 90, 0.42, t)
    ant(c, 700, 900, 0.7, t, sid=True, emotion="happy")
    c.restore()
S["ant_home"] = ant_home


def fact_count(c, p, t, ln, talk):
    def a(c, t):
        for i in range(40): ant(c, 150 + (i % 8) * 70, 700 + (i // 8) * 60, 0.13, t, walk=1.0)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.10, 0.28, 0.16))
S["fact_count"] = fact_count


def back_ant(c, p, t, ln, talk):
    if T(ln, "bixy"):
        bedroom(c, t, night=True); machine(c, 1000, 860, 0.9, t)
        sid(c, 520, 1000, 0.66, t, ln, talk, emotion="smile", look=0.6)
        bixy(c, 1450, 520, 0.56, t, ln, talk)
        return
    park(c, t)
    for i, (x, k) in enumerate(((620, "sid"), (1180, "arjun"))):
        person(c, x, 1000, 0.64, kind=k, t=t, emotion="smile", arm_out=0.8)
    c.set_source_rgb(0.75, 0.55, 0.32); rrect(c, 760, 500, 280, 200, 12); c.fill()  # box they carry together
    c.set_source_rgb(0.6, 0.42, 0.24); c.rectangle(760, 580, 280, 14); c.fill()
S["back_ant"] = back_ant


# ------------------------------------------------ story 4: Bruno
def dog_wake(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.08, 900, 700); hallway(c, t)
    dog(c, 900, 1000, 0.85, t, wag=0.3, sniff=1.0, emotion="happy" if p > 0.3 else "neutral")
    # smell trails
    for i, (col, y) in enumerate((((1, 0.85, 0.4), 420), ((0.6, 0.8, 1.0), 560), ((1, 0.6, 0.8), 700))):
        c.set_source_rgba(*col, 0.5 * sm(p * 3 - i * 0.5)); c.set_line_width(14)
        c.move_to(0, y)
        for x in range(0, 900, 30): c.line_to(x, y + 30 * math.sin(x * 0.02 + t * 2 + i))
        c.stroke()
    c.restore(); clock_badge(c, "6:30 AM")
S["dog_wake"] = dog_wake


def fact_smell(c, p, t, ln, talk):
    def a(c, t): dog(c, 420, 1000, 0.5, t, sniff=1.0)
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.35, 0.25, 0.10))
S["fact_smell"] = fact_smell


def dog_mirror(c, p, t, ln, talk):
    hallway(c, t)
    c.set_source_rgb(0.75, 0.88, 0.95); rrect(c, 1120, 160, 520, 660, 30); c.fill()
    c.set_source_rgb(0.55, 0.38, 0.25); c.set_line_width(20); rrect(c, 1120, 160, 520, 660, 30); c.stroke()
    c.save(); rrect(c, 1120, 160, 520, 660, 30); c.clip()
    c.translate(1380, 0); c.scale(-1, 1); dog(c, 0, 860, 0.7, t, wag=1.0); c.restore()
    dog(c, 600, 1000, 0.8, t, wag=1.0, look=0.8, emotion="happy")
S["dog_mirror"] = dog_mirror


def dog_colors(c, p, t, ln, talk):
    park(c, t)
    person(c, 1300, 1000, 0.62, kind="mom", t=t, emotion="smile")
    c.set_source_rgb(0.9, 0.1, 0.12); rrect(c, 1240, 400, 130, 40, 18); c.fill()  # red scarf
    dog(c, 550, 1000, 0.75, t, look=0.8)
    split = 0 if p < 0.15 else sm((p - 0.15) * 3)
    if split > 0: dog_grade(c, split)
    text(c, "DOG VISION", 230, 100, 48, rgb=(1, 1, 1), a=split)
S["dog_colors"] = dog_colors


def bruno_sid(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.1, 800, 520); bedroom(c, t)
    sid(c, 800, 1000, 0.72, t, ln, 0.0, emotion="smile", arm_out=sm(p * 2))
    c.set_source_rgb(0.95, 0.45, 0.5)
    if p > 0.6: c.save(); c.translate(870, 430); c.scale(0.6, 1.0); c.arc(0, 0, 22, 0, math.pi); c.restore(); c.fill()  # tongue out
    c.restore()
S["bruno_sid"] = bruno_sid


def bruno_leaves(c, p, t, ln, talk):
    hallway(c, t, open_k=sm(p * 3) * (1 - sm((p - 0.7) * 4)))
    x = 1000 + 400 * sm((p - 0.2) * 2)
    if x < 1500: person(c, x, 1000, 0.62, kind="sid", t=t, emotion="smile", walk=1.0)
    dog(c, 420, 1000, 0.7, t, wag=0.4, look=0.9)
    clock_badge(c, "8:30 AM")
S["bruno_leaves"] = bruno_leaves


def door_wait(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.06, 960, 700); hallway(c, t, light=0.95)
    dog(c, 960, 1000, 0.8, t, wag=0.0, emotion="sad", ears_up=0.6 * abs(math.sin(t * 0.7)), look=0.0)
    c.restore(); clock_badge(c, "11:00 AM")
S["door_wait"] = door_wait


def fact_hear(c, p, t, ln, talk):
    def a(c, t):
        dog(c, 380, 1000, 0.5, t, ears_up=1.0)
        for k in range(4):
            r = 80 + ((t * 120 + k * 60) % 240)
            c.set_source_rgba(1, 1, 1, 1 - r / 320); c.set_line_width(6); c.arc(560, 760, r, -0.6, 0.6); c.stroke()
    fact_card(c, p, t, ln["big"], ln["small"], a, col=(0.12, 0.22, 0.40))
S["fact_hear"] = fact_hear


def door_nap(c, p, t, ln, talk):
    light = 1.0 - 0.45 * sm(p)
    hallway(c, t, light=light)
    dog(c, 960, 1000, 0.8, t, sleep=p < 0.55, emotion="sad", wag=0.0)
    if p < 0.55: zzz(c, 1180, 700, t)
    clock_badge(c, ["1:00 PM", "3:00 PM", "5:30 PM"][min(2, int(p * 3))])
    vignette(c, 0.4 + 0.3 * p)
S["door_nap"] = door_nap


def door_home(c, p, t, ln, talk):
    hallway(c, t, light=0.65, open_k=sm(p * 4))
    if p > 0.25: person(c, 960 + 120 * (1 - sm((p - 0.25) * 3)), 1000, 0.66, kind="sid", t=t, emotion="smile")
    jump = abs(math.sin(t * 6)) * 60 * sm((p - 0.35) * 4)
    dog(c, 560, 1000 - jump, 0.8, t, wag=1.0, emotion="happy", ears_up=0.4)
    if p > 0.4:
        for i in range(10):  # happy hearts
            ph = (t * 0.6 + i / 10) % 1
            c.set_source_rgba(1, 0.35, 0.45, 1 - ph); x = 500 + (i * 83) % 400; y = 560 - 300 * ph
            c.arc(x - 10, y, 12, 0, 7); c.arc(x + 10, y, 12, 0, 7); c.fill(); c.move_to(x - 22, y + 4); c.line_to(x, y + 30); c.line_to(x + 22, y + 4); c.fill()
    clock_badge(c, "6:00 PM")
S["door_home"] = door_home


def back3(c, p, t, ln, talk):
    bedroom(c, t, night=True)
    flash(c, 0.9 * (1 - sm(p * 3)))
    sid(c, 700, 1000, 0.7, t, ln, talk, emotion="smile")
    dog(c, 1250, 1000, 0.6, t, wag=1.0)
S["back3"] = back3


def park_shot(c, p, t, ln, talk):
    c.save(); cam(c, p, 1.0, 1.05, 960, 700); park(c, t)
    sid(c, 760 + 40 * math.sin(t * 0.8), 1000, 0.66, t, ln, talk, emotion="smile", arm_out=0.6 * abs(math.sin(t)))
    dog(c, 1250, 1000 - abs(math.sin(t * 4)) * 30, 0.6, t, wag=1.0)
    if ln["shot"] == "park_bixy": bixy(c, 1600, 480, 0.45, t, ln, talk)
    c.restore()
S["park"] = park_shot
S["park_bixy"] = park_shot


# ------------------------------------------------ outro
def outro(c, p, t, ln, talk):
    bedroom(c, t)
    sid(c, 960, 1000, 0.72, t, ln, talk, emotion="smile")
    for i, (x, y, kind) in enumerate(((300, 330, "roach"), (1620, 330, "fly"), (300, 720, "ant"))):
        c.set_source_rgba(1, 1, 1, 0.5); c.arc(x, y, 150, 0, 7); c.fill()
        if kind == "roach": small_roach(c, x - 80, y + 40, 0.65, t, 0, rest=False)
        elif kind == "ant": ant(c, x - 30, y + 60, 0.45, t)
        else: fly(c, x, y + 30, 0.42, t, sid=False)
    dog(c, 1330, 1000, 0.45, t)
S["outro"] = outro


def outro_bixy(c, p, t, ln, talk):
    bedroom(c, t)
    machine(c, 1000, 860, 0.9, t)
    sid(c, 520, 1000, 0.66, t, ln, talk, emotion="shock", look=0.6)
    bixy(c, 1450, 520, 0.56, t, ln, talk)
S["outro_bixy"] = outro_bixy


def outro_end(c, p, t, ln, talk):
    c.set_source_rgb(0.06, 0.06, 0.10); c.paint()
    glow(c, LW / 2, LH / 2, 800, (0.95, 0.55, 0.2), 0.3)
    after = sm((t - ln["end"] - 0.5) / 1.2)  # slide into the end-screen layout once the last line is said
    sx = 600 - 220 * after; bx = 1320 - 760 * after
    sid(c, sx, 1000, 0.62 - 0.08 * after, t, ln, talk, emotion="smile")
    bixy(c, bx, 520 + 60 * after, 0.5 - 0.1 * after, t, ln, talk, thumb=1.0)
    if after < 0.99:
        c.set_source_rgb(0.85, 0.1, 0.1); rrect(c, LW / 2 - 260, 140, 520, 120, 60); c.fill()
        text(c, "SUBSCRIBE", LW / 2, 200, 70, rgb=(1, 1, 1), a=1 - after)
    if after > 0:
        # placeholders where YouTube's end-screen video boxes go (right side)
        for i, y in enumerate((170, 560)):
            c.set_source_rgba(1, 1, 1, 0.10 * after); rrect(c, 1010, y, 640, 360, 24); c.fill()
            c.set_source_rgba(1, 1, 1, 0.35 * after); c.set_line_width(4); rrect(c, 1010, y, 640, 360, 24); c.stroke()
        text(c, "WATCH NEXT", 1330, 120, 52, rgb=YEL, a=after)
        text(c, "Which swap was your favourite?", 470, 160, 44, rgb=(1, 1, 1), a=after)
S["outro_end"] = outro_end


if __name__ == "__main__":
    import json as _j
    mode = sys.argv[1]
    if mode == "stills":
        tm = _j.load(open(f"{FOLDER}/timing.json"))
        seen = set()
        for ln in tm["lines"]:
            sc = [l for l in _j.load(open(f"{FOLDER}/script.json"))["lines"]]
        names = sys.argv[2:]
        lines = _j.load(open(f"{FOLDER}/script.json"))["lines"]
        for i, (a, b) in enumerate(zip(tm["lines"], lines)):
            if b["shot"] in seen or (names and b["shot"] not in names): continue
            seen.add(b["shot"])
            still(FOLDER, S, (a["start"] + a["end"]) / 2, f"{FOLDER}/stills/{i:02d}_{b['shot']}.png")
    elif mode == "part":
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        render_range(FOLDER, S, t0, t1, out)
