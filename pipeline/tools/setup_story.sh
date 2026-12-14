#!/bin/sh
# One-time setup in a fresh workspace for the locked story style (Sid + bright HD 2D). Everything from pip / GitHub releases.
set -e
pip install -q --break-system-packages kokoro-onnx soundfile cairocffi sherpa-onnx opencv-python-headless
mkdir -p /home/claude/tools /home/claude/models/zv && cp /home/claude/shortd/pipeline/tools/*.py /home/claude/shortd/pipeline/tools/voices.json /home/claude/tools/
cd /home/claude/models
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f kokoro-v1.0.onnx ] || curl -sfL --retry 3 -o kokoro-v1.0.onnx $K/kokoro-v1.0.onnx
[ -f voices-v1.0.bin ] || curl -sfL --retry 3 -o voices-v1.0.bin $K/voices-v1.0.bin
cd zv; R=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -d sherpa-onnx-whisper-base.en ] || { curl -sfL --retry 3 -o w.tar.bz2 $R/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 && tar xjf w.tar.bz2 && rm w.tar.bz2; }
fc-list | grep -qi montserrat || echo "WARNING: Montserrat font missing (captions fall back to another font)"
echo story pipeline ready
