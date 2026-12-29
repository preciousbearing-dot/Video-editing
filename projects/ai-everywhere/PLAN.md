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

## Status: v3 delivered 2026-12-30 (18.8 s, 1080x1920, 60 fps), two versions, waiting for his pick
- Version 1: his trap beat, curved WHITE frame. Version 2: his "Back Outside" clip from 0:11, curved RED frame. He rejected the Freesound music. Never commit his songs or her footage.
- He loves: styles, fonts, comment pops, the frame idea. He hated: wall patches around the hair, head cropped in the frame, quiet music.

Rebuild (folder build, her clip as orig.mp4, songs as mus1.mp3 / mus2.mp3, flyers in fly/):
voice (kit README) -> full.py -> lm.py -> prep2.py 0 1 -> mix.py -> render.py START END NAME COLOUR (60 fps frames; colour white/red/black).

How the cutout was fixed (prep2.py):
1. Loose hair left of her head dragged wall with it. The edge now follows her dark hairline; only wall-coloured pixels are trimmed.
2. Her phone cropped the top of her head in 534 of 606 frames. The crown is rebuilt from her own hair in full-head frames, aligned with face landmarks.
3. Shadow beside the jaw is cut at the tracked jaw line. Only the shirt is widened, never the head.
Always check cutouts on bright green across the WHOLE clip (cont.py), not on a few frames.

Sound: music about 5 dB under the voice, effects raised 3.5 dB, music cuts at the shutter and goes muffled under "like... yeah".
Next: his pick, then the Meta Muse shot-by-shot prompt.
