# The Blue Door (5-part animated Short series)

Bright HD 2D style, locked by Naveen on 2026-12-14. Not scheduled yet: upload dates go in `uploads.json` (`publish_at`) once approved.

| Part | File | Story |
|---|---|---|
| 1 | ep01-the-blue-door.mp4 | Meera opens the door everyone fears and finds the room of lost things; it locks; a voice says "welcome home". |
| 2 | ep02-the-keeper.mp4 | Lumo, the tiny keeper. Meera's mom was the keeper before him. The room starts fading. |
| 3 | ep03-the-golden-key.mp4 | The search. The key is hidden in Mom's music box, and taking it stops her song forever. |
| 4 | ep04-moms-song.mp4 | Meera lets go; Mom's last message; the room is saved; Lumo can't leave. |
| 5 | ep05-the-new-keeper.mp4 | Meera becomes the keeper of the outside world; lost things go home; a tiny blue door appears on her wall. |

**Cast and voices** (the channel's own voices, see `pipeline/tools/voices.json`): Sid (narrator), Meera, Kabir, Lumo, Mom.
**Music and SFX:** original, synthesized in code (`shortkit.make_music(mood="magic")`, `bluedoor.FX`); no third-party audio.
**Rebuild a part:** `python3 /home/claude/tools/tts_cast.py <ep>` then `python3 source/<ep>/scenes.py <ep> render`.
