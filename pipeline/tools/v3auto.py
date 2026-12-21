"""Generic v3 renderer for the older story series (The Well, Super Sid, Everyday, Bixy...).

Reads a v3 script.json whose lines still carry the old "shot" spec (set, set_args, cam, cu, actors, fx, over, end, sfx)
and draws it with the v3 engine: lip-synced hd2d people, v3 camera, hard cuts with flash, Lilita subtitles,
Luckiest Guy hook title and end card, synthesized music + sfx mixed to -14 LUFS.

Top-level keys used besides lines/cast:
  kit      module name with SETS / VFX / DRAW (wellkit, supersid, ...)
  kinds    speaker -> person kind (for lip sync); speakers not listed use their own name
  hook     [line1, line2]          title over the cold open
  music    [[mood, seed, from_scene, to_scene_or_null, gain], ...]
  amb      'town' | 'room' | 'beach' | null
  end_art  [kind, kind]            small figures on the end card
  key      extra words to colour gold in subtitles
Per line, optional: "xf": true (crossfade instead of hard cut), "shake": seconds after line start.
usage: python3 v3auto.py <folder> [stills [t ...] | audio]"""
import sys, json, math, importlib
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
import v3kit as K
from v3kit import W, H, sm, lerp, cam, shake, vignette, glow, ftext
import hd2d
import cairocffi as cairo

D = sys.argv[1]
S = json.load(open(f"{D}/script.json"))
KIT = importlib.import_module(S["kit"])
if hasattr(KIT, "register_fx"): KIT.register_fx()
K.init(D)
T = K.T
KINDS = S.get("kinds", {})
SPEAKERS_OF = {}
for spk in S.get("cast", {}):
    SPEAKERS_OF.setdefault(KINDS.get(spk, spk), []).append(spk)


def talk_of(kind):
    return max([K.talk(s, hd2d.T_ABS[0]) for s in SPEAKERS_OF.get(kind, [kind])] or [0.0])


def draw_person(c, kind, x, y, s, t, kw):
    kw = dict(kw)
    kw.pop("walk_time", None)
    shadow = kw.pop("shadow", None)
    if shadow and hasattr(KIT, "shadow_of"): KIT.shadow_of(c, x, y, s, kind, t, **shadow)
    draw = getattr(KIT, "DRAW", {}).get(kind)
    c.save(); c.translate(x, y); c.rotate(0.012 * math.sin(t * 1.3 + (hash(kind) % 7))); c.translate(-x, -y)
    if draw: draw(c, x, y, s, t, talk=talk_of(kind), **kw)
    else: hd2d.person(c, x, y, s=s, kind=kind, t=t, talk=talk_of(kind), blink_seed=(hash(kind) % 100) / 37, **kw)
    c.restore()


def actor(c, a, t, p):
    kind, x, y, s = a[0], a[1], a[2], a[3]
    kw = dict(a[4]) if len(a) > 4 else {}
    wt = kw.pop("walk_to", None)
    if wt is not None:
        k = sm(min(1, p / kw.get("walk_time", 0.7))); x = x + (wt - x) * k; kw.setdefault("walk", 1.0 * (1 - k))
    draw_person(c, kind, x, y, s, t, kw)


def end_q(c, t, p, q, big, small, follow, split=0.5):
    if p < split:
        c.select_font_face("Luckiest Guy"); c.set_font_size(96); wq = c.text_extents(q)[4]
        size = 96 * min(1.0, 960 / max(1, wq))
        ftext(c, q, W / 2, 330, size, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.1, 0.4), sw=16 * size / 96, a=sm(p * 6))
    else:
        art = None
        if S.get("end_art"):
            ks = S["end_art"]
            def art(c, t):
                for i, k in enumerate(ks): draw_person(c, k, (i - (len(ks) - 1) / 2) * 260, 560, 0.62, t, {"emotion": "smile"})
        c.push_group(); K.end_card(c, t, (p - split) / (1 - split), big, small, follow=follow, art=art); pat = c.pop_group()
        c.set_source(pat); c.paint_with_alpha(sm((p - split) / 0.12))


