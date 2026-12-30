# "AI everywhere" - portfolio edit, project 1
Goal: beat a Meta Muse edit of the same clip, use it in the portfolio, then write a Muse prompt that gets as close as possible.
Source: 20.2 s, 720x1280, mono voice at -18.8 LUFS. Raw footage and frames of her stay OUT of git.

## Idea
Chaos, then calm. The first half floods the screen with AI; at "AI is a tool" everything clears.
Signature: key words sit in a design-tool selection box (blue #2F5BFF, cream #FFF4E6, wall terracotta).
Fonts: Bricolage Grotesque + Instrument Serif Italic.

## Beats (source times)
| Time | She says | Picture | Sound |
|---|---|---|---|
| 0.1-1.7 | AI, AI, AI, AI | rows of "AI" slam in behind her, one per word | 4 rising hits |
| 1.8-2.9 | NOT "everywhere" (he confirmed); use "every turn, it's" unless he corrects | selection box snaps round the word | click |
| 2.9-3.7 | AI design | layout draws itself behind her | pen / UI ticks |
| 3.7-5.0 | AI-generated flyers | flyers deal in, behind and in front | paper flicks |
| 5.0-6.3 | AI product adverts | product ad builds | whoosh + ding |
| 6.3-7.8 | AI brand visuals | logo, colours, packaging lock up | soft stamp |
| 7.8-9.6 | Like, what is happening?! | "what is" behind head, freeze frame | shutter, music stops |
| 9.8-12.4 | everyone is experimenting with AI | pull out: she is one post in a feed of invented posts | notification pops build |
| 12.5-14.0 | Like... yeah | feed drops away, hold on her face | near silence |
| 14.1-16.0 | what I think, AI is a tool | dark, calm, "a tool" behind her | low warm note, music returns softly |
| 16.1-18.7 | the way you use it depends | one cursor: messy result vs good result | single click |
| 19.6 | Hm. | cut on the look, loops to start | none |

## Rules
- Never change her face, skin tone or body. Light, colour, noise and sharpness only.
- Posts are invented people on a generic feed. No real accounts or platform logos.
- Every sound has a cause on screen. Voice always on top.
- Deliver 1080x1920, 30 fps, -14 LUFS.

## Status: final sent 2026-12-30, waiting for his OK
His picks: "Back Outside" from 0:11 (raised 3 dB on request), curved RED frame. Everything else approved.

Rebuild (folder build; her clip = orig.mp4, song = mus2.mp3, raw frames in raw/):
voice (kit README) -> full.py -> lm.py -> prep2.py 0 1 -> steady.py -> prep2.py 0 1 again -> mix.py -> render.py START END NAME red.

## Cutout rules learned (reuse for every talking-head video)
1. Check on bright green over the WHOLE clip, then watch it moving. Stills hide stretching and wobble; wob.py measures it (aim for 3 px or less).
2. Hair: follow the dark hairline, trim only wall-coloured pixels.
3. Cropped head: rebuild from the person's own hair in other frames.
4. Neck and collar: never cut straight across. Trace the shoulder from the original cutout and continue the collar up to the jaw at its real angle.
5. Shoulders beyond the edge of the video: never stretch or mirror. body.py adds fabric detail that moves with the tracked shirt, on a gently falling shoulder curve.
6. Smooth outlines over time.
Best fix is at filming: phone further back, full head and shoulders in frame.
7. Best trick of all: keep the REAL graded wall around the person (realwall.py -> rw/, scene_sharp.html, render_s.py) and only add new wall beyond the video edge. Cutout flaws disappear because the edge pixels are the originals.

Delivered 2026-12-30: two 18.0 s versions ending on "depends", soft wall and sharp real wall. Edit is closed; do not keep iterating.
He chose the SHARP real-wall version. The method is now a skill (folder /skill, pro-video-editor).
Next: Muse test with muse-pack files and NO finished video attached. Test 1 = shot-by-shot prompt, test 2 = creative brief. Then compare.
