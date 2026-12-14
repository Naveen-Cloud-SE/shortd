"""Shared kit for vertical Shorts: background, captions, progress bar, text, render loop.
A short's own file defines SCENES = {name: draw_fn(ctx, p, t)} where p is 0..1 through the scene."""
import json, math, os, subprocess, re, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
FONT = "Montserrat"
BG_TOP, BG_BOT = (0.04, 0.06, 0.13), (0.02, 0.10, 0.20)
BRAND_STROKE = 0  # outline on the channel name (bright backgrounds need it)
FADE_COL = None  # scene-change fade colour; None = BG_TOP (bright stories set a light colour)
ACCENT = (1.0, 0.80, 0.20)      # warm yellow
SKY = (0.35, 0.70, 1.0)
RED = (1.0, 0.33, 0.33)
GREEN = (0.30, 0.90, 0.55)
WHITE = (1, 1, 1)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def seg(p, a, b):
    """0..1 progress of p within [a,b]."""
    return ease((p - a) / max(1e-6, b - a))


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def text(c, s, x, y, size, rgb=WHITE, a=1.0, weight=cairo.FONT_WEIGHT_BOLD, anchor="c", stroke=0):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    c.set_font_size(size)
    xb, yb, ew, eh, xa, ya = c.text_extents(s)
    tx = x - (ew / 2 + xb) if anchor == "c" else (x if anchor == "l" else x - ew - xb)
    ty = y - (eh / 2 + yb)
    c.move_to(tx, ty)
    c.text_path(s)
    if stroke:
        c.set_source_rgba(0, 0, 0, 0.85 * a)
        c.set_line_width(stroke)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    c.set_source_rgba(*rgb, a)
    c.fill()
    return xa


def background(c, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *BG_TOP)
    g.add_color_stop_rgb(1, *BG_BOT)
    c.set_source(g)
    c.paint()
    # slow drifting stars
    for i in range(40):
        x = (i * 263.7 + t * (6 + i % 5)) % W
        y = (i * 487.3) % H
        c.set_source_rgba(1, 1, 1, 0.08 + 0.06 * math.sin(t * 2 + i))
        c.arc(x, y, 2 + i % 3, 0, 2 * math.pi)
        c.fill()


CAPTION = {"words": 3, "y": 1380, "size": 92, "color": (1, 1, 1)}


def caption_chunks(lines, words_per=None):
    words_per = words_per or CAPTION["words"]
    out = []
    for ln in lines:
        words = ln["text"].split()
        groups = [words[i:i + words_per] for i in range(0, len(words), words_per)]
        total = sum(len(" ".join(g)) + 1 for g in groups)
        t = ln["start"]
        dur = ln["end"] - ln["start"]
        for g in groups:
            s = " ".join(g)
            d = dur * (len(s) + 1) / total
            out.append((t, t + d, s))
            t += d
    return out


def captions(c, chunks, t, y=None):
    y = y or CAPTION["y"]
    for a, b, s in chunks:
        if a <= t < b:
            k = ease((t - a) / 0.12)
            size = CAPTION["size"]
            c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
            wd = c.text_extents(s.upper())[2]
            if wd > W - 140: size *= (W - 140) / wd
            size *= (0.85 + 0.15 * k)
            text(c, s.upper(), W / 2, y, size, CAPTION["color"], 1, stroke=14)
            return


def progress(c, t, total):
    c.set_source_rgba(1, 1, 1, 0.15)
    c.rectangle(0, 0, W, 10)
    c.fill()
    c.set_source_rgba(*ACCENT, 1)
    c.rectangle(0, 0, W * t / total, 10)
    c.fill()


