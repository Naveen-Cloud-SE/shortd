"""Generic Sid + Bixy episode builder. usage: python3 everyday_ep.py <folder> render|snap t...
script.json lines carry: scene, speaker, text, shot (hook|popin|sid|holo|end), plus
  prop + variant for hook/holo shots, emo for sid shots, q (+ sub) for the end shot."""
import sys, json, math
sys.path.insert(0, "/home/claude/tools")
from everyday_props import *

folder = sys.argv[1]
S = json.load(open(f"{folder}/script.json"))
TOPIC = S.get("prop", "fuel")


def room_bg(c, t, zoom=1.25, white=0.1):
    c.save(); camera(c, zoom, W / 2, 900); sid_room(c, t); c.restore(); haze(c, white)


def sid_cu(c, p, t, emo="neutral", talk=True, look=0.3, **kw):
    c.save(); camera(c, 1.0 + 0.04 * p)
    person(c, W / 2 - 60, 2350, 2.0, "sid", t=t, emotion=emo, talk=mouth("sid") if talk else 0, look=look, blink_seed=0.5, **kw)
    c.restore()


def thought(c, x, y, r, t, k, draw):
    """Thought bubble with a mini version of the prop inside."""
    if k <= 0.02: return
    c.save(); c.translate(x, y); c.scale(k, k)
    for i, (dx, dy, rr) in enumerate(((-r * 0.9, r * 1.25, 18), (-r * 0.65, r * 1.0, 28))):
        c.set_source_rgba(1, 1, 1, 0.95); c.arc(dx, dy, rr, 0, 7); c.fill()
    c.set_source_rgba(1, 1, 1, 0.95); c.arc(0, 0, r, 0, 7); c.fill()
    c.set_source_rgba(0.35, 0.7, 1, 0.9); c.set_line_width(6); c.arc(0, 0, r, 0, 7); c.stroke()
    c.save(); c.arc(0, 0, r - 10, 0, 7); c.clip()
    sc = (r * 2) / 900; c.scale(sc, sc); c.translate(-CX, -CY); draw()
    c.restore(); c.restore()


def make(line):
    shot = line["shot"]; prop = PROPS[line.get("prop", TOPIC)]; var = line.get("variant", "icon")

    def hook(c, p, t, d):
        room_bg(c, t)
        sid_cu(c, p, t, "neutral" if p < 0.25 else "shock", look=0.6)
        thought(c, 800, 560, 210, t, ease(seg(p, 0.05, 0.25)), lambda: prop(c, 1.0, t, var))
        text(c, "?", 980, 330, 120, (1, 0.8, 0.2), seg(p, 0.3, 0.45), stroke=12)

    def popin(c, p, t, d):
        room_bg(c, t)
        sid_cu(c, p, t, "shock", talk=False, look=0.8)
        k = ease(seg(p, 0, 0.35))
        bixy(c, 1300 - 380 * k, 640, 0.8, t, talk=mouth("bixy"), wave=1.0 * (1 - seg(p, 0.6, 0.85)))
        sparkles(c, t, 12, (600, 450, 1050, 1000), (0.6, 0.9, 1), 20, k)

    def sid(c, p, t, d):
        room_bg(c, t)
        sid_cu(c, p, t, line.get("emo", "neutral"), look=0.7, sweat=1.0 if line.get("sweat") else 0)
        bixy(c, 920, 640, 0.8, t, talk=mouth("bixy"), thumb=1.0 if line.get("emo") == "smile" else 0)
        if line.get("emo") == "smile":
            sparkles(c, t, 10, (100, 300, 700, 900), (1, 0.95, 0.6), 20)

    def holo_shot(c, p, t, d):
        room_bg(c, t, 1.4, 0.25)
        holo(c, W / 2, 1000, 900, 1080, ease(seg(p, 0, 0.12)) if line.get("first") else 1.0, t)
        prop(c, p, t, var)
        bixy(c, 930, 400, 0.62, t, talk=mouth("bixy"), thumb=seg(p, 0.7, 0.85) if line.get("thumb") else 0)

    def end(c, p, t, d):
        c.save(); camera(c, 1.05, W / 2, 1100); sid_room(c, t)
        person(c, 420, 1800, 0.8, "sid", t=t, emotion="smile", arm_out=0.9, blink_seed=0.5)
        bixy(c, 720, 1050, 0.6, t, talk=mouth("bixy"), wave=1.0, thumb=1.0)
        c.restore()
        end_question(c, p, t, line["q"], sub=line.get("sub", "Comment below"))

    return dict(hook=hook, popin=popin, sid=sid, holo=holo_shot, end=end)[shot]


seen = set()
for ln in S["lines"]:  # first hologram shot zooms the screen in
    if ln["shot"] == "holo" and "holo" not in seen:
        ln["first"] = True; seen.add("holo")
scenes = {ln["scene"]: make(ln) for ln in S["lines"]}
events = [(S["lines"][0]["scene"], 0.0, "boing", 0.12, {}), (S["lines"][1]["scene"], 0.0, "rise", 0.15, {"dur": 0.8}),
          (S["lines"][1]["scene"], 0.5, "chime", 0.2, {"base": 1568})]
for ln in S["lines"]:
    if ln.get("first"): events.append((ln["scene"], 0.0, "chime", 0.12, {"base": 2093}))
    if ln.get("thumb"): events.append((ln["scene"], 1.0, "chime", 0.12, {"base": 1318.5}))
episode(folder, scenes, events=events, duck=[], mood="bouncy")
