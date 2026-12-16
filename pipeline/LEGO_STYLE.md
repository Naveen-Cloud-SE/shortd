# Lego style (3D blocky) kit

First used on series/gravity-town Ep 1 (16 Dec 2026). Everything is code: no game engine, no assets, no copyrighted art.

## Setup (fresh workspace)
`sh pipeline/tools/setup_story.sh` (Kokoro voice), `pip install --break-system-packages moderngl`, and fonts
Lilita One + Luckiest Guy in ~/.fonts (raw.githubusercontent.com/google/fonts/main/ofl/...). Rendering uses headless
OpenGL (EGL / Mesa llvmpipe), about 0.3 s per 1080x1920 frame with 4x MSAA and shadows.

## Files (series/gravity-town/source)
- `world.py`: the world. Terrain with mountains, snow, forests, patchwork farms, lake; town with roads, plaza, clock tower
  (animated hands), siren pole, houses, rails, cars, cows, bakery stall, clouds. `Dyn` = instanced floating objects
  (crates, barrels, hats, bread, water blobs, leaves, homework, machine) with a float/fall model driven by tau
  (seconds since gravity went off; per-object groups for separate timings).
- `rig.py`: blocky characters from cubes with full rotation matrices. `character()` takes a look (skin, shirt, stripe,
  pants, shoes, hair style spiky/bob/short, hat, backpack, coat), a pose (legs, arms, sideways arm raise, head turn/tilt,
  body pitch around a pivot, bob) and a face (emotion neutral/smile/laugh/shock/scared/dizzy, blink, mouth open for
  lip-sync). Poses: `walk_pose(phase, run=)`, `hold_pose(float_k)` (gripping a rail, body floats up behind).
  `HERO` = Max's look.
- `render.py`: GL setup, shadow map, sky, fog, vignette, tint; SHOTS list (time range, camera keyframes, world clock w);
  crowd behaviour (walk -> run to rail -> hold -> float -> drop); hero acting per shot; cairo overlays (yellow 1-2 word
  captions at y=1430, pills, title, siren rings, flashes, end card, BEYOND FICTION TV). One mp4 per shot, then concat.
- `audio.py`: sound design (siren, whooshes, crashes, splashes, footsteps) + original music per section via v3kit.mix,
  -14 LUFS.

## Rules learned
- Hook = hero's face in the first frame, already mid-action.
- Check stills for cameras inside houses/trees before a full render; keep crowd away from hero close-ups.
- Music must stay original (Content ID). If Naveen wants a licensed song, he adds it from the app's music library.