def render(folder, scenes, brand="BEYOND FICTION TV"):
    tm = json.load(open(f"{folder}/timing.json"))
    total, lines = tm["total"], tm["lines"]
    chunks = caption_chunks(lines)
    # scene spans: each line's scene runs from its start to next line's start
    spans = []
    for i, ln in enumerate(lines):
        a = 0 if i == 0 else ln["start"] - 0.15
        b = total if i == len(lines) - 1 else lines[i + 1]["start"] - 0.15
        spans.append((a, b, ln["scene"]))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    tmp = f"{folder}/_video.tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    n = int(total * FPS)
    for f in range(n):
        t = f / FPS
        background(c, t)
        for a, b, name in spans:
            if a <= t < b:
                p = (t - a) / (b - a)
                c.save()
                scenes[name](c, p, t - a, b - a)
                c.restore()
                # quick fade in at scene start
                fa = 1 - ease((t - a) / 0.2) if a > 0 else 0
                if fa > 0:
                    c.set_source_rgba(*(FADE_COL or BG_TOP), fa)
                    c.paint()
                break
        text(c, brand, W / 2, 120, 34, ACCENT, 0.9, stroke=BRAND_STROKE)
        captions(c, chunks, t)
        progress(c, t, total)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    assert ff.wait() == 0
    return tmp, total


def snapshot(folder, scenes, times, out_prefix):
    """Draw single frames at given absolute times, for checking."""
    tm = json.load(open(f"{folder}/timing.json"))
    lines, total = tm["lines"], tm["total"]
    chunks = caption_chunks(lines)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    for t in times:
        background(c, t)
        for i, ln in enumerate(lines):
            a = 0 if i == 0 else ln["start"] - 0.15
            b = total if i == len(lines) - 1 else lines[i + 1]["start"] - 0.15
            if a <= t < b:
                c.save(); scenes[ln["scene"]](c, (t - a) / (b - a), t - a, b - a); c.restore()
        text(c, "BEYOND FICTION TV", W / 2, 120, 34, ACCENT, 0.9, stroke=BRAND_STROKE)
        captions(c, chunks, t)
        progress(c, t, total)
        surf.write_to_png(f"{out_prefix}_{t:05.1f}.png")


EARSHOT = None
for _root in ["/root/.claude/plugins/synced"]:
    import glob as _g
    _m = _g.glob(_root + "/*/*/sounds/requestSent.mp3")
    if _m: EARSHOT = os.path.dirname(_m[0])


