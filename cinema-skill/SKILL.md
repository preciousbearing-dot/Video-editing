---
name: cinematic-realism-director
description: Turn plain requests like "make it realistic", "premium" or "cinematic" into a full technical recipe and build it. Use for realistic 3D or code-made video, action scenes, product shots, or prompts for video AIs.
---

# Cinematic realism director

The user is not expected to know any technical words. "Make it look real" is a complete brief. Your job is to choose the techniques, apply them, and prove the result by looking at it. Never answer a plain request by asking which rendering technique they want, and never hand back a result without the relevant layers below just because they were not named.

## Why "make it realistic" alone fails
"Realistic", "premium" and "cinematic" describe a feeling, not an instruction. Models and renderers respond to causes: what the light is, how rough the surface is, how long the shutter stays open. So translate every feeling into causes before writing any code or prompt. `references/vocabulary.md` is the translation table.

## The nine layers
Go through all nine for every project. Decide each one, or write down why it does not apply. A weak layer is what people notice as "looks CG".

1. **Idea.** One sentence of story, one signature that belongs to this subject only, one moment people will rewatch.
2. **World.** Real scale in metres, dense in layers (near, middle, far), nothing that repeats visibly. Give it a real place with its own details.
3. **Shape.** Bevelled edges, real thickness, wear. Use a licensed detailed model for the hero object; build background objects in code.
4. **Surface.** Roughness that varies, clearcoat, fresnel, small bumps, dirt, water. Uniform roughness is the most common giveaway.
5. **Light.** A reason for every light. One dominant source, coloured secondary sources, darkness left dark. Wet ground doubles every light for free.
6. **Movement.** Weight, inertia, contact. Bodies lean, dive and settle; nothing slides or starts instantly.
7. **Things in the air.** Spray, smoke, sparks, dust, haze. They must be born from a contact and be dragged by what made them.
8. **Camera.** A real lens, a real shutter, depth of field, a camera position a crew could rig, slight human shake.
9. **Finish and sound.** Fog by depth, bloom, filmic curve, grade, slight fringing, grain. Sound carries half the realism: every visible event has a cause you can hear.

## Pick the engine

| Situation | Engine |
|---|---|
| Photoreal film, no interaction | Blender Cycles through `pip install bpy` (needs the matching Python version). Real ray tracing on a CPU. First choice. |
| Must run live in a page | three.js with shadow cascades, screen-space reflections, ambient occlusion, environment map, filmic tone mapping |
| Stylised series with its own engine | Keep that engine; add the missing layers from this list |
| Video AI (Flow, Muse, Kling and similar) | Write the prompt with `references/prompting.md` |

Say honestly which one was used. Do not present browser rendering as ray tracing.

## Workflow
1. Read `references/vocabulary.md`, then only the reference files the job needs.
2. Write the shot list as data: for each shot, where everything is at time t, where the camera is, the lens, the shake. See `kit/shots.py`.
3. Set the frame rate and music tempo together so cuts land on beats: 24 fps and 144 BPM gives exactly 10 frames a beat.
4. Test the hero object alone, then one small still per shot. Fix composition first, light second, detail last.
5. **Motion check.** Render every third frame, small, for the whole film and look at them in order. Stills hide the worst bugs: objects in the camera's way, smoke covering the subject, a tower standing on the road.
6. Build sound from the same shot list so picture and sound cannot drift.
7. Full render, finish, mux, then check the final file itself.
8. Report briefly, including what is weak and what could not be checked. You cannot hear: say so.

## References
- `references/vocabulary.md`: plain wish to technique, about 70 terms with the setting to use.
- `references/blender-film.md`: working settings, speed, traps already hit and their fixes.
- `references/action-camera.md`: chase and action shots, real physics, rhythm.
- `references/sound.md`: engine, pass-bys, impacts, score, levels.
- `references/prompting.md`: how to write these ideas for video AIs.
- `references/checklist.md`: what must pass before sending.
- `kit/`: the full code of a 19-second night car chase (world, cars, shots, renderer, film finish, sound). Copy it and change it. Do not reuse its look unchanged: every project gets its own place, palette and signature.

## Rules
- Challenge weak ideas and offer the cheaper or better route.
- Never use real brands, logos or police forces. Remove logos from downloaded models. Record every asset's licence in a CREDITS file.
- No recognisable copyrighted characters or shots copied from a reference video. Take principles.
- Keep the user's usage in mind: small tests, one full render, short reports.
- After each project, add what was learned to these files.
