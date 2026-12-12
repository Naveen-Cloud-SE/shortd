"""Narrate script.json in Naveen's cloned voice (ZipVoice, sherpa-onnx). Writes voice.wav + timing.json
in the same format as tts.py. usage: python3 clonevoice.py <short_folder>
Needs: pip install sherpa-onnx soundfile; models in /home/claude/models/zv (see setup_models.sh);
reference voice in pipeline/voice/ref.wav + ref.txt."""
import json, os, sys, subprocess, numpy as np, soundfile as sf, sherpa_onnx

d = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
vdir = os.path.join(here, "..", "voice")
Z = "/home/claude/models/zv/"
M = Z + "i8/sherpa-onnx-zipvoice-distill-int8-zh-en-emilia/"
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    zipvoice=sherpa_onnx.OfflineTtsZipvoiceModelConfig(
        tokens=M + "tokens.txt", encoder=M + "encoder.int8.onnx", decoder=M + "decoder.int8.onnx",
        lexicon=M + "lexicon.txt," + Z + "lexicon-en-us.txt", vocoder=Z + "vocos_24khz.onnx"),
    num_threads=2, provider="cpu"))
tts = sherpa_onnx.OfflineTts(cfg)
ref, rsr = sf.read(os.path.join(vdir, "ref.wav"), dtype="float32")
ref_text = open(os.path.join(vdir, "ref.txt")).read().strip()
s = json.load(open(f"{d}/script.json"))
speed = s.get("clone_speed", 1.0)
steps = s.get("clone_steps", 4)
sr = tts.sample_rate
gap, lead = 0.3, 0.25
out, timing, t = [np.zeros(int(sr * lead), np.float32)], [], lead
import re
W = Z + "sherpa-onnx-whisper-base.en/"
asr = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W + "base.en-encoder.onnx", decoder=W + "base.en-decoder.onnx",
                                                 tokens=W + "base.en-tokens.txt", num_threads=2)
norm = lambda x: re.sub(r"[^a-z0-9 ]", "", x.lower().replace("-", " ")).split()


def score(a, text):
    """Share of script words the recogniser hears, in order (penalises swapped words like ever/never)."""
    n = len(a) // (sr // 16000) if sr % 16000 == 0 else None
    b = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    st = asr.create_stream(); st.accept_waveform(16000, b); asr.decode_stream(st)
    want, got = norm(text), norm(st.result.text)
    # longest common subsequence ratio
    L = [[0] * (len(got) + 1) for _ in range(len(want) + 1)]
    for i in range(len(want)):
        for j in range(len(got)):
            L[i + 1][j + 1] = L[i][j] + 1 if want[i] == got[j] else max(L[i][j + 1], L[i + 1][j])
    return L[-1][-1] / max(len(want), len(got), 1), st.result.text


tries = s.get("clone_tries", 5)
for ln in s["lines"]:
    best = None
    for k in range(tries):
        gc = sherpa_onnx.GenerationConfig()
        gc.reference_audio = ref; gc.reference_sample_rate = rsr; gc.reference_text = ref_text
        gc.num_steps = [steps, steps + 2, steps, steps + 4, steps][k % 5]
        gc.speed = speed * [1.0, 0.97, 0.95, 1.0, 0.93][k % 5]
        gc.extra["min_char_in_sentence"] = "30"
        g = tts.generate(ln["text"], gc)
        cand = np.array(g.samples, dtype=np.float32)
        sc, heard = score(cand, ln["text"])
        if best is None or sc > best[0]:
            best = (sc, cand, heard)
        if sc >= 0.97:
            break
    print(f"  {best[0]:.0%} after {k+1} | {best[2].strip()}", file=sys.stderr)
    a = best[1]
    # trim leading/trailing near-silence
    e = np.abs(a) > 0.01
    if e.any():
        i0, i1 = max(0, np.argmax(e) - int(0.03 * sr)), len(a) - np.argmax(e[::-1]) + int(0.08 * sr)
        a = a[i0:i1]
    dur = len(a) / sr
    timing.append({"scene": ln["scene"], "text": ln["text"], "start": t, "end": t + dur})
    out += [a, np.zeros(int(sr * gap), np.float32)]
    t += dur + gap
raw = f"{d}/_voice_raw.wav"
sf.write(raw, np.concatenate(out), sr)
# polish: gentle denoise of model hiss, presence EQ, light compression, -14 LUFS
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                "highpass=f=70,afftdn=nf=-40:nr=6,equalizer=f=3500:t=q:w=1.2:g=1.5,"
                "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=7",
                "-ar", str(sr), f"{d}/voice.wav"], check=True)
json.dump({"total": t + 0.6, "lines": timing, "voice": "naveen-clone"}, open(f"{d}/timing.json", "w"), indent=1)
print(round(t + 0.6, 2), [round(x["end"] - x["start"], 2) for x in timing])