def make_music(total, sr=48000, bpm=104, seed=0, mood="bouncy"):
    """Original, copyright-free bouncy track: plucked pentatonic melody, bass, soft kick and hats."""
    import numpy as np
    rng = np.random.default_rng(seed)
    n = int(total * sr); out = np.zeros(n)
    if mood == "sad":
        # slow minor piano-like arpeggios over a soft pad: Am F C G
        beat = 60 / 68
        chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 164.81, 196.0), (196.0, 246.94, 293.66)]
        t_all = np.arange(n) / sr
        for k in range(int(total / beat) + 1):
            t0 = k * beat; ch = chords[(k // 4) % 4]
            f = ch[[0, 1, 2, 1][k % 4]] * (2 if k % 8 >= 4 else 1)
            m = int(2.5 * sr); i = int(t0 * sr)
            if i >= n: break
            tt = np.arange(min(m, n - i)) / sr
            env = np.exp(-tt * 2.2) * np.minimum(1, tt / 0.01)
            out[i:i + len(tt)] += 0.25 * env * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt) + 0.08 * np.sin(6 * np.pi * f * tt))
        for k in range(int(total / (4 * beat)) + 1):  # pad
            ch = chords[k % 4]; i = int(k * 4 * beat * sr); m = int(4 * beat * sr)
            if i >= n: break
            tt = np.arange(min(m, n - i)) / sr
            env = np.minimum(1, tt / 1.2) * np.minimum(1, (4 * beat - tt) / 1.2)
            for f in ch:
                out[i:i + len(tt)] += 0.07 * env * np.sin(2 * np.pi * f / 2 * tt)
        fade = int(sr * 1.5); out[-fade:] *= np.linspace(1, 0, fade)
        return out / np.abs(out).max() * 0.8
    if mood == "suspense":
        # ticking clock + low minor pad (D minor -> Bb -> Gm -> A) + sparse plucks: tension without darkness
        beat = 60 / 100
        chords = [(146.83, 174.61, 220.0), (116.54, 146.83, 174.61), (98.0, 116.54, 146.83), (110.0, 138.59, 164.81)]
        for k in range(int(total / (beat / 2)) + 1):  # tick-tock
            i = int(k * beat / 2 * sr)
            if i >= n: break
            tt = np.arange(min(int(0.03 * sr), n - i)) / sr
            f = 2600 if k % 2 == 0 else 2000
            out[i:i + len(tt)] += 0.10 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 260)
        for k in range(int(total / (4 * beat)) + 1):
            ch = chords[k % 4]; i = int(k * 4 * beat * sr)
            if i >= n: break
            tt = np.arange(min(int(4 * beat * sr), n - i)) / sr
            env = np.minimum(1, tt / 0.6) * np.minimum(1, (4 * beat - tt) / 0.6)
            for f in ch:
                out[i:i + len(tt)] += 0.09 * env * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 1.004 * tt))
            out[i:i + len(tt)] += 0.14 * env * np.sin(2 * np.pi * ch[0] / 2 * tt)
            for j, f in enumerate((ch[2] * 2, ch[1] * 2)):  # two plucks per bar
                ii = i + int((1.5 + 2 * j) * beat * sr)
                if ii >= n: continue
                t2 = np.arange(min(int(0.8 * sr), n - ii)) / sr
                out[ii:ii + len(t2)] += 0.12 * np.exp(-t2 * 6) * np.sin(2 * np.pi * f * t2)
        fade = int(sr * 1.5); out[-fade:] *= np.linspace(1, 0, fade); out[:int(sr * .4)] *= np.linspace(0, 1, int(sr * .4))
        return out / np.abs(out).max() * 0.8
    if mood == "magic":
        # wonder/mystery: music-box arpeggios (D major -> B minor) over a warm pad, soft low pulse
        beat = 60 / 84
        chords = [(293.66, 369.99, 440.0), (246.94, 293.66, 369.99), (196.0, 246.94, 293.66), (220.0, 277.18, 329.63)]
        for k in range(int(total / (beat / 2)) + 1):
            t0 = k * beat / 2; ch = chords[int(t0 / (4 * beat)) % 4]
            f = ch[[0, 1, 2, 1, 2, 0, 1, 2][k % 8]] * 2
            i = int(t0 * sr)
            if i >= n: break
            tt = np.arange(min(int(1.2 * sr), n - i)) / sr
            env = np.exp(-tt * 4.5) * np.minimum(1, tt / 0.003)
            out[i:i + len(tt)] += 0.16 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 9))
        for k in range(int(total / (4 * beat)) + 1):
            ch = chords[k % 4]; i = int(k * 4 * beat * sr)
            if i >= n: break
            tt = np.arange(min(int(4 * beat * sr), n - i)) / sr
            env = np.minimum(1, tt / 0.8) * np.minimum(1, (4 * beat - tt) / 0.8)
            for f in ch:
                out[i:i + len(tt)] += 0.08 * env * (np.sin(2 * np.pi * f / 2 * tt) + 0.3 * np.sin(2 * np.pi * f / 2 * 1.003 * tt))
            out[i:i + len(tt)] += 0.12 * env * np.sin(2 * np.pi * ch[0] / 4 * tt)
        fade = int(sr * 1.5); out[-fade:] *= np.linspace(1, 0, fade); out[:int(sr * .5)] *= np.linspace(0, 1, int(sr * .5))
        return out / np.abs(out).max() * 0.8
    beat = 60 / bpm
    keys = [(261.63, [0, 2, 4, 7, 9]), (293.66, [0, 2, 4, 7, 9]), (246.94, [0, 3, 5, 7, 10])]
    root, scale = keys[seed % len(keys)]
    prog = [0, 5, 3, 4]  # bass degrees (I vi IV V in semitones of the scale below)
    prog_semi = [0, 9, 5, 7]

    def pluck(f, dur, amp):
        t = np.arange(int(dur * sr)) / sr
        env = np.exp(-t * 7) * np.minimum(1, t / 0.004)
        return amp * env * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t))

    def add(x, at):
        i = int(at * sr)
        if i >= n: return
        j = min(n, i + len(x)); out[i:j] += x[:j - i]

    step = beat / 2
    pattern = rng.integers(0, len(scale), 16)
    for k in range(int(total / step) + 1):
        t0 = k * step
        bar = int(t0 / (4 * beat)) % 4
        if rng.random() < 0.7 or k % 4 == 0:
            deg = scale[pattern[k % 16]] + (12 if pattern[(k + 3) % 16] > 3 else 0)
            add(pluck(root * 2 ** ((deg + prog_semi[bar]) / 12), 0.35, 0.22), t0)
        if k % 2 == 0:  # bass on beats
            add(pluck(root / 2 * 2 ** (prog_semi[bar] / 12), 0.45, 0.35), t0)
        if k % 4 == 0:  # kick
            t = np.arange(int(0.18 * sr)) / sr
            add(0.5 * np.sin(2 * np.pi * (110 * np.exp(-t * 18) + 45) * t) * np.exp(-t * 14), t0)
        # hats
        t = np.arange(int(0.04 * sr)) / sr
        add(0.05 * rng.standard_normal(len(t)) * np.exp(-t * 90) * (1.6 if k % 2 else 1), t0)
    fade = int(sr * 1.0); out[-fade:] *= np.linspace(1, 0, fade); out[:int(sr * .3)] *= np.linspace(0, 1, int(sr * .3))
    return out / np.abs(out).max() * 0.8


