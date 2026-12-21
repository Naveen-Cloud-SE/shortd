import json, os, sys, re
SRC = "/home/claude/shortd/series/super-sid/source"
E = {
 1: dict(text={"float": "I woke up... floating.", "laser": "Then I sneezed. Lasers shot out of my eyes.", "bus": "I ran faster than the school bus.",
               "car": "I lifted a car. One hand.", "scream": "Then, near the clock tower, someone screamed.", "end": "A job for me. Part two, tomorrow."},
         hook=["SUPER SID", "PART 1"], end=dict(big="PART 2", small="TOMORROW!", follow="Follow so you don't miss it"),
         music=[["bouncy", 3, None, "scream", 0.9], ["suspense", 13, "scream", None, 1.0]]),
 2: dict(text={"kite": "Her kite was stuck on the clock tower!", "cry": "My kite! It's gone forever!", "fly": "I flew past the birds, past the clouds...",
               "flip": "grabbed the kite, and did a super flip.", "cheer": "The whole town cheered. I was famous!", "nopower": "No powers. No cape. Just my blanket.",
               "sleep": "Five more minutes. I have a city to save.", "end": "Ever had a dream like this? Comment below!"},
         drop=["maybe"], hook=["SUPER SID", "PART 2"], end=dict(big="THE END", small="COMMENT BELOW!"),
         music=[["magic", 7, None, "wake", 0.9], ["bouncy", 3, "wake", None, 0.9]]),
}
n = int(sys.argv[1]); e = E[n]; ep = f"{SRC}/ep{n:02d}"
old = json.load(open(f"{ep}/script.json"))
src = open(f"{ep}/scenes.py").read()
m = re.search(r"events=(\[.*?\]),\s*\n\s*duck", src, re.S)
ev = eval(m.group(1)) if m else []
lines = [dict(scene=l["scene"], speaker=l["speaker"], text=e["text"].get(l["scene"], l["text"]), gap=0.3) for l in old["lines"] if l["scene"] not in e.get("drop", [])]
s = dict(title=f"Super Sid {n} v3", cast=old["cast"], scenes=f"{ep}/scenes.py", hook=e["hook"], end=e["end"], music=e["music"],
         amb="town", out=f"super-sid-p{n}-v3.mp4", sfx=[list(x) for x in ev], key=["sid", "super", "kite", "lasers", "floating"], lines=lines)
d = f"/home/claude/cine/sid/s{n}"; os.makedirs(d, exist_ok=True); json.dump(s, open(f"{d}/script.json", "w"), indent=1); print(d)
