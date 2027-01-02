# Lagos chase, version 2: START HERE
STATUS 31 Dec 2026, night. Approved by Precious: the 45 s story, the keke ending, our own music at 148 BPM, physics and operator camera for the whole film. He tests Google Flow himself: do not wait for it.
GOAL he set: people rewatch it to work out whether it was filmed. "Real story", people who look human, no visible faults.
- Step 1 done: keke.py (keke_N, add p for no built-in driver), damage.py (hero 0/1/2, cop1 0/1), heli.py.
- Step 1b (realism round) built: people.py + people_fetch.py (Microsoft Rocketbox people, MIT; our own skinning), wind.py (one air model for everything), street.py (cast and props of the roadside), open_shot.py + open_sound.py.
- CHANGE: shots 1 and 2 are now ONE unbroken 6.5 s shot (156 frames), SHOTS=open_shot. It mirrors the unbroken ending.
- He stops the work at only three points: stills (now this opening test), the music sample, the moving preview with sound.
- NEXT after his yes: step 2, the other shots through physics.py, with new bodies for keke and helicopter; use people and wind in every street shot.
PROGRESS 31 Dec, 21:40. Precious confirmed the new opening and LOVES the water seller hidden in the helicopter shot (shot 'hunt', on the kerb near y 18).
- Opening v2 done and sent (open_shot.py, 234 frames, 9.75 s): supercar > camera swings back > police 2.3 s behind > lift into drone. Branch render/lagos2-open2-film.
- Flicker: cause was light noise in wet shine, not fog. Cures in place: glints capped (CLD=15 in render.py) and steady.py (each frame blended with 3 neighbours each side along the motion, used by post.py). Down about 70%. More samples were poor value: 3x time for 20%.
- Step 2 done: film2.py = whole film, 31 bars, 1206 frames, 50.25 s. 12 shots: open, weave, gap, hunt, front, ramps, driver, ram, lagoon, found, caught, gone. physics.py has air() (danfo and keke pushed apart), Heli, keke. Driver's hands and cracked glass in street.Driver / world2.cockpit. Board on the bridge at s=712 for the later advert zoom; it goes dark in the blackout.
- Step 3: music.py = our own track at 148 BPM. Precious heard the sample: does NOT really like it. Parked: he wants the focus on the picture, music can be swapped later. Everything goes out with EFFECTS ONLY for now (film_sound.py takes an optional music file as second argument).
- His note on opening v2: "more like what I described", but the wind blast of the supercar was too weak. Done: louder blast (thump, torn air, gust on the microphone), wind lasts about 2 s so the street is still in chaos when the camera swings back, litter comes from further up the road, spray over the kerb, drops on the lens. Do not overdo it further.
- Step 4 done: moving preview SENT 1 Jan 2027, 1206 frames, 50.25 s, effects only (render/lagos2-preview-film). HE SAID YES (1 Jan, 23:50): fix the six faults and render in full quality; he gave Claude all permissions for the night. After it: talk about turning it into content.
- Faults Claude saw in the preview, ALL SIX FIXED 2 Jan 00:25 (film2.py, render.py), checked in stills:
  1. 'gone': the steam where the car stood reads as two white balls, and at the end it swallows the keke and its words. Make it thin, low, gone before the keke arrives.
  2. 'gone': the last lamp dip (the clue) happens on the lamp above the camera, out of frame. Move it to the next lamp, near s=675, which is in frame.
  3. 'ramps': the supercar is tiny for the first 1.5 s. Start closer or later.
  4. 'lagoon': the damage is on the side we cannot see and half the frame is black. Film the wrecked side or show more reflections.
  5. 'found': supercar still small after the zoom; the beam starts on empty water.
  6. 'weave': framing hardly changes, sideways movement does not read. Let the car move in the frame.
