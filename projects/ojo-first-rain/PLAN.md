# ÒJÒ "First Rain": fictional perfume ad (approved by Precious, 31 Dec 2026)
Start here: use the cinematic-realism-director skill (copy in /cinema-skill). Brief from Precious: "extremely insane visuals". 18 s, vertical 1080x1920, 24 fps, for his own TikTok. Experiment, not client work. Budget is zero: free tools only.
Idea: òjò is Yoruba for rain. The perfume is the smell of the first rain on hot, dusty ground. Posted during harmattan.
Bottle: heavy thick glass, amber liquid, rough red laterite-clay cap, ÒJÒ pressed into the glass. No people, no hands, no real brands.

| Time | Picture | Voice | Sound |
|---|---|---|---|
| 0-4 | Cracked red earth, bottle half buried in dust; then extreme close-up, dust on glass, heat shimmer | "For months, the earth holds its breath." | Dry wind fading, distant rumble |
| 4-7 | One raindrop falls in slow motion, bottle upside down inside it | none | Total silence |
| 7-9 | It hits: crown splash, dust jumps, clean streak on the glass | none | One deep boom |
| 9-12 | Storm arrives, earth darkens, lightning through the amber | "Then the sky gives in." | Real rain, talking drum builds |
| 12-15 | Camera circles soaked bottle, green shoot breaks the soil | "Red earth. Warm amber. Green leaves." | Drums peak, then stop |
| 15-18 | Bottle, name, line | "ÒJÒ. Remember the scent of the first rain." | One last drip |

Voice: made by the voice-takes job (.github/workflows/voice.yml) from voice.json, using the repository secret GEMINI_API_KEY. Precious does not record it. Takes land in projects/ojo-first-rain/voice/.
To direct a new take, edit voice.json and push. Deep, warm, mature male, slow and close to the mic but firm, never whispering. Say Òjò as "oh-joh", both syllables low.
Claude cannot hear: check words, length, pitch and pauses by measurement, then let Precious pick the voice by ear.
Never put an API key in this repo: it is public.

Order of work
1. Look-dev still of the bottle, then the splash as a 2-3 s moving test. Show Precious both before anything else.
2. Voice take and timing. 3. Small motion check of the whole film. 4. Sound. 5. Full render with film-farm (see Status), 6. Finish, check, send.
Caption must say: concept ad, fictional brand.

## Status (31 Dec 2026)
Step 1 done, waiting for Precious to approve the bottle and splash and to pick a voice.
- Code in film/: world.py (earth, bottle, sky, light), still.py (bottle still), splash.py (66-frame splash, hit at frame 14), post.py (finish, exposure 1.4 used).
- Bottle signature: the amber sits in a raindrop-shaped hollow inside a clear glass block. A hidden glow card inside the glass lights only the liquid.
- Fast rendering: change farm.json, push to main, .github/workflows/film-farm.yml renders on 16 free runners and puts raw frames on a render/... branch. 66 frames at 648x1152, 28 samples: about 15 minutes. Fetch with git fetch --depth 1 origin <branch>. Delete the branch when the film is finished.
- Voice: round 1 has algenib, charon, gacrux in voice/. All words correct by automatic transcription; median pitch 91, 94, 96 Hz. The name was heard as "Ojo" in algenib and gacrux, "O Jao" in charon. Takes run 19-20 s, so cut the pauses to fit the 18 s picture.
- Traps met: *.wav is ignored by git, so the voice job needs git add -f. Many overlapping dust layers turn black unless transparent bounces are raised (160 used).
- Next: motion check of the whole film. Still to build: clean streak on the glass, storm and rain, lightning, green shoot, end title.

