#!/bin/sh
# One-time setup in a fresh workspace for the cloned voice (ZipVoice via sherpa-onnx). All from GitHub releases.
set -e
pip install -q --break-system-packages sherpa-onnx soundfile cairocffi
Z=/home/claude/models/zv; mkdir -p $Z/i8; cd $Z
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -f vocos_24khz.onnx ] || curl -sfL --retry 3 -o vocos_24khz.onnx $R/vocoder-models/vocos_24khz.onnx
[ -f lexicon-en-us.txt ] || curl -sfL --retry 3 -o lexicon-en-us.txt $R/tts-models/lexicon-en-us.txt
if [ ! -d i8/sherpa-onnx-zipvoice-distill-int8-zh-en-emilia ]; then
  curl -sfL --retry 3 -o i8.tar.bz2 $R/tts-models/sherpa-onnx-zipvoice-distill-int8-zh-en-emilia.tar.bz2 && tar xjf i8.tar.bz2 -C i8 && rm i8.tar.bz2
fi
if [ ! -d sherpa-onnx-whisper-base.en ]; then
  curl -sfL --retry 3 -o w.tar.bz2 $R/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 && tar xjf w.tar.bz2 && rm w.tar.bz2
fi
echo models ready
# Naveen's voice reference lives in the PRIVATE repo Naveen-Cloud-SE/voice (ref.wav + ref.txt).
# Attach it with add_repo (read), clone to /home/claude/voice-repo, then:
if [ -f /home/claude/voice-repo/ref.wav ]; then
  mkdir -p /home/claude/shortd/pipeline/voice
  ffmpeg -v error -y -i /home/claude/voice-repo/ref.wav -ac 1 -ar 24000 /home/claude/shortd/pipeline/voice/ref.wav
  cp /home/claude/voice-repo/ref.txt /home/claude/shortd/pipeline/voice/ref.txt && echo voice reference ready
fi
