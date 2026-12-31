# Lagos chase 2: shot plan
NEXT VERSION (feedback from Precious, 31 Dec 2026): graphics are loved, but the driving and hits "look like a game, like toys". Measured cause: 9-11 g weaving and about 40 g in the ram (a real car on a wet road manages about 1), constant speed, camera glued to the car, and bodies leaning INTO bends (sign bug, fixed in render.py).
Cure, tested: physics.py (mass, tyre grip, springs, collisions), test_shots.py (three shots, operator camera through spring()), debris and contact sparks in render.py, test_sound.py. Moving test sent, branch render/lagos2-physics. Waiting for his verdict.
If approved: move every car in shots.py to physics.py, longer shots (3-5 s, fewer cuts), roadside long-lens shots, then full render with "shots" key in farm.json, --samples 44 (fewer samples give spotted spray).
Still weak in the test: no dents or scratches left on the cars, spray a bit like cotton balls, car drifts to the frame edge at the end of shot A.
He also wants a DAYTIME version later: needs more detailed danfos, buildings, road and people, sun and sky light.

Earlier STATUS 31 Dec 2026: film finished and sent to Precious, waiting for his reaction (sound has only been measured, not heard). Read REFERENCES.md for the look.
Film: film.mp4 on branch render/lagos2-final. Raw frames: artifacts of GitHub run 52959171870, kept 3 days.
Change only colour or sound: edit post.py or sound.py, then touch finish.json and push (about 10 min). Change picture: run check.py, edit farm.json, push, then put the new run id in finish.json.
Caption must credit the car model: "Car Concept" by Khronos Group / Unity Fan, CC BY 4.0.
Full render: 20 runners, 19 to 35 min each, 580 frames at --scale 60 --samples 24. One runner crashed at random; the farm now retries. Raw frames were 2.8 GB, too big to push, so finishing also runs on GitHub.

## Code
geo.py road shapes (no Blender) | tex2.py extra textures (run ../lagos-chase/tex.py first, then this) | world2.py sets | shots.py the 12 shots | render.py | post.py | sheet.sh quick contact sheet.
Cars, materials and mesh tools come from ../lagos-chase/world.py.
## Learned
- Speed here at --scale 55 --samples 18, two processes: 80-160 s a frame, so about 10 h for all 580. Too slow: use GitHub (point film-farm.yml at this folder and run both texture scripts first).
- Modelled gloves looked fake, so shot 7 shows only wheel top, dials and mirror.
- Shot 8 needs the helicopter in the sky, otherwise it is empty.
- The light circle in shot 12 must stay on the deck and dim enough to show the tyre tracks.
- Billboards carry only our own names: OJO perfume and StudyFolio.
- Weak spots to watch in motion: soft water reflections, dark lower half in shot 8, empty sky in shots 2 and 5.
Vertical 1080x1920, 24 fps, 144 BPM (10 frames a beat), 580 frames = 24.2 s. Night, after rain. No faces, no real brands, police force or number plates.

Story: police and a helicopter hunt one supercar from Oshodi to Third Mainland Bridge. They trap it. The lights go out, and it is gone.
Signature (the rewatch clue): every street lamp dips for a moment as the supercar passes. Small in shots 1, 2, 5, 7, 8. The ending pays it off.

| # | Frames | Starts | Place | Picture |
|---|---|---|---|---|
| 1 | 40 | 0.0 | Oshodi | Lens on the wet road under the black footbridge. Supercar comes straight at us between danfos and whips past; lamp above dips; two police cars follow |
| 2 | 40 | 1.7 | Oshodi | Low behind the car, threading danfos and a truck, black and white kerbs racing by |
| 3 | 30 | 3.3 | Oshodi | Side on: squeezes between two danfos, mirror clipped, sparks |
| 4 | 45 | 4.6 | Oshodi | Helicopter view over low zinc roofs and terminal. Searchlight sweeps, misses the car by one lane |
| 5 | 35 | 6.5 | Expressway | Camera runs backwards ahead of the car, police fan out behind, blue OWORONSHOKI sign passes over |
| 6 | 45 | 7.9 | Ramps | Chase splits: police on the upper ramp, supercar underneath, steel pylon, black water |
| 7 | 50 | 9.8 | Bridge | Driver's view: parapet blocks strobing, lamps sliding over the windscreen, blue lights in the mirror |
| 8 | 35 | 11.9 | Bridge | From just above the lagoon: piers, car streaking past, broken lamp reflections |
| 9 | 30 | 13.3 | Bridge | Police car draws level and hits; sparks along the black and white parapet |
| 10 | 60 | 14.6 | Bridge | Helicopter, very high: whole curve of lamps. Beam slides along the deck and locks on the car. Blue lights ahead too: roadblock |
| 11 | 30 | 17.1 | Bridge | Low front view: white beam slams down on the car, spray glowing, engine drops |
| 12 | 140 | 18.3 | Bridge | ONE unbroken helicopter shot, same framing throughout (below) |

Shot 12: 0-30 lamps die section by section from both ends towards the car. 30-35 car's own lights, then the beam, go out. 35-55 near black: faint orange city glow only, near silence. 55-85 lamps return in a wave. 85-140 beam returns: empty wet road, police stopped in a ring, two tyre trails that stop dead. Last lamp dips once, which loops to shot 1.
Rule: the beam and the police lights must fail with the lamps, otherwise we would still see the car. The framing must not change, or it looks like a cut.

Sound: siren and engine, helicopter thud, heavy switch clunk per lamp section, then only water and wind; lamps return with a hum. No engine at the end.

## Reuse / build
Reuse from projects/lagos-chase: supercar, police cars, danfo, sedan, truck, spray, smoke, sparks, wet road, lens finish.
Build: better danfo (dents, open door, stickers), Oshodi set, ramps, curved twin-deck bridge with piers and parapets, lamps switchable one by one, searchlight with visible beam, dashboard and windscreen, two more police cars.
Hardest: shot 7 (car interior) and 12 (dark but readable). Fallback for 7: bonnet camera.

## Order of work
1. Build sets; one small still per shot. 2. Show Precious stills of 1, 7, 10 and 12. 3. Small motion check. 4. Sound. 5. One full render. 6. Finish and check.
Render time: scaling the first film (455 frames, 2.4-3.1 h) gives about 3-4 h in Claude's workspace at the same quality. Option: the GitHub film-farm (needs its workflow pointed at this project). Laptop is the backup.