## Update, 31 Dec 2026, second session
- Precious: bottle and scenery approved. Voice chosen: Algenib (round 1). He was unsure of the first splash and wants everything to follow real physics.
- Splash rebuilt. sim.py is a real physics solver (water plus loose soil); crown.py uses launch speeds measured from it, true gravity, rim pulled back by surface tension, jets that snap into drops. 5 mm drop at 6 m/s, about 85x slow motion. New splash waits for his approval.
- A tall clear crown needs hard or damp ground. On loose dust a drop digs a crater, so the landing spot is hard clay.
- Brand name: voices said "Ojo" the English way. Fix: Algenib speaking Yoruba (round 2, yo- takes), name cut out and placed into the round 1 closing line with film/name_splice.py. Options A, B (yo-thrice), C (yo-rain), D (yo-sentence); waiting for his pick. If none is right, ask for a 2-second phone recording of him saying it, as a pronunciation guide only.
- Gemini free limit: 3 requests a minute and 10 a day on the best voice model.

## Update, 31 Dec 2026, third session
- Precious approved the new splash, and name option C (its pronunciation is "very perfect"). Problem: name and line sounded like two people.
- Fix: film/name_join.py matches C to the line (vowel tone, pitch, loudness, short pause, shared room) without changing the vowels. Never shift throat size or push the tone match past 5 dB, it bends the name.
- Waiting for his pick, files in voice/: OJO-line-1-film-voice (C + round 1 line), OJO-line-2-smooth (C + line in the same smooth tone), OJO-line-3-one-breath (round4 c-line2, a single untouched take).
- Next job: small rough version of the whole 18 seconds with the chosen voice; cut away from the splash earlier.

## VOICE LOCKED, 31 Dec 2026
Precious chose OJO-line-1. The finished voiceover is voice/OJO-voiceover-final.mp3 (rebuild: film/name_join.py <out folder>). Use it as it is; do not regenerate.
The film is now 21.5 s, not 18: at 18 s the words had to be rushed. This clock replaces the table at the top:
| Time | Picture | Voice starts |
|---|---|---|
| 0-4.2 | Dry cracked earth, dusty bottle, heat shimmer | 0.40 "For months, the earth holds its breath." |
| 4.2-6.6 | One raindrop, bottle upside down inside it, silence | none |
| 6.6-8.4 | The approved splash (film/splash.py), hit near 7.0, cut before it floats; streak on the glass | none |
| 8.4-11.3 | Storm, lightning through the amber | 8.45 "Then the sky gives in." |
| 11.3-16.5 | Soaked bottle, camera circles; one picture for each phrase, green shoot on the last | 11.42 "Red earth." 12.76 "Warm amber." 14.62 "Green leaves." |
| 16.5-21.5 | Bottle, name, line, last drip | 16.99 "Òjò" 17.85 "Remember the scent of the first rain." |
NEXT JOB: small rough version of the whole film with this voiceover (every third frame, small), then sound, then the full render with film-farm.

## FILM FINISHED, 31 Dec 2026 (waiting for Precious to approve)
23 s, 1080x1920, 24 fps. Precious found the first mix dull and asked for a more cinematic, luxury feel: orchestral score and designed camera moves were added.
- Shots and camera: film/film.py (SHOTS and CAM), splash with film camera: film/splash.py --film. Everything for the render farm: film/all.py.
- Score and sound: film/sound.py plays a recorded CC0 orchestra (film/orchestra.py, needs the VSCO-2-CE library), D minor to D major, one beat = 0.585 s from 8.42 s, cuts on beats. Finished track: soundtrack-final.mp3
- Finish and titles: film/assemble.py <frames> <frames> <out.mp4> <mix.wav>. Raw frames: branch render/ojo-final. Delete render/ojo-splash, render/ojo-preview and render/ojo-final once approved.
- To change one shot: render only its frames with film.py --frames a-b, copy them over the old ones, run assemble.py again.
- Lessons: fast start with a long soft landing feels expensive; motion blur on every move; music from real instrument recordings, not synthetic tones; voice needs its own space (key_ in sound.py).
- 230-342 re-rendered with cleaner rain (branch render/ojo-patch, laid over render/ojo-final).

