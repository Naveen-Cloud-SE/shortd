V=/home/claude/shortd/pipeline/tools
for n in "$@"; do
  d=$(python3 build.py $n); cd $d
  python3 $V/tts_cast.py . > tts.log 2>&1
  python3 $V/v3shim.py . stills > st.log 2>&1 && python3 $V/v3shim.py . > render.log 2>&1 && python3 $V/v3shim.py . audio >> render.log 2>&1 && echo "done $n $(tail -1 tts.log | cut -c1-6)" || echo "FAIL $n"
  cd /home/claude/cine/eday
done