- FULL RENDER started 2 Jan about 00:30: true 1080x1920 (--scale 100 --samples 32), 60 jobs, 20 at a time, estimate 4 to 6 h. Then finish.json {run, branch render/lagos2-full-film, mbit 14, patch = a later repair run or leave out}. lagos2-finish now works on 8 machines and then joins.
- Main run = 53215750792. REPAIR run (driver shot, frames 623-700, orange squares in the windscreen) pushed about 01:50: use its id as "patch" in finish.json. post.py now has haze(): clean outlines of cables and bridges in the fog, no new render needed.
- Both renders DONE 2 Jan 07:00 (60 + 6 jobs, no failures). FINISHED and SENT 2 Jan about 10:05: branch render/lagos2-full-film, film.mp4, 89.6 MB, 1080x1920, 1206 frames, 50.25 s, sound effects only (music parked). Next: talk about turning it into content; later music swap, billboard switch, day version, proof reel, caption credit for the Khronos/Unity Fan car model (CC BY 4.0).
- Water seller checked: about 27 to 60 px tall for the first 2 s of 'hunt', right beside the road.
- finish.json also takes "mbit" (default 14): keeps the film under GitHub's 100 MB file limit.
- Render big jobs, then finish with finish.json {run, branch, shots, sound}: raw frames of more than about 200 are too big to push, and cannot be downloaded into Claude's workspace.
How people work: people_fetch.py downloads, `python3 people.py` prepares once, then Person(who,col,clip).place().pose(t, hands=, look=, add=). Seller = water seller with wrapper and basin. crowd() = background. 14 recorded movements are listed in people_files.txt; about 400 more exist in the library.
Opening test sent 31 Dec (render/lagos2-open, 24 min on 20 runners at --scale 50 --samples 44). To fix next time: 0.3 s of almost empty spray while the camera whips (frames 87-91); police cars barely seen; smoke mask fades the middle of the bridge tower; seller's wrapper hangs too straight when she stands. Rotor made easier to see and police damage built, both still to be checked in a night still.
Traps: never call view_layer.update() while rendering (Blender 5.3 memory bug, random crashes). Only ONE render process at a time in Claude's workspace (memory). Fog reads the depth pass: anything see-through must write the 'puff' AOV, or it speckles.
Ideas agreed or offered for the other shots: driver's hands and sleeve in shot 8; officer's silhouette in cop1 at the ram; faces lit by phones at the bus stop as traffic slows; a passenger pulling back inside the danfo in shot 4; the seller seen again, tiny, in the helicopter shot.
Written 31 Dec 2026 at the end of the planning chat. Read this, then REFERENCES.md, then the "Code" and "Learned" parts of PLAN.md. Branch: lagos-chase-2-plan. Use the cinematic-realism-director skill.

## What Precious said (settled)
- The physics test is "way better": he feels the weight of the cars, and the camera feels filmed, not like a game. Use that driving and camera for the WHOLE film.
- He loves the scenery and the billboards quietly advertising his products. Keep both.
- Add kekes (tricycles): at least one or two, well placed, never overcrowded.
- Wants the upgrades: damage that stays, better spray, better framing, fewer and longer shots.
- Longer is fine, up to a minute. Quality and value matter more than length.
- Wants a real Nigerian jam that fits a race.
- Get the race story right first. Later: zoom into a billboard that becomes the real advert, with the race as the hook.
- A daytime version comes after this one.
- He watches his usage: small tests, short reports, one full render. He dictates by voice, so read for meaning.

## Proposed by Claude (he has seen these in chat; follow his reply if he changed any)
Length 45.4 s: 28 bars at 148 BPM (1 beat = 0.4054 s = 9.73 frames; round every cut to the nearest frame). 1090 frames.
Story: a quiet Lagos night. A supercar tears through it. Police and a helicopter trap it on the bridge. Lights out. It is gone, and only a keke rolls by.
Clue: street lamps dip when the supercar passes. At the very end they dip for the KEKE. He never escaped, he changed. Kekes are not allowed on that bridge, so Lagos viewers will argue about it in the comments: that is wanted.

