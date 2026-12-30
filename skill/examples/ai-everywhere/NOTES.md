# How this reel was built
Order: voice, `full.py` (matte and grade), `lm.py` (landmarks), `prep2.py 0 1`, `steady.py`, `prep2.py 0 1` again, `realwall.py 0 1`, mix, render `scene_sharp.html`.
Inputs were `orig.mp4`, `raw/%03d.jpg`, flyers in `fly/`. None are included.

- `scene_sharp.html`: all motion. Look here for the word slams, flyer deal, picture-in-picture, freeze-to-frame move, comment pops, dimming.
- `prep2.py`: hairline trim, crown rebuilt from the person's own frames, colour rebuild at the edge.
- `body.py`, `steady.py`: shoulder tracing, moving fabric beyond the video edge, smoothing over time.
- `realwall.py`: the trick that made most repairs unnecessary. Start with this next time.
- `wob.py`: measures outline wobble. It fell from 48 px to 3.
- `events.py`, `tl.py`: sound cues and cut list.

Rounds of feedback: bouncy cards and dirty edges, quiet music and cropped head, chopped neck and stretching shoulders, then approval with the real wall.