## RE-CUT, 31 Dec 2026: Precious rejected the ten-cut version
His words: the cuts feel random, disconnected and distract from the brand. The film is now four long takes, one per thought: dry land into the name (0-101), the drop falling and landing in one shot (101-202), one push through the storm (202-343), the shoot rising into the bottle and name (343-552). Bottle is always the anchor, camera never turns back, dissolves at 101 and 343, hard cut on the music at 202. Old version kept as film_v1_tencuts.py, splash_v1.py, sound_v1.py. Show him the rough version before the full render.
Lesson: when asked for zooms and top views, use one or two, not one in every shot. Fewer cuts read as luxury.
- Rough of the four-take cut sent for approval (branch render/ojo-preview). Pull-back now lands by frame 425 so the title never touches the cap. After his yes: farm.json args '--scale 60 --samples 28', jobs 40, branch render/ojo-final, then assemble.py with sound.py's mix.

## STORY CUT, 31 Dec 2026: Precious rejected the four-take cut too (too stationary, brand revealed all through)
What he wants: story connects the shots, not the bottle. Keep top views. The first drop must clearly start the rain, then the others follow. The engraved name stays on the glass but is not fully readable before the end; some letters may show; picture crystal clear. Rough preview before any full render.
Now in film.py: A 0-101 top view, dive, skim, look up, no bottle. D 101-272 fall with the first drop, silence, FIRST list of following drops, climb to top view as the storm opens. E 272-343 race along red earth to the glow, name caked in mud (world.mudsheet, 'wash' value: 0 covered, 1.9 clean). H 343-552 shoot, pull back, mud slides off as the name is spoken. Previous cuts: film_v1_tencuts.py, film_v2_fourtakes.py.
- 31 Dec, evening: rough preview of the story cut sent (OJO-rough-story, 720x1280), waiting for his yes. No full render before that. On yes: farm.json {"script":"all.py","args":"--scale 60 --samples 28","jobs":40,"branch":"render/ojo-final"}, then sound.py and assemble.py at 1080x1920.

### 2026-12-31: bigger name + thunder (awaiting Precious's approval, do NOT full-render before it)
- Name on bottle larger/bolder, carved dark with a thin gold edge (`world.py`). Film is now 574 frames / 23.92 s.
- "Òjò" 16.99-17.43 s, lightning + thunderclap 17.50 s, closing line 18.77 s. The visible bolt is a separate sharp pass (`film.py --take S --frames 420-432`), blended in `assemble.py`; `all.py` renders it too.
- After approval: farm.json `{"script":"all.py","args":"--scale 60 --samples 28","jobs":40,"branch":"render/ojo-final"}` with a new round, then `sound.py`, `assemble.py`.

### 2026-12-31 (later): glass name (awaiting approval of the still, then full render as above)
- Precious rejected the dark/gold letters ("looks pasted"). Name is now cut into the bottle's own glass (`world.py` `cut()`: polished shoulder + V facets, slight frost), no colour. Amber container widened 1.95 -> 2.32 so the whole name sits inside it.
- Fixed: mud layer grid size (caused black comb stripes). NEVER mix old and new frames in one rough: the E dissolve frames (343-355) must be re-rendered with everything else.
- Stretched right edge of the amber container fixed: it sat behind the bottle's rounded corner, which bent it. Corner radius 1.25 -> .65, container 2.18, name .27 right; side trickles moved off the container edge. Checked at frames 335, 405, 421, 470, 560. Waiting for his go-ahead for the full render.

### 2026-12-31, 22:30: FINAL delivered as OJO-First-Rain.mp4 (1080x1920, 24 fps, 23.9 s)
- Bottle approved, full render done (raw frames on branch `render/ojo-final`, ending at full size). Harder clap: sound drive, exposure kick and camera knock on frames 420-441. -13.8 LUFS, -1.9 dBTP.
- Waiting for his verdict. Once he approves the film: delete branches render/ojo-splash, ojo-preview, ojo-patch, ojo-final.
