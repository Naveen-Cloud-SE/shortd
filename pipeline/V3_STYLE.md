# The v3 style (the channel's format from 16 Dec 2026)

Naveen approved this look on 2090 Ep 2 (video XP4ph8_YUf4): "This format is very very good. All our videos should be in this format only."
Every new Short and every rebuilt video uses it.

## What makes it v3
- **Hook in the first 2 seconds**: open on the most dramatic image (glowing object, countdown, ship beam, freeze), not a slow establishing shot. The first narration line is a question or a shock ("A robot just came down from the sky... and it wants Riya's phone."). The series/episode title pops in at about 2-3.7 s (Luckiest Guy).
- **Bright storybook 2D**: twilight purples, pinks, oranges, teal sea; colourful props (palms, umbrella, sandcastle, lanterns, bunting). Never dull or grey.
- **Characters that act**: hd2d people (blink, breathe, sway), lip-sync from the voice envelope, an emotion per line (shock / smile / angry / sad), looks and arm gestures. Robots and props also move.
- **A new camera framing every line**: keyframed zooms and pans, close-ups for emotional lines, wide shots for reveals. Hard cuts with a white flash on dramatic beats, 0.28 s crossfades elsewhere. Small camera shake on impacts.
- **Effects**: glows, sparkles, beams, holograms, buzz rings, red/blue tints for danger/magic, vignette.
- **Subtitles**: 2-3 words at a time, Lilita One 84 px at y=1470, gold for key words (red for danger words), pop-in.
- **Ending**: a cliffhanger line, a big question card, then an end card "EPISODE N / TOMORROW!" (or "NEW STORY / TOMORROW!") plus "Follow so you don't miss it".
- **Sound design**: ambience (beach/room/town) that reacts to the story, cue-by-cue sfx (whoosh, thud, chimes, buzz, ticks, footsteps, heartbeat), music that changes mood per section, ducked under the voice, loudnorm -14 LUFS.
- **Voices**: Kokoro, cast per character (tts_cast.py); narrator am_puck +3. Check every line with checkvoice.py and reword any BAD line (digits are a known false positive).
- 30-45 s, 1080x1920, 30 fps.

## How to build one
1. `script.json` with `cast` and `lines` (scene, speaker, text, gap). First line = hook. Last two lines = cliffhanger + end card line.
2. `python3 pipeline/tools/tts_cast.py <folder>` then `python3 pipeline/tools/checkvoice.py <folder>`.
3. `render.py` using `pipeline/tools/v3kit.py` (see its docstring). Copy the nearest example and write NEW shots for the story:
   - series/the-phone-from-2090/source/ep03v3/render.py (indoor hut, countdown, hologram projection)
   - series/the-phone-from-2090/source/ep04v3/render.py (hologram character, memory flashback, villain ship)
   - series/the-phone-from-2090/source/ep05v3/render.py (action finale, portal, end)
   - series/the-phone-from-2090/source/ep02v3/render.py (original single-file version)
   Sets in the kit: beach, night_sky, hut_inside, city_skyline; props: phone, beam_light, sparkles, glow, ship, red_ship, drone, portal, bolt; people: char/riya/hologram (any hd2d kind).
   Add new sets/props to the episode file (or the kit if reusable). Never reuse the exact same shot list: each video gets shots drawn for its own story.
4. `python3 render.py stills` → look at stills.jpg, fix overlaps / cut-offs / empty frames.
5. `python3 render.py` (video) then `python3 render.py audio` (sound design + mix → final mp4). Check loudness and a few frames.

## AI disclosure (Naveen, 16 Dec 2026)
Every upload must be marked as made with AI. After uploading, open YouTube Studio → the video → Details → Show more → AI use → "Yes, AI was used" → Save. Windsor cannot set this flag.

## RETENTION RULES (18 Dec 2026, from channel data) — these override anything above
Data (last 14 days): 95% of views come from the Shorts feed. Only 25–45% of viewers stay past the first seconds
(engaged views / views: Housefly P1 45%, 2090 Ep1 39%, Airplane 37%, Housefly P2 25%). Shares = 0 on every video.
People who DO stay watch 46–92%, so the stories work — the first second is losing them. YouTube stops pushing a Short when most people swipe.

1. COLD OPEN: frame 1 shows the most shocking/impossible image of the story, already moving (flash-forward of the climax is fine).
   No establishing shot, no title card first, no fade-in. Big 3–6 word on-screen text in frame 1 (a question or "this shouldn't be possible").
2. Voice starts at 0.0 s. Line 1 ≤ 8 words and creates a question the viewer needs answered.
3. Length 20–30 s (not 30–45). Cut every line that doesn't raise the stakes.
4. Something changes on screen every 1.5–2 s (cut, zoom punch, new prop, text pop).
5. Series parts must work STANDALONE for a stranger: no "previously", no slow recap. Treat Part 2+ as a brand-new hook.
6. Loop ending: the last line flows straight back into the first line, so viewers rewatch.
7. End with a one-line choice question on screen ("Would you answer the phone? YES / NO") to drive comments.
8. Feel teen/adult, not baby cartoon: dramatic lighting, faster cuts, punchier music (the AURA I look is the reference).
9. Titles: curiosity first, details later; never start with "(Ep N)" or "Part N" (put that at the end).
10. Pinned comment on every upload (a short choice question), AI-use label = Yes.
