"""Re-render an older scenes.py episode (Super Sid, Bixy, ...) in the v3 engine.

The old scene functions (c, p, t, d) already draw hd2d characters; this runs them unchanged inside v3kit so the
episode gets the v3 finish: new voice timing + lip sync, hard cuts with flash, Lilita subtitles, Luckiest Guy hook
title, the v3 end card and the v3 mix at -14 LUFS.

Folder needs script.json (v3: lines with scene/speaker/text/gap, plus "scenes": path to the old scenes.py,
"hook": [l1, l2], "end": {"big", "small", "follow"}, "music": [[mood, seed, from_scene|null, to_scene|null, gain]],
"amb", "out", "xf": [scenes that crossfade]) and voice.wav/timing.json from tts_cast.py.
usage: python3 v3shim.py <folder> [stills [t ...] | audio]"""
import sys, json, math, runpy
sys.path.insert(0, "/home/claude/shortd/pipeline/tools"); sys.path.insert(0, "/home/claude/tools")
import v3kit as K
from v3kit import W, H, sm, ftext
import hd2d

D = sys.argv[1]
S = json.load(open(f"{D}/script.json"))
K.init(D)
hd2d.load_audio(D)
T = K.T
CAPTURED = {}
END = S.get("end", {})


def end_question(c, p, t, q, sub="Comment below", split=0.5):
    if p < split:
        c.select_font_face("Luckiest Guy"); c.set_font_size(96); wq = c.text_extents(q)[4]
        size = 96 * min(1.0, 960 / max(1, wq))
        ftext(c, q, W / 2, 330, size, font="Luckiest Guy", fill=(1, 0.86, 0.15), stroke=(0.15, 0.1, 0.4), sw=16 * size / 96, a=sm(p * 6))
        if sub: ftext(c, sub, W / 2, 450, 56, a=sm(p * 6 - 0.5))
    else:
        c.push_group(); K.end_card(c, t, (p - split) / (1 - split), END.get("big", "THE END"), END.get("small", "COMMENT BELOW!"),
                                   follow=END.get("follow", "Follow for a new story every day")); pat = c.pop_group()
        c.set_source(pat); c.paint_with_alpha(sm((p - split) / 0.12))


def capture(folder, scenes, **kw): CAPTURED.update(scenes)


import importlib
for modname in S.get("patch", ["bluedoor", "minutethief", "supersid", "story_common"]):
    try:
        m = importlib.import_module(modname); m.episode = capture; m.end_question = end_question
        if modname in ("hd2d", "shortkit"): m.run = capture
    except Exception:
        pass
sys.argv = [sys.argv[0], D] + sys.argv[2:]
runpy.run_path(S["scenes"], run_name="__main__")
ARGS = sys.argv[2:]

for i, ln in enumerate(S["lines"]):
    fn = CAPTURED[ln["scene"]]
    def shot(c, t, p, fn=fn, ln=ln):
        l = T(ln["scene"]); fn(c, min(1.0, max(0.002, p)), t, l["end"] - l["start"])
    K.SHOTS[ln["scene"]] = shot
    if i > 0 and ln["scene"] not in S.get("xf", []): K.HARD_CUTS.add(ln["scene"])
    for w in ln["text"].split():
        lw = w.lower().strip(",.?!…")
        if w[0].isupper() and len(lw) > 3 and lw not in ("then", "they", "what", "this", "that", "will", "just", "okay", "outside"): K.KEY.add(lw)
K.KEY |= set(S.get("key", []))
if S.get("hook"): K.HOOK = (S["hook"][0], S["hook"][1], 0.3, 2.2)
last = S["lines"][-1]; st = T(last["scene"])["start"] - 0.3; K.SUBS_UNTIL[last["scene"]] = st + 0.5 * (K.TOTAL - st)
K.bounds()


def audio():
    from bluedoor import fx_chime, fx_whoosh, fx_thud, fx_rise, fx_drone, fx_creak, fx_boing
    sr = K.SR
    FX = dict(chime=lambda **k: fx_chime(sr, **k), whoosh=lambda dur=1.2, **k: fx_whoosh(sr, dur), thud=lambda **k: fx_thud(sr),
              rise=lambda dur=1.5, **k: fx_rise(sr, dur), drone=lambda dur=3.0, **k: fx_drone(sr, dur), creak=lambda dur=1.0, **k: fx_creak(sr, dur),
              boing=lambda **k: fx_boing(sr))
    cues = [(0.0, fx_thud(sr), 0.5)]
    for i, ln in enumerate(S["lines"]):
        if i > 0 and ln["scene"] not in S.get("xf", []): cues.append((T(ln["scene"])["start"] - 0.32, fx_whoosh(sr, 0.35), 0.18))
    for sc, off, name, g, kw in S.get("sfx", []):
        if name in FX and any(l["scene"] == sc for l in S["lines"]): cues.append((T(sc)["start"] + off, FX[name](**kw), min(0.6, g * 2.5)))
    music = []
    for mood, seed, a, b, g in S.get("music", [["bouncy", 3, None, None, 0.9]]):
        t0 = 0 if a is None else max(0, T(a)["start"] - 0.3); t1 = K.TOTAL if b is None else T(b)["start"]
        if t1 - t0 > 2.0: music.append((mood, seed, t0, t1, g))
    K.mix(music, cues, amb=S.get("amb", "town"), out_name=S.get("out", "final.mp4"))


if __name__ == "__main__":
    if ARGS and ARGS[0] == "audio": audio()
    else: K.main([sys.argv[0]] + ARGS)