| # | Bars | Seconds | Picture |
|---|---|---|---|
| 1 | 2 | 0.0 | CALM. Oshodi roadside: parked keke, suya smoke, bulbs, hawker, generator hum. Far lamp dips, then a nearer one. First frame must already look striking, with blue light far away |
| 2 | 2 | 3.2 | Roadside long lens (test shot "pass"): supercar rips by, wind rocks the keke, puddle bursts over the kerb, police follow |
| 3 | 2 | 6.5 | Chase camera (test shot "weave"): weight shifting between danfos, traffic brakes and hoots |
| 4 | 1 | 9.7 | The gap: between a moving keke and a danfo. Keke wobbles onto two wheels and drops back; danfo loses a mirror |
| 5 | 2 | 11.4 | Helicopter hunt over the zinc roofs, light misses by a lane |
| 6 | 2 | 14.6 | Front view, billboard behind, its picture sliding over the wet bonnet |
| 7 | 2 | 17.8 | Ramps, police above, supercar underneath |
| 8 | 2 | 21.1 | Driver's view, first crack in the windscreen |
| 9 | 3 | 24.3 | The ram (test shot "ram"): lean, wall, scrape, brake, escape |
| 10 | 1 | 29.2 | Lagoon, skimming: the damage is visible, helicopter above |
| 11 | 2 | 30.8 | High over the curve, light locks on, roadblock ahead |
| 12 | 1 | 34.1 | Light slams down on the scarred car |
| 13 | 6 | 35.7 | ONE unbroken shot. Trapped, lamps die, black, lamps return, empty circle, tracks that stop dead. Then one small headlight: a keke putters through the ring of police and past the lens. Its back reads NO CONDITION IS PERMANENT. The lamp above it dips. Cut |

Kekes: 3 featured (shots 1-2, 4, 13) plus 3 or 4 parked far back. Lagos yellow, black hood, one front wheel, one headlamp, narrow body that leans OUT in bends and wobbles. Build in code from reference photos (Unsplash in the cloud browser, look only). Give it its own numbers in physics.py: about 450 kg loaded, narrow, high, weak grip, top speed about 60 km/h.

Upgrades
- Damage stays from shot 4 on: scratches, dented door, hanging bumper, one dead headlamp, cracked glass; police car damaged too. Keep one damage state per shot in shots.py.
- Spray: mist sheets and fine streaks instead of round puffs. Always 44 samples or more (fewer gives spotted spray).
- Traffic reacts: brake lights, swerves, horns. Suspension dips on deck joints.
- Real Lagos life, sparingly: suya grill smoke, hawker with sachet water, okada, blue bus, hanging bulbs, wet umbrella edges. No real brands or agencies.
- Tail lights and helicopter light leave streaks in the wet road; brake discs glow in the ram.

Music
- Feel and tempo target: "OZEBA" by Rema, 148 BPM, D minor (Beatport). The song itself must NOT be put in the file or the repo.
- Main film: our own original track at 148 BPM: fast street drums, log-drum bass, talking drum, shaker, siren-like lead, crowd shouts made by us. It stops dead at the blackout and returns only as a low note under the keke. Claude cannot hear: send Precious a 15 s sample before the film render.
- Export two sound versions of the same picture: (a) full mix; (b) effects only, so he can add the real song inside TikTok. A song added in TikTok plays straight through the blackout, so the silence is lost in (b): warn him.
- TikTok: posts that promote your own product should use its Commercial Music Library or music you own. StudyFolio is his real product. For (b) make the billboards switchable and use only the fictional OJO boards.

Advert link, later: leave shot 13 with a clean last second and a lit OJO billboard in view, so a zoom into it can be added without rendering the race again. First raindrop on the billboard then opens the OJO "First Rain" film. StudyFolio gets its own version after that.

