import json, os, sys, re
n = sys.argv[1]
if n == "bixy":
    ep = "/home/claude/shortd/series/bixy-challenges/source/ep01"; hook = ["ODD ONE OUT", "CHALLENGE #1"]; out = "bixy-p1-v3.mp4"; d = "/home/claude/cine/eday/bixy1"
else:
    n = int(n); ep = f"/home/claude/shortd/series/things-you-use-every-day/source/ep{n:02d}"; hook = ["THINGS YOU USE", f"EVERY DAY #{n}"]
    out = f"everyday-p{n}-v3.mp4"; d = f"/home/claude/cine/eday/e{n}"
s = json.load(open(f"{ep}/script.json"))
scenes = f"{ep}/scenes.py" if os.path.exists(f"{ep}/scenes.py") else "/home/claude/tools/everyday_ep.py"
sfx = []
if scenes.startswith(ep):
    m = re.search(r"events=(\[.*?\]),\s*\n\s*duck", open(scenes).read(), re.S); sfx = [list(x) for x in eval(m.group(1))] if m else []
for l in s["lines"]: l["gap"] = min(l.get("gap", 0.3), 0.3)
s.update(scenes=scenes, hook=hook, end=dict(big="WHAT NEXT?", small="COMMENT BELOW!"), music=[["bouncy", 3, None, None, 0.85]],
         amb="room", out=out, sfx=sfx, xf=[], key=["bixy", "sid"])
os.makedirs(d, exist_ok=True); json.dump(s, open(f"{d}/script.json", "w"), indent=1, ensure_ascii=False); print(d)
