"""Check narration quality: transcribe each line (does it say the script?) and measure noise/clipping.
usage: python3 checkvoice.py <short_folder>"""
import json, subprocess, sys, re, numpy as np, soundfile as sf, sherpa_onnx

d = sys.argv[1]
W = "/home/claude/models/zv/sherpa-onnx-whisper-base.en/"
asr = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W + "base.en-encoder.onnx", decoder=W + "base.en-decoder.onnx",
                                                 tokens=W + "base.en-tokens.txt", num_threads=2)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/voice.wav", "-ar", "16000", "-ac", "1", f"{d}/_v16.wav"], check=True)
a, sr = sf.read(f"{d}/_v16.wav", dtype="float32")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
bad = 0
for ln in json.load(open(f"{d}/timing.json"))["lines"]:
    seg = a[int(ln["start"] * sr):int(ln["end"] * sr)]
    st = asr.create_stream(); st.accept_waveform(sr, seg); asr.decode_stream(st)
    want, got = norm(ln["text"]), norm(st.result.text)
    hit = sum(1 for w in want if w in got) / max(1, len(want))
    flag = "OK " if hit >= 0.8 else "BAD"
    bad += hit < 0.8
    print(f"{flag} {hit:.0%} | {st.result.text.strip()}")
peak = np.abs(a).max()
w = int(0.05 * sr)
db = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + w] ** 2)) + 1e-9) for i in range(0, len(a) - w, w)])
print(f"peak {20*np.log10(peak):.1f} dBFS | noise floor {np.percentile(db, 10):.1f} dB | speech {np.percentile(db, 90):.1f} dB")
sys.exit(1 if bad else 0)
