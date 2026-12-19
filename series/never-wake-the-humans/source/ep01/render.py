"""Never Wake the Humans, Part 1: Pod 001 (dark 2D look)."""
import sys, math, random, os
sys.path.insert(0, "/home/claude/tools")
import cairocffi as cairo
import v3kit as K
from v3kit import sm, lerp, W, H
D = os.path.dirname(os.path.abspath(__file__))
K.init(D)
import nwkit as N
from nwkit import TEAL, ICE, BLUE

T = K.T
t_drop = T("kneel")["start"] - 0.25


def shot_hook(c, t, p):
    # cold open: a frozen pod window, an eye snaps open behind the ice
    c.save(); K.shake(c, t, 0.9, amp=10); K.cam(c, lerp(2.3, 2.6, p), 560, 830)
    N.pod_hall(c, t, rows=3)
    N.pod(c, 540, 1000, 1.0, t, eye_k=0.6 + 0.4 * sm((t - 0.15) / 0.25), frost=1.0, label="001", glow_k=1.0)
    c.restore()
    N.particles(c, t, 0.5); K.vignette(c, 0.7)
    K.flash(c, t, 0.2, col=(0.8, 0.95, 1), dur=0.15, a=0.5)


def shot_vault(c, t, p):
    c.save(); K.cam(c, lerp(1.25, 1.0, sm(p)), 540, lerp(820, 960, p))
    N.space(c, t)
    N.dead_earth(c, 540, 1950, 760, t)
    N.vault(c, 540, 760, 0.62, t)
    N.salvage_ship(c, lerp(-120, 300, sm(p)), lerp(1150, 1020, p), 0.45, t, rot=-0.15)
    c.restore(); K.vignette(c, 0.6)


def shot_crew(c, t, p):
    l = T("crew"); lt = t - l["start"]
    c.save(); K.cam(c, lerp(1.0, 1.15, p), 540, 1000)
    N.pod_hall(c, t, rows=6)
    for i, x in enumerate((250, 540, 830)):
        N.alien(c, x + lerp(0, -40, p), 1850 - (i == 1) * 60, 0.62, t, walk=0.7, back=True, light_k=1.0)
    c.restore()
    if lt < 1.2:  # sparks from the cut-open door, top of frame
        r = random.Random(int(t * 30))
        for i in range(40):
            c.set_source_rgba(1, 0.8, 0.4, r.uniform(0.4, 1)); c.arc(540 + r.uniform(-300, 300), 300 + r.uniform(-60, 200), r.uniform(2, 6), 0, 6.3); c.fill()
    K.vignette(c, 0.6)


def shot_captain(c, t, p):
    c.save(); K.cam(c, lerp(1.5, 1.6, p), 560, 900)
    N.pod_hall(c, t, rows=4, vx=300)
    N.pod(c, 820, 1000, 0.9, t, label="001", glow_k=1.0)
    N.alien(c, 330, 1900, 1.0, t, seam=(0.55, 0.8, 1.0), rifle=False, look=0.8)
    c.restore()
    # pointing arm towards the pod
    c.save(); K.cam(c, lerp(1.5, 1.6, p), 560, 900)
    c.set_source_rgba(0.08, 0.09, 0.12, 1); c.set_line_width(46); c.set_line_cap(1)
    c.move_to(420, 1250); c.line_to(lerp(560, 640, sm(p * 3)), 1160); c.stroke(); c.restore()
    N.particles(c, t, 0.4); K.vignette(c, 0.6)


def shot_open(c, t, p):
    l = T("open"); k = sm((t - l["start"] - 0.4) / 1.6)
    c.save(); K.shake(c, t, l["start"] + 0.4, amp=16); K.cam(c, lerp(1.1, 1.3, p), 540, 960)
    N.pod_hall(c, t, rows=3)
    N.pod(c, 540, 1050, 1.15, t, open_k=k, frost=1 - k, label="001", glow_k=1.0)
    N.fog(c, t * 3, 600, 1600, 0.9 * k, seed=9, n=30)
    if k > 0.6:  # a hand grips the rim
        a = sm((k - 0.6) / 0.3); c.set_source_rgba(0.80, 0.63, 0.52, a); c.arc(395, 700, 34, 0, 6.3); c.fill()
        for f in range(4): c.arc(390 + f * 16, 672, 11, 0, 6.3); c.fill()
    c.restore()
    K.flash(c, t, l["start"] + 0.4, col=ICE, dur=0.2, a=0.6); K.vignette(c, 0.6)


