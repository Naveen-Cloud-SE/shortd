"""Make v3 scripts for The Well That Answers from the old ones: tighter lines, cold-open first line, v3 extras."""
import json, sys, os
SRC = "/home/claude/shortd/series/the-well-that-answers/source"
EDITS = {
 1: dict(hook=["THE WELL THAT ANSWERS", "PART 1"], end=("WHAT DOES IT MEAN?", "PART 2", "TOMORROW!"),
         text={"hook": "This well answers any question. Only once.", "once": "One question. Your whole life.",
               "again": "Then the well spoke again. Nobody had asked.", "end": "What does it mean? Part two, tomorrow."},
         music=[["magic", 7, None, "notheh", 0.9], ["suspense", 13, "again", None, 1.0]]),
 2: dict(hook=["THE WELL THAT ANSWERS", "PART 2"], end=("SHOULD RIYA GO?", "PART 3", "TOMORROW!"),
         text={"watch": "He looks the same. But he isn't.", "same": "Same glasses. Same grey coat.",
               "left": "But he wrote with his LEFT hand. The real headmaster was right-handed.",
               "smile": "Then he looked straight at Riya, and smiled a little too wide.", "end": "Should she meet him alone? Comment below."},
         order=["left", "watch", "same", "honesty", "talks", "photos", "smile", "see", "end"],
         music=[["suspense", 13, None, None, 1.0]]),
 3: dict(hook=["THE WELL THAT ANSWERS", "PART 3"], end=("WHO TRAPPED HIM?", "PART 4", "TOMORROW!"),
         text={"ran": "Riya didn't go to his office. She ran to the well.", "leaned": "She leaned over the edge, and asked.",
               "ripple": "The water rippled. A tired voice answered.", "trapped": "The real headmaster. Trapped all along.",
               "end": "But who trapped him? Part four, tomorrow."},
         order=["down", "ran", "yet", "careful", "leaned", "where", "ripple", "voice", "trapped", "end"],
         first_text={"down": "Down here! Help me!"},
         music=[["sad", 5, None, "trapped", 0.8], ["suspense", 23, "trapped", None, 1.0]]),
 4: dict(hook=["THE WELL THAT ANSWERS", "PART 4"], end=("CAN RIYA SAVE HIM?", "FINAL PART", "TOMORROW!"),
         text={"selfish": "I asked this well a selfish question.", "traded": "The well answered, by trading places with him.",
               "steps": "Behind them, footsteps. The fake headmaster.", "glow": "He grabbed the rope, and the water began to glow.",
               "end": "Can Riya save him? Final part, tomorrow."},
         order=["ask", "selfish", "old", "traded", "face", "itself", "steps", "glow", "end"],
         first_text={"ask": "You weren't supposed to ask that."},
         music=[["sad", 5, None, "steps", 0.8], ["suspense", 23, "steps", None, 1.0]]),
 5: dict(hook=["THE WELL THAT ANSWERS", "FINAL PART"], end=("WHAT WOULD YOU ASK?", "THE END", "COMMENT BELOW!"),
         text={"undo": "Nobody can undo the swap. Unless someone gives up a question.", "still": "But the whole village still had theirs.",
               "truth": "Riya ran through the village, telling everyone.", "gift": "One by one, they gave their question as a gift.",
               "undid": "The well glowed brighter, and the swap undid itself.", "quiet": "And the well? Just a well now.",
               "end": "What would you ask the well? Comment below!"},
         music=[["suspense", 23, None, "truth", 1.0], ["magic", 7, "truth", "quiet", 0.9], ["bouncy", 3, "quiet", None, 0.8]]),
}
n = int(sys.argv[1]); e = EDITS[n]
old = json.load(open(f"{SRC}/ep{n:02d}/script.json"))
lines = {l["scene"]: l for l in old["lines"]}
order = e.get("order", [l["scene"] for l in old["lines"]])
out = []
for i, sc in enumerate(order):
    l = dict(lines[sc]); l["text"] = (e.get("first_text", {}) if i == 0 else {}).get(sc, e["text"].get(sc, l["text"])); l["gap"] = 0.3
    l.pop("pause", None)
    if "shot" in l:
        l["shot"] = json.loads(json.dumps(l["shot"]))
        for fx in l["shot"].get("fx", []) + l["shot"].get("over", []):
            if fx[0] == "echo": fx[1]["col"] = [1, 0.86, 0.15]
    if sc == "end": l["shot"] = dict(l["shot"]); l["shot"]["end"] = dict(q=e["end"][0], big=e["end"][1], small=e["end"][2], follow="Follow so you don't miss it" if n < 5 else "Follow for a new story every day")
    out.append(l)
kinds = {"fake": "headmaster"}
s = dict(title=f"The Well That Answers {n} v3", kit="wellkit", cast=old["cast"], kinds=kinds, hook=e["hook"], music=e["music"],
         amb="town", end_art=["riya", "arjun"], out=f"the-well-p{n}-v3.mp4", key=["well", "question", "headmaster", "left", "riya"], lines=out)
d = f"/home/claude/cine/well/w{n}"; os.makedirs(d, exist_ok=True)
json.dump(s, open(f"{d}/script.json", "w"), indent=1, ensure_ascii=False)
print(d, len(out), "lines")