Helicopter (added by Precious 31 Dec 2026: "it shouldn't look like a toy hovering, it shouldn't feel pasted in")
- Model: heli.py. Real police-helicopter proportions, cabin glow, blurred rotor disc, searchlight on a turning mount under the nose, strobe and position lights that light its own body.
- Flight: heli physics in physics.py. About 2.5 tonnes: it must tilt before it can move, it overshoots, swings its tail, drifts in the wind, never stops dead. The light operator is a second person: the beam hunts, loses the car and catches up late.
- Belonging to the scene: same fog as everything else, lit from below by street lamps and police lights, beam starts exactly at its lamp, rotor wash flattens spray and ripples the water, its reflection and beam show in wet road and lagoon, loose litter and umbrellas shake under it.
- Sound: blade slap that changes with distance and angle.
- Every shot it appears in: 5, 6, 7, 10, 11, 12, 13.

## Order of work
1. Keke model and damage: two stills. 2. All shots through physics.py; run check.py. 3. Music sample for his ears. 4. Small moving preview on GitHub, WITH sound, send it. 5. His yes, then full render (--scale 60 --samples 44, "jobs" 20, estimate about 3 h; send only changed shots when repairing). 6. Finish on GitHub with finish.json (needs a "shots" setting like farm.json). 7. Update this file.
Caption credit is required: "Car Concept" by Khronos Group / Unity Fan, CC BY 4.0.

## The proof: why build here instead of using a video model?
Precious wants evidence, for himself and for other people. Never claim a win before the test. If a video model wins a point, say so plainly.
Google Flow without a plan (Google's help page, checked 31 Dec 2026): 50 credits a day, no rollover. Omni Flash 1.2: up to 10 s, 3 credits a second at 720p. Veo 3.1 Lite: up to 8 s, 10 credits. 1080p upscaling needs a paid plan. Invisible SynthID mark on every clip.

Test A, head to head: three shots made both ways: roadside pass, the ram, the blackout. Up to 3 tries each in Flow, best one kept. Use the prompts below.
Test B, hybrid: upload our own shot to Flow (Omni Flash edits uploaded video) and ask only for more realistic surfaces and light. If it keeps our motion, cars and billboards, this may beat both routes.
Score each out of 5: looks real at first glance | car identical in every shot | billboard spelling exact | hit has weight and damage stays | story beat happens exactly as asked | hours and credits spent | can one detail be changed without changing the rest.
Ask two or three friends which they prefer without saying which is which.

Evidence to build into the film: same car and same scratches from shot 4 to shot 12; exact OJO and StudyFolio boards; identical framing before and after the blackout; lamps obeying the car.
Proof reel (about 15 s, also a post in itself), from the SAME shot: bare physics lines > plain grey models > finished night > billboard swapped > daytime when ready. Render with small extra jobs only.

Flow prompts (vertical 9:16)
1 Pass: "Night after rain on a wide Lagos expressway. Long-lens shot from the roadside, handheld. A crimson supercar rushes from far away and whips past, chased by two police cars with red and blue lights. Yellow minibuses with two thin black stripes, black and white painted kerbs, market umbrellas, orange street lamps, wet reflections. Realistic film look."
2 Ram: "Night, wet bridge over a dark lagoon. Camera drives ahead looking back. A black police car leans into a crimson supercar, pushes it against the black and white wall, sparks, scraping, a mirror breaks off, the supercar brakes and escapes. Heavy, realistic weight."
3 Blackout: "High helicopter view of a long curved bridge at night. A crimson supercar is trapped in a white searchlight between police cars. All the lamps go out one by one until it is black. They come back on and the car is gone, only tyre tracks remain. One continuous shot, camera does not move."

Honest position before testing: video models are faster, need far less work and usually win on people, faces, skin and one-off clips. This route should win on exact products and text, repeatability, long planned stories, editing one detail, and no cost per clip.
People and UGC: make the person in a video model or film a real one, then cut or composite them with our worlds, products and screens. Try one small mix after this film.
