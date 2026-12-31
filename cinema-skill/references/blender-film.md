# Film rendering with Blender from Python

## Setup
`pip download bpy --no-deps` then `pip install` it. The wheel needs the exact Python version it was built for (bpy 5.3.1 needs 3.13). No GPU is required. Free model sources reachable from GitHub: Khronos glTF Sample Assets (check each licence; its logos are excluded). Poly Haven and Hugging Face are usually blocked from the workspace.

## Settings that worked for a night city
- Cycles, OpenImageDenoise on, light tree on, reflective and refractive caustics off.
- Bounces: total 4, diffuse 1, glossy 2, transmission 2, transparent 24 (smoke layers need it).
- Clamp indirect 4, clamp direct 0, blur glossy 0.4.
- 8 samples survive in moving shots, 20 to 48 for stills and slow shots.
- Motion blur 0.5, DWAA half-float multilayer EXR with depth and mist passes.
- Emissive windows and signs: set the material's emission sampling to NONE, and put a few real area lights beside them. Clean picture, correct reflections.
- Headlights: hide the spot light from glossy rays, or the road shows a white blob. Let the lamp mesh do the reflecting.

## Moving things
For every rendered frame, clear animation on moving objects and key them at frames 0, 1 and 2 (before, at, after). The renderer then blurs everything correctly, and any frame can be rendered alone or in any order. Drive all positions from functions of time. Derive heading, lean and pitch from the path itself.

## Speed on two CPU cores
Run two processes with `--every 0/2` and `1/2`; scene loading is single-threaded so this nearly doubles speed. Typical: 432x768 at 8 samples, 20 seconds a frame in a dense street, about 9 on the bridge. Upscale the HDR frame before bloom, sharpening and grain, so the finish is native 1080x1920.

## Bugs already met
| Symptom | Cause | Fix |
|---|---|---|
| Camera flies elsewhere in most shots | Python functions share the last value of a loop variable | Bind it: `def cam(t, h=h)` |
| Black frames mid-shot | Random background tower on the camera path | Exclude roads and paths when scattering |
| Spray invisible | Puffs left metres behind, too thin | Inherit 30 to 80 percent of the car's speed, raise density, add faint self-glow |
| Smoke hides the subject | Puffs near the lens | Fade between 1.2 and 5.5 m from camera |
| Speckled fog edges | Depth pass has one sample | Use the mist pass, then median and small blur |
| Skyline looks like toy blocks | Window picture too large and too bright | 64x64 cells, about 80 percent dark, a few fully lit floors, push beyond 330 m |
| Pieces of the EXR missing | Passes stored as separate parts | Merge channels from all parts |
| Oncoming traffic sits crooked in its lane | Heading was scaled down to smooth lane changes, which also scales the half turn of cars facing the other way | Smooth only cars going forward. Check traffic from above |

## Time budget (two CPU cores)
The 455-frame chase took about 4 hours at 432x768 and 8 samples, after a 35-minute motion check. Tell the user the time before starting. Long renders survive a worker restart if started with nohup and one file per frame.
