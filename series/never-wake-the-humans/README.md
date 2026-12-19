# Never Wake the Humans (6 parts, style test)

Dark sci-fi aura series. Plan doc: https://claude.ai/artifact/HkdtbwHNuvAznxg7y5JRNH

Status (20 Dec 2026): Ep 1 made in two styles for Naveen to compare. NOT approved, NOT uploaded or scheduled.
- ep01-dark-2d.mp4: AURA-style 2D (pipeline/tools/nwkit.py + nwmusic.py), 28.8 s.
- ep01-lego.mp4: brick-toy 3D, 12 fps stop-motion (pipeline/tools/brick3d.py, moderngl EGL), 28.8 s.
- Scripts for Ep 2-6 are in source/epNN/script.json (tightened to ~27-33 s per the 18 Dec retention rules).

Voices (Kokoro, no cloning): narrator = AURA I narrator (am_onyx 0.7 + bm_george 0.3, -2 st, epic); Kade = bm_lewis 0.6 + am_onyx 0.4, -3 st, villain fx.
Build: tts_cast.py <ep> -> checkvoice.py -> render.py stills/video -> render.py audio.
