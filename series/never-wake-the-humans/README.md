# Never Wake the Humans (6 parts, style test)

Dark sci-fi aura series. Plan doc: https://claude.ai/artifact/HkdtbwHNuvAznxg7y5JRNH

Status (20 Dec 2026): Ep 1 made in two styles for Naveen to compare. NOT approved, NOT uploaded or scheduled.
- ep01-dark-2d.mp4: AURA-style 2D (pipeline/tools/nwkit.py + nwmusic.py), 28.8 s.
- ep01-lego.mp4: brick-toy 3D, 12 fps stop-motion (pipeline/tools/brick3d.py, moderngl EGL), 28.8 s.
- ep01-lego-v2.mp4 (20 Dec, 12:50 IST): Lego re-edit per Naveen's directive: eye-macro cold open, title after the hook, expressive faces (blinks, gaze, brows, mouths), brighter per-scene colour, dynamic cameras, sentence captions, staged sound with silences, ends on KNEEL OR LEAVE? + Part 2 teaser. 31.3 s. Source: source/ep01v2/render.py.
- Scripts for Ep 2-6 are in source/epNN/script.json (tightened to ~27-33 s per the 18 Dec retention rules).

Voices (Kokoro, no cloning): narrator = AURA I narrator (am_onyx 0.7 + bm_george 0.3, -2 st, epic); Kade = bm_lewis 0.6 + am_onyx 0.4, -3 st, villain fx.
Build: tts_cast.py <ep> -> checkvoice.py -> render.py stills/video -> render.py audio.
- ep01-lego-v3.mp4 (20 Dec, ~14:00 IST): final polish + audio revision. Per-line expressive delivery (tts_expr.py), character idle life, mechanical pod opening, rifle short-out with shockwave, continuous close-up camera, captions placed away from faces, fleet pull-back teaser.
  Score uses Naveen's own tracks (not stored in this repo; licensed by him): Futuristic Mystery (intro), Corporate Power (primary, two sections), Void Protocol (bass layer, retuned to D, tempo-matched), Sci-Fi Tension (card + warship hits). Cyberwave Underscore not used (key clash).
- ep01-lego-v4.mp4 (20 Dec): final film pass: reaction cut inside the 'grave' line, volumetric light shafts + flashlight beams + dust, fleet reveal held 3.9 s with engines facing camera, sub-octave double on Kade's last line, hard-cut ending. 32.4 s, -13.9 LUFS.
- ep01-final.mp4 (20 Dec, 16:50 IST): v4 film pass with Naveen's ElevenLabs v4 voice takes (10 lines, made by him), light per-character treatment, re-timed shots/captions (word highlights follow voiced frames), reaction cut moved into the pause before 'grave'. 37.5 s, -13.5 LUFS, peak -1.3 dB, no black frames. Voice files are not stored in the repo.
- ep01-final.mp4 replaced (20 Dec, ~17:40 IST): final polish: captain talk/laugh/point coverage on his own laugh, trooper reaction from inside the pod, 'Kneel,' medium -> '...or leave my planet.' close-up across his pause, dissolves at location changes, ~400-ship fleet, sharper post (unsharp, less tilt blur), x264 CRF 14 medium (8.8 Mb/s), subtle CTA. 37.5 s, -13.5 LUFS, peak -1.1 dB.
