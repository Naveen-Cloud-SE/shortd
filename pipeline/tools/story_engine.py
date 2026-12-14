"""Generic story-shot engine. usage: python3 story_engine.py <folder> render|snap t...
script.json: {"kit": "shadowkit", "kinds": {speaker: person kind}, "mood": "suspense", "lines": [...]}
Each line has a "shot":
  set: name in KIT.SETS          cam: [zoom_start, zoom_end, focus_x, focus_y]
  actors: [[kind, x, y, s, {person kwargs}], ...]   (talks automatically when its speaker is speaking)
  fx: [[name, {args}], ...]      visual fx functions from KIT.VFX, drawn after actors (inside the camera)
  over: [[name, {args}], ...]    fx drawn after the camera (screen space)
  cu: [kind, {person kwargs}]    big close-up in front of a hazed background
  text: [string, y, size, [r,g,b]]
  end: {"q": ..., "sub": ...}
  sfx: [[seconds_after_start, fx_name, gain, {kwargs}], ...]"""
import sys, json, importlib, math
sys.path.insert(0, "/home/claude/tools"); sys.path.insert(0, "/home/claude/bluedoor")
folder = sys.argv[1]
S = json.load(open(f"{folder}/script.json"))
KIT = importlib.import_module(S["kit"])
from bluedoor import *

KINDS = S.get("kinds", {})
TALKERS = {}
for spk, kind in KINDS.items():
    TALKERS.setdefault(kind, []).append(spk)


def talk_of(kind):
    return max([mouth(s) for s in TALKERS.get(kind, [])] or [0.0])


def draw_actor(c, a, t, p):
    kind, x, y, s = a[0], a[1], a[2], a[3]
    kw = dict(a[4]) if len(a) > 4 else {}
    walk_to = kw.pop("walk_to", None)
    if walk_to is not None:
        k = ease(min(1, p / kw.pop("walk_time", 0.7)))
        x = x + (walk_to - x) * k
        kw.setdefault("walk", 1.6 * (1 - k))
    else:
        kw.pop("walk_time", None)
    shadow = kw.pop("shadow", None)
    if shadow:
        KIT.shadow_of(c, x, y, s, kind, t, **shadow)
    draw = KIT.DRAW.get(kind)
    if draw:
        draw(c, x, y, s, t, talk=talk_of(kind), **kw)
    else:
        person(c, x, y, s, kind, t=t, talk=talk_of(kind), blink_seed=(hash(kind) % 100) / 37, **kw)


def make(line):
    sh = line["shot"]

    def scene(c, p, t, d):
        cam = sh.get("cam", [1.0, 1.0, W / 2, H / 2])
        z = cam[0] + (cam[1] - cam[0]) * ease(p)
        c.save(); camera(c, z, cam[2], cam[3])
        KIT.SETS[sh.get("set", "plain")](c, t, p, **sh.get("set_args", {}))
        for a in sh.get("actors", []):
            draw_actor(c, a, t, p)
        for name, args in sh.get("fx", []):
            KIT.VFX[name](c, p, t, **args)
        c.restore()
        if "cu" in sh:
            haze(c, sh.get("haze", 0.14))
            kind, kw = sh["cu"][0], dict(sh["cu"][1]) if len(sh["cu"]) > 1 else {}
            c.save(); camera(c, 1.0 + 0.05 * p)
            draw = KIT.DRAW.get(kind)
            if draw: draw(c, W / 2 - 20, 2350, 2.0, t, talk=talk_of(kind), **kw)
            else: person(c, W / 2 - 20, 2350, 2.0, kind, t=t, talk=talk_of(kind), blink_seed=0.5, **kw)
            c.restore()
        for name, args in sh.get("over", []):
            KIT.VFX[name](c, p, t, **args)
        if "text" in sh:
            s_, y_, size, col = sh["text"]
            text(c, s_, W / 2, y_, size, tuple(col), seg(p, 0.1, 0.25), stroke=12)
        if "end" in sh:
            end_question(c, p, t, sh["end"]["q"], sub=sh["end"].get("sub", "Comment below"))
    return scene


scenes = {ln["scene"]: make(ln) for ln in S["lines"]}
events = []
for ln in S["lines"]:
    for off, name, g, kw in ln["shot"].get("sfx", []):
        events.append((ln["scene"], off, name, g, kw))
KIT.register_fx()
episode(folder, scenes, events=events, duck=[tuple(d) for d in S.get("duck", [])], mood=S.get("mood", "suspense"))