def make(line):
    sh = line.get("shot", {})

    def shot(c, t, p):
        z0, z1, fx, fy = sh.get("cam", [1.0, 1.0, W / 2, 1100])
        c.save()
        if "shake" in line: shake(c, t, T(line["scene"])["start"] + line["shake"], 10)
        cam(c, lerp(z0, z1, sm(p)), fx, fy, slack=0, clamp_y=True)
        KIT.SETS[sh.get("set", "plain")](c, t, p, **sh.get("set_args", {}))
        for a in sh.get("actors", []): actor(c, a, t, p)
        for name, args in sh.get("fx", []): KIT.VFX[name](c, p, t, **args)
        c.restore()
        if "cu" in sh:
            c.set_source_rgba(1, 1, 1, 0.10); c.paint()
            kind, kw = sh["cu"][0], dict(sh["cu"][1]) if len(sh["cu"]) > 1 else {}
            c.save(); z = 1.0 + 0.06 * sm(p); c.translate(W / 2, 1500); c.scale(z, z); c.translate(-W / 2, -1500)
            draw_person(c, kind, 540, 2600, 2.1, t, kw); c.restore()
        for name, args in sh.get("over", []): KIT.VFX[name](c, p, t, **args)
        vignette(c, 0.45)
        if "end" in sh:
            e = sh["end"]
            end_q(c, t, p, e["q"], e.get("big", "THE END"), e.get("small", "COMMENT BELOW!"), e.get("follow", "Follow for a new story every day"))
    return shot


prev = None
for ln in S["lines"]:
    K.SHOTS[ln["scene"]] = make(ln)
    if prev is not None and not ln.get("xf"): K.HARD_CUTS.add(ln["scene"])
    prev = ln
    for w in ln["text"].split():
        if w[0].isupper() and len(w) > 3 and w.lower().strip(",.?!") not in ("then", "they", "what", "this", "that", "will", "only"):
            K.KEY.add(w.lower().strip(",.?!…"))
K.KEY |= set(S.get("key", []))
if S.get("hook"): K.HOOK = (S["hook"][0], S["hook"][1], 0.3, 2.2)
last = S["lines"][-1]
if "end" in last.get("shot", {}):
    st = T(last["scene"])["start"] - 0.3; K.SUBS_UNTIL[last["scene"]] = st + 0.5 * (K.TOTAL - st)
K.bounds()


def audio():
    from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
    sr = K.SR
    FX = dict(chime=lambda **k: fx_chime(sr, **k), whoosh=lambda dur=1.2, **k: fx_whoosh(sr, dur), thud=lambda **k: fx_thud(sr),
              rise=lambda dur=1.5, **k: fx_rise(sr, dur), drone=lambda dur=3.0, **k: fx_drone(sr, dur), creak=lambda dur=1.0, **k: fx_creak(sr, dur),
              boing=lambda **k: fx_boing(sr))
    cues = []
    for i, ln in enumerate(S["lines"]):
        st = T(ln["scene"])["start"]
        if i > 0 and not ln.get("xf"): cues.append((st - 0.32, fx_whoosh(sr, 0.35), 0.18))
        for off, name, g, kw in ln.get("shot", {}).get("sfx", []):
            if name in FX: cues.append((max(0, st + off), FX[name](**kw), min(0.6, g * 2.5)))
    cues.append((0.0, fx_thud(sr), 0.5))
    music = []
    for mood, seed, a, b, g in S.get("music", [["suspense", 13, None, None, 1.0]]):
        t0 = 0 if a is None else max(0, T(a)["start"] - 0.3); t1 = K.TOTAL if b is None else T(b)["start"]
        if t1 - t0 > 2.0: music.append((mood, seed, t0, t1, g))
    K.mix(music, cues, amb=S.get("amb", "town"), out_name=S.get("out", "final.mp4"))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "audio": audio()
    else: K.main([sys.argv[0]] + sys.argv[2:])
