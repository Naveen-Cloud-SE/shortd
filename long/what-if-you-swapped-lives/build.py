"""Render the long video in 2 parallel halves, then mix voice + per-chapter music + SFX -> final.mp4 (-14 LUFS)."""
import json, subprocess, sys, os
import numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/shortd/pipeline/tools")
from shortkit import make_music
from bluedoor import fx_whoosh, fx_thud, fx_chime, fx_boing

D = "/home/claude/shortd/long/what-if-you-swapped-lives"
tm = json.load(open(f"{D}/timing.json")); sc = json.load(open(f"{D}/script.json"))["lines"]
total = tm["total"]; lines = [dict(a, shot=b["shot"]) for a, b in zip(tm["lines"], sc)]


def first(shot): return next(l["start"] for l in lines if l["shot"] == shot)


if "video" in sys.argv:
    # split at a chapter boundary near the middle so both halves get similar work
    mid = first("ch3")
    procs = [subprocess.Popen([sys.executable, f"{D}/episode.py", "part", "0", f"{mid}", f"{D}/_part1.mp4"]),
             subprocess.Popen([sys.executable, f"{D}/episode.py", "part", f"{mid}", f"{total}", f"{D}/_part2.mp4"])]
    for p in procs: assert p.wait() == 0
    open(f"{D}/_parts.txt", "w").write(f"file '{D}/_part1.mp4'\nfile '{D}/_part2.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/_parts.txt", "-c", "copy", f"{D}/_video.mp4"], check=True)

if "audio" in sys.argv:
    sr = 48000; n = int(total * sr)
    # music: one mood per chapter, 1.5 s crossfades
    cuts = [0.0, first("ch1"), first("ch2"), first("ch3"), first("ch4"), first("outro"), total]
    moods = [("magic", 3), ("bouncy", 11), ("bouncy", 27), ("magic", 41), ("sad", 5), ("bouncy", 19)]
    music = np.zeros(n); xf = int(1.5 * sr)
    for (a, b), (mood, seed) in zip(zip(cuts[:-1], cuts[1:]), moods):
        i0, i1 = int(a * sr), min(n, int(b * sr) + xf)
        seg = make_music((i1 - i0) / sr + 0.1, sr, seed=seed, mood=mood)[: i1 - i0]
        env = np.ones(len(seg)); f = min(xf, len(seg) // 2)
        env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
        music[i0:i1] += seg * env
    sf.write(f"{D}/_music.wav", music, sr)
    sfx = np.zeros(n)
    def put(t, clip, g):
        i = int(max(0, t) * sr); j = min(n, i + len(clip)); sfx[i:j] += g * clip[: j - i]
    for ch in ("ch1", "ch2", "ch3", "ch4"): put(first(ch) - 0.3, fx_whoosh(sr), 0.7)
    put(first("slipper") + 2.0, fx_thud(sr), 0.9)
    put(first("ant_danger"), fx_thud(sr), 0.6); put(first("ant_danger") + 0.9, fx_thud(sr), 0.6); put(first("ant_danger") + 1.8, fx_thud(sr), 0.6)
    for s in ("midnight1", "back2", "back_ant", "back3"):
        put(next(l["end"] for l in lines if l["shot"] == s and l["speaker"] == ("bixy" if s == "midnight1" else l["speaker"])) - 0.2, fx_chime(sr), 0.5)
    for l in lines:
        if l["shot"].startswith("fact_") and l["speaker"] == "bixy": put(l["start"] - 0.15, fx_boing(sr), 0.25)
    sf.write(f"{D}/_sfx.wav", sfx, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/voice.wav", "-ar", str(sr), "-ac", "1", f"{D}/_v48.wav"], check=True)
    fc = ("[1:a]volume=1.0,apad[v];[2:a]volume=0.26[m];[3:a]volume=0.5[s];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
          "[v1][md][s]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    out = f"{D}/_final.tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/_video.mp4", "-i", f"{D}/_v48.wav", "-i", f"{D}/_music.wav", "-i", f"{D}/_sfx.wav",
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
                    "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True)
    os.replace(out, f"{D}/what-if-you-swapped-lives.mp4")
    print("done", round(total / 60, 2), "min")