def shot_grave(c, t, p):
    l = T("grave")
    c.save(); K.cam(c, lerp(1.0, 1.25, sm(p)), 540, lerp(1150, 1000, p))
    N.pod_hall(c, t, rows=4)
    N.fog(c, t, 1200, 1900, 0.8, seed=3)
    N.kade(c, 540, lerp(1900, 1830, sm(p)), 1.0, t, eye=0.35 + 0.3 * p, walk=0.6 * (1 - p))
    N.fog(c, t, 1700, 2100, 0.7, seed=4, n=14)
    for x, s_ in ((-40, 1.3), (1120, 1.3)):  # rifle silhouettes in the foreground
        N.alien(c, x, 2500, s_, t, rifle=True, back=True, look=0, light_k=0.8)
    c.restore(); K.vignette(c, 0.65)


def shot_kneel(c, t, p):
    l = T("kneel"); k = sm((t - t_drop) / 0.25)
    c.save(); K.shake(c, t, t_drop + 0.25, amp=24 * k); K.cam(c, lerp(2.2, 2.6, sm(p)), 560, 1000)
    N.pod_hall(c, t, rows=3, lights=1 - 0.6 * k)
    N.kade(c, 540, 1900, 1.0, t, eye=0.6 + 0.4 * k, emotion="angry")
    c.restore()
    N.particles(c, t, 0.6 * k, col=ICE, rise=200)
    K.flash(c, t, t_drop + 0.25, col=(0.85, 0.97, 1), dur=0.25, a=0.85); K.vignette(c, 0.7)


def shot_dark(c, t, p):
    l = T("dark"); lt = t - l["start"]
    c.save(); K.cam(c, lerp(1.0, 1.08, p), 540, 1050)
    N.pod_hall(c, t, rows=5, lights=0.5)
    N.kade(c, 540, 1750, 0.62, t, eye=1.0)
    for i, x in enumerate((140, 330, 750, 940)):
        off = sm((lt - 0.25 - i * 0.18) / 0.1)
        N.alien(c, x, 1950 + (i in (1, 2)) * -80, 0.7, t, rifle=True, light_k=1 - off, look=0.6 if x < 540 else -0.6, recoil=off)
    c.restore(); K.vignette(c, 0.7)


def shot_run(c, t, p):
    l = T("run"); lt = t - l["start"]; te = l["end"] + 0.15
    if lt < 1.4:  # captain runs into the dark
        c.save(); K.cam(c, 1.0, 540, 1000)
        N.pod_hall(c, t, rows=6, lights=0.4)
        N.alien(c, lerp(540, 560, lt), lerp(1700, 1100, sm(lt / 1.4)), lerp(0.7, 0.25, sm(lt / 1.4)), t, rifle=False, walk=1.6, back=True)
        c.restore()
    else:  # pull back: the vault in space, the rule
        q = sm((lt - 1.4) / 2.5)
        c.save(); K.cam(c, lerp(1.8, 1.0, q), 540, lerp(900, 960, q))
        N.space(c, t); N.dead_earth(c, 540, 1950, 760, t); N.vault(c, 540, 760, 0.62, t, runes=1.0)
        N.salvage_ship(c, lerp(560, 1300, q), lerp(1000, 1250, q), 0.35, t, rot=0.25)
        c.restore()
    K.vignette(c, 0.6)
    N.end_card(c, t, te, "KNEEL / OR LEAVE?", "PART 2 \u00b7 TOMORROW 6 PM")


KEYW = {"NEVER", "WAKE", "HUMANS.", "HUMANS", "ELEVEN", "THOUSAND", "001", "GRAVE.", "KNEEL", "KNEEL...", "LEAVE", "PLANET.", "DARK.", "RULE.", "RAN."}
cap = N.make_captions(KEYW)


def subs(c, t):
    if t > T("run")["end"] + 0.2: return
    if t > 2.1: cap(c, t)
    N.hook_text(c, t, "NEVER WAKE", "THE HUMANS", t1=2.1)


K.subtitles = subs
K.SHOTS.update(hook=shot_hook, vault=shot_vault, crew=shot_crew, captain=shot_captain, open=shot_open, grave=shot_grave,
               kneel=shot_kneel, dark=shot_dark, run=shot_run)
K.HARD_CUTS |= {"vault", "open", "grave", "kneel", "dark"}
K.bounds({"kneel": t_drop})

def audio():
    import nwmusic
    o = T("open")["start"]; d = T("dark")["start"]
    nwmusic.build(D, drop=t_drop + 0.25, hard_cuts=("vault", "open", "grave", "dark"), extra=[
        (T("crew")["start"] - 0.2, "metal", 0.6), (T("crew")["start"] + 0.4, "metal", 0.4),
        (o + 0.4, "hiss", 0.9), (o + 0.5, "lock", 0.6),
        (d + 0.25, "powerdown", 0.5), (d + 0.43, "powerdown", 0.45), (d + 0.61, "powerdown", 0.45), (d + 0.79, "powerdown", 0.4),
        (T("run")["start"] + 0.1, "alarm", 0.35)], hum_until=T("run")["start"] + 1.4)


if __name__ == "__main__":
    if sys.argv[1:2] == ["audio"]: audio()
    else: K.main()