def finish(folder, tmp, total, music=True, seed=None, mood="bouncy", pops=True, extra_sfx=None, music_gain=None):
    """Mix voice + original music (ducked under the voice) + scene-change pops; mux; final.mp4 at -14 LUFS."""
    import numpy as np, soundfile as sf
    sr = 48000
    tm = json.load(open(f"{folder}/timing.json"))
    if seed is None: seed = sum(map(ord, folder))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{folder}/voice.wav", "-ar", str(sr), "-ac", "1", f"{folder}/_v48.wav"], check=True)
    sf.write(f"{folder}/_music.wav", make_music(total, sr, seed=seed, mood=mood) if music else np.zeros(int(total * sr)), sr)
    # sound effects track
    sfx = np.zeros(int(total * sr))
    if EARSHOT and pops:
        def load(name):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{EARSHOT}/{name}", "-ar", str(sr), "-ac", "1", "/tmp/_sfx.wav"], check=True)
            return sf.read("/tmp/_sfx.wav")[0]
        pop, done = load("requestSent.mp3"), load("success.mp3")
        for ln in tm["lines"][1:]:
            i = int(max(0, ln["start"] - 0.2) * sr); j = min(len(sfx), i + len(pop)); sfx[i:j] += 0.5 * pop[:j - i]
        i = int(tm["lines"][-1]["start"] * sr); j = min(len(sfx), i + len(done)); sfx[i:j] += 0.4 * done[:j - i]
    if extra_sfx:  # story-specific effects: callable(sr, n, timing) -> array
        sfx += extra_sfx(sr, len(sfx), tm)
    if music_gain is not None:  # per-sample music level (e.g. drop the music for a twist)
        m, _ = sf.read(f"{folder}/_music.wav"); sf.write(f"{folder}/_music.wav", m * music_gain(sr, len(m), tm), sr)
    sf.write(f"{folder}/_sfx.wav", sfx, sr)
    out = f"{folder}/_final.tmp.mp4"
    fc = ("[1:a]volume=1.0,apad[v];[2:a]volume=0.28[m];[3:a]volume=0.5[s];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
          "[v1][md][s]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", f"{folder}/_v48.wav", "-i", f"{folder}/_music.wav",
                    "-i", f"{folder}/_sfx.wav", "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", out], check=True)
    os.replace(out, f"{folder}/final.mp4")
    return f"{folder}/final.mp4"
