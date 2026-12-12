"""Shared kit for vertical Shorts: background, captions, progress bar, text, render loop.
A short's own file defines SCENES = {name: draw_fn(ctx, p, t)} where p is 0..1 through the scene."""
import json, math, subprocess, re, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
FONT = "Montserrat"
BG_TOP, BG_BOT = (0.04, 0.06, 0.13), (0.02, 0.10, 0.20)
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


def caption_chunks(lines, words_per=3):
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


def captions(c, chunks, t, y=1380):
    for a, b, s in chunks:
        if a <= t < b:
            k = ease((t - a) / 0.12)
            size = 92
            c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
            wd = c.text_extents(s.upper())[2]
            if wd > W - 140: size *= (W - 140) / wd
            size *= (0.85 + 0.15 * k)
            text(c, s.upper(), W / 2, y, size, WHITE, 1, stroke=14)
            return


def progress(c, t, total):
    c.set_source_rgba(1, 1, 1, 0.15)
    c.rectangle(0, 0, W, 10)
    c.fill()
    c.set_source_rgba(*ACCENT, 1)
    c.rectangle(0, 0, W * t / total, 10)
    c.fill()


def render(folder, scenes, brand="EVERYDAY SECRETS"):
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
                    c.set_source_rgba(*BG_TOP, fa)
                    c.paint()
                break
        text(c, brand, W / 2, 120, 34, ACCENT, 0.9)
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
        text(c, "EVERYDAY SECRETS", W / 2, 120, 34, ACCENT, 0.9)
        captions(c, chunks, t)
        progress(c, t, total)
        surf.write_to_png(f"{out_prefix}_{t:05.1f}.png")


def finish(folder, tmp, total, music=True):
    """Mix narration + soft pad, mux, write final.mp4."""
    import numpy as np, soundfile as sf
    v, sr = sf.read(f"{folder}/voice.wav")
    n = int(total * sr)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    if music:
        t = np.arange(n) / sr
        pad = np.zeros(n)
        chords = [(220.0, 277.18, 329.63), (196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)]
        for i, ch in enumerate(chords * 10):
            a, b = int(i * 4 * sr), int((i + 1) * 4 * sr)
            if a >= n: break
            b = min(b, n); tt = t[a:b] - t[a]
            env = np.minimum(1, tt / 1.0) * np.minimum(1, (4 - tt) / 1.0)
            for fq in ch:
                pad[a:b] += np.sin(2 * np.pi * fq * tt) * env + 0.3 * np.sin(2 * np.pi * fq * 2 * tt) * env
        pad = pad / np.abs(pad).max() * 0.035  # quiet bed under the voice
        v = v + pad
    sf.write(f"{folder}/_mix.wav", v / max(1, np.abs(v).max()), sr)
    out = f"{folder}/_final.tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{folder}/_mix.wav", "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    import os
    os.replace(out, f"{folder}/final.mp4")
    return f"{folder}/final.mp4"
