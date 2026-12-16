# Gravity Town (Lego style)

Naveen's "Lego style": a blocky low-poly 3D town shot like a drone flythrough, with a blocky hero who talks to camera,
a crowd that walks, runs and floats, and big yellow pop-in captions. Approved by Naveen on 16 Dec 2026 ("this video is good").
Saved for later; not uploaded or scheduled yet.

- `ep01-hero-max.mp4`: Ep 1, 34 s, 1080x1920. Hero **Max** (our own design: spiky black hair with a blue streak, yellow
  hoodie with a red stripe, teal backpack, red sneakers) tells the story in first person.
  Story: gravity switches off for 10 s every day at noon; the siren at 11:59, everyone runs to the rails, chained cars,
  cows in seat belts, lake/hats/bread/homework float, everything crashes down, the scientists' machine flies away.
  Cliffhanger: "yesterday the siren didn't ring... and I was in the middle of the street." End card: PART 2 TOMORROW.
- `ep01-v1-no-hero.mp4`: first test without the hero (kept for reference).
- Suggested title: "Gravity Turns OFF in My Town Every Day at Noon #shorts"

## Rebuild / make the next episode
See `pipeline/LEGO_STYLE.md`. In short, from `source/`:
1. edit `script.json`, then `python3 ../../../pipeline/tools/tts_cast.py .` and `checkvoice.py .`
2. edit SHOTS / hero_parts in `render.py` for the new story; `python3 render.py stills 1 4 ...` and look at stills.jpg
3. `python3 render.py` (about 6 min on 2 cores) then `python3 audio.py` -> `final.mp4`
