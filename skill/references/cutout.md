# Cutouts that survive a close look
Each rule cost a round of client feedback.

**Do this first.** Layer order: `plate.jpg` (only needed beyond the video's edge), `real/` (the genuine background, graded the same), dim, text behind, `person/`, text in front. Because the pixels round the person are the originals, hair, neck and shadow flaws disappear. A blurred or replaced background exposes every one of them. Avoid it unless the beat needs it.

**Then check:** `check_cutout.py job/` on green, all across the clip, then a moving render.

| Flaw | Cause | Fix |
|---|---|---|
| Coloured halo | Background tint in soft edge pixels | Pull the edge in, rebuild edge colour from inside the person (`person.py` does this) |
| Patch of wall by the hair | Loose strands drag background along | Follow the dark hairline; trim only background-coloured pixels, never dark hair |
| Neck or collar chopped flat | A straight cut made to remove a shadow | Trace the shoulder from the matte; continue the collar to the jaw at its real angle |
| Shadow beside the jaw | Matte includes the cast shadow | Limit by tracked jaw landmarks; or simply keep the real background |
| Clothing stretches as they move | Edge columns were stretched or mirrored to widen the shot | Run `widen.py`: fabric texture that moves with tracked motion, colour from the edge, shoulder on a gently falling curve |
| Head cropped by the phone | Subject too close | Borrow the crown from their own full-head frames, aligned by eye and nose landmarks, blended just under the crop line |
| Outline shimmers | Each frame decided alone | Smooth outline positions over time: median of 7, then a small blur. Aim for 3 px or less |

**Cropped heads.** `person.py` lists the moments where the camera cut the head off. There, a smaller person shows a flat top. Options, cheapest first: stay at zoom 1 or more so the crop sits on the screen edge; cover the moment with a full-screen insert; or rebuild the crown from the person's own full-head frames (`examples/ai-everywhere/prep2.py`, needs `setup.sh --landmarks` and adapting).

Rebuilding hair or fabric only restores what the camera cut off. It must not change how the person looks, and the user should be told.

If footage is not shot yet, ask for the phone further back, full head and shoulders in frame, light from the front, plain background a metre behind, and a quiet room. That beats every repair here.
