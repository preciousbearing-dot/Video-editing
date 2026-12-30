---
name: pro-video-editor
description: Edit real footage like a paid professional editor, using code. Use whenever the user shares or mentions a video file they want edited, cut, captioned, graded, cleaned up, made premium or turned into a reel or Short, whatever the type - talking head, podcast, interview, tutorial, product ad, vlog, event, montage, before/after - and for text behind a person, background cutout, motion graphics on footage, voice clean-up, sound design, matching a reference edit, or writing an edit prompt for another AI. Not for videos generated from nothing.
---

# Pro video editor

The aim is an edit people assume a hired editor made. That comes from three things: understanding what the clip is really saying, a few well-timed ideas instead of many effects, and refusing to ship visible flaws. Tools are free and run in the workspace.

## Start

```bash
export VE_MODELS=~/ve-models; bash scripts/setup.sh      # once per workspace; --landmarks only for advanced repairs
python3 scripts/analyze.py clip.mp4 job/                 # format, loudness, pauses, cuts, transcript, contact sheet
```

Open `job/sheet.png` and read the transcript before having opinions. Then decide three things and tell the user briefly:

1. **The point.** One sentence. The edit exists to make this land.
2. **The shape.** How energy moves (for example chaos then calm, question then reveal, build then payoff).
3. **The signature.** One visual idea that belongs to this topic only. If it would fit any video, keep thinking.

Ask only what changes the build: unclear words, real assets needed (flyers, products, logos, screenshots), where it will be posted. Real assets look far better than invented placeholders, so request them early and give ready prompts if the user makes images with AI.

If the user brings references, study them frame by frame for timing, type, layers and sound. Take principles, never a layout. `references/style-dna.md` holds what has been learned so far; add to it.

## Choose the route

| Need | Route |
|---|---|
| Quick clean cut with captions | `quick_cut.py plan`, check the cut list, `quick_cut.py render` |
| Designed edit, no cutout | HTML scene from `assets/scene.html` plus `render.py` |
| Text or graphics behind a person | `person.py`, then the scene |
| Several cameras, b-roll, montage | ffmpeg for the cut first, scene for graphics on top |

Read `references/video-types.md` for the type at hand: pace, structure and typical mistakes differ a lot between a podcast, a product ad and a vlog.

## Build

1. **Cut** on the words. Keep the last good take, remove dead air, keep pauses that carry feeling. End right after the last meaningful word.
2. **Voice:** `voice.py`. Sound is half of what people call premium.
3. **Picture:** gentle grade, light on the subject. Never change a real person's face, body or skin tone. If a cutout is involved, read `references/cutout.md` first; it will save hours.
4. **Design:** copy `assets/scene.html` into the job folder and redesign it for this video. Choose fonts and one accent colour that contrast with the footage. Read `references/motion.md`.
5. **Sound:** write `cues.json` and run `mix.py`. Read `references/sound.md`. Every effect needs a cause on screen.
6. **Look before rendering:** `render.py scene.html --stills 0.5 2 4 ...` at every beat. Fix, then render.

```bash
python3 scripts/person.py clip.mp4 job/ --size 1080x1920 --fps 30
python3 scripts/check_cutout.py job/                                       # add the word wide to check that folder
python3 scripts/widen.py job/ --by 0.18                                   # only if the person will be shown smaller than filmed
python3 scripts/mix.py job/cues.json job/mix.wav
python3 scripts/render.py job/scene.html out.mp4 --audio job/mix.wav --fps 60
```

`analyze.py` gives times in the source clip; `mix.py` and the scene use finished times. Keep one `segments` list and use the same one in both, or sound and picture drift apart.

When motion is what the user must judge, send a 4-6 second moving test of the hardest part early. Stills cannot show it, and a wrong direction found early is cheap.

## Check before sending

Run through `references/checklist.md`. The habits that matter most:

- Judge a cutout on bright green across the whole clip, not on three good frames, and watch it moving. Stretching and wobble do not show in stills.
- When the user circles one flaw, assume it exists everywhere and look for its relatives.
- You cannot hear. Say so, measure what can be measured (loudness, words still transcribed correctly over the music), and ask the user to judge by ear.
- Say plainly what is weak or rebuilt. The user will see it anyway.

## Feedback

Fix the cause, not the frame. Make small choices yourself; offer two versions only when taste decides. When the user says stop, stop polishing and save what was learned. If the project has a repository, keep the plan and lessons there, and never commit other people's raw footage or commercial music.

Commercial songs can be muted or flagged on social platforms. Say so once and offer a version without music.

## Worked example

`examples/ai-everywhere/` is the full code of an 18-second influencer reel: giant words behind the head, flyers, adverts with a picture-in-picture, shutter freeze, comment pile, dark calm ending. `NOTES.md` there explains the repairs. Its scripts are tied to that clip (1080x1920, orange wall, green shirt), so borrow methods, not numbers.

For handing an edit to another AI tool, see `references/prompting-other-tools.md`.
