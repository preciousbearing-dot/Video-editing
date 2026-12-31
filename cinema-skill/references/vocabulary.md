# What they say, what you do

The words on the left are how people actually ask. Apply the right-hand side without being asked.

## Whole-look wishes
| They say | Do this |
|---|---|
| "realistic", "real life" | Physically based materials, path tracing or its live equivalents, varied roughness, bevels, real lens and shutter, filmic curve, grain |
| "premium", "expensive" | Fewer things, better lit. One dominant light, controlled palette of two or three hues, long soft reflections, slow heavy camera |
| "cinematic", "like a movie" | 24 fps, 180 degree shutter, depth of field, motivated light, haze, contrast between warm and cool, restraint in the grade |
| "it looks fake / plastic" | Roughness map, small bumps, dirt, bevels, lower base colour (nothing above 0.8), remove light that has no source |
| "it looks flat" | Fog by depth, rim light, foreground object, longer lens or stronger light direction |
| "it looks empty" | Three depth layers, secondary motion, set dressing that explains the place |
| "it feels slow" | Closer camera to the ground, wider lens, nearer objects passing, longer shutter, shorter shots, sound pass-bys |
| "make it hit harder" | Silence before, shake at contact, flash, debris, low thump, one longer reaction shot |
| "make it feel alive" | Overlapping movement, breathing camera, wind, flicker, small irregular delays |

## The seven from the reel
| Term | Meaning | Use |
|---|---|---|
| Procedural generation | Rules and randomness build many varied things | Cities, crowds, foliage. Always seed it, and exclude roads and camera paths |
| Curtain wall glass | Glass facade hung on a frame, rooms visible behind | Recess the panes, put pictures of rooms behind, keep the glass reflective on top |
| Cascaded shadows | Several shadow maps, sharp near and coarse far | Live engines only. A path tracer has correct shadows already |
| Fresnel reflections | Surfaces mirror more at shallow angles | Automatic in physical materials. Never fake it with constant shine |
| Voronoi fracture | Breaks a shape into irregular cells | Glass, stone. Cluster smaller cells at the impact point; equal-sized pieces look fake |
| Rigid body physics | Solid objects collide and tumble | Debris, crashes. Simple pieces can use exact throw equations instead |
| Depth of field | Only one distance is sharp | Focus on the subject; f/2.8 to f/4 for drama, deeper for wide shots |

## Surface
| Term | Use |
|---|---|
| PBR material | Base colour, roughness, metalness, normal. The base of everything |
| Roughness variation | Noise between about 0.03 (water) and 0.5. Most important single realism control |
| Clearcoat | Second glossy layer: car paint, lacquer, wet skin. Coat 1, coat roughness 0.02 to 0.03 |
| Metallic flake | Tiny normal variation under the coat for car paint |
| Normal, bump, displacement | Fine detail by light only, or by real shape when seen at the edge |
| Subsurface scattering | Skin, wax, leaves, food |
| Transmission, IOR | Glass 1.5, water 1.33. Give glass real thickness |
| Anisotropy | Brushed metal, hair: stretched highlights |
| Iridescence | Oil film, coated lenses, beetles |
| Decals, wear, edge dirt | Scratches where hands and wind would touch |
| Bevel | Every hard edge gets a small radius so it catches light |
| Wet look | Darker base, low roughness, puddles by noise, ripples by small bump |

## Light
| Term | Use |
|---|---|
| Motivated light | Every light has a visible or believable source |
| Key, fill, rim | Main direction, softened shadows, separation from background |
| Practical | Lamp or sign seen in shot; add a real light beside it |
| Global illumination | Bounced light. One or two diffuse bounces are enough at night |
| HDRI environment | Photographed sky for lighting and reflections, best for products |
| Colour temperature | Sodium street 2000 to 2700K, shop 4000K, headlight 5500 to 6500K, moon as blue |
| Volumetric light, god rays | Haze that shows beams. Costly; depth fog plus bloom is the cheap route |
| Ambient occlusion | Darkening in corners. Live engines only |
| Caustics | Light focused by glass or water. Usually switch off for speed |
| Light tree, light sampling | Needed when there are many small lights |

## Movement and effects
| Term | Use |
|---|---|
| Weight transfer | Body dives when braking, squats on power, rolls outward in a turn |
| Slip angle, opposite lock | A drifting car points inside its path and steers outward |
| Suspension settle | Damped bounce after landing: offset times exp(-kt) times cos(wt) |
| Ballistics | Jumps use gravity 9.81 and the real speed. Slow time, never gravity |
| Follow-through, overlap | Parts arrive at different times |
| Secondary motion | Cables, antenna, cloth, loose load |
| Particles from contact | Spray, smoke and sparks start at the contact and inherit 30 to 80 percent of its speed, then drag |
| Billboard puffs | Soft camera-facing pictures for smoke and spray. Fade them near the lens |
| Fluid, cloth, soft body | Use only when it is the subject; it costs days |

## Camera
| Term | Use |
|---|---|
| Focal length | 18 to 24 speed and space, 35 natural, 50 to 85 portrait and product, 100+ compression |
| 180 degree shutter | Blur lasts half a frame. Less (0.35) for head-on shots so the subject stays readable |
| Tracking, dolly, crane, drone, whip pan, orbit | Name and use one per shot, with a reason |
| Low angle | Speed and power. 0.4 m for cars |
| Compression | Long lens stacks pursuer and pursued together |
| Parallax | Near objects crossing the frame sell depth and speed |
| Handheld noise | Sum of slow sines, not random jumps. Peak at impacts |
| Anamorphic streak | Thin blue horizontal flare. Use very little |

## Finish
| Term | Use |
|---|---|
| HDR render (EXR) | Always render to it, grade afterwards without re-rendering |
| Tone mapping: ACES, AgX, filmic | Lets bright lights roll to white like film |
| Bloom, halation | Sum of several blur sizes on values above 1 |
| Depth or mist pass | Fog colour taken from a blurred copy of the picture |
| Colour grade | Slight cool shadows, warm highlights, one saturation move |
| Chromatic aberration, vignette, grain | Barely visible. If noticed, halve it |
| Denoising | Lets a few samples look clean. Check for smearing on moving detail |
