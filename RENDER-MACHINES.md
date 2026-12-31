# Where we render (all free)
Test: 4 frames of the Lagos chase at 432x768, 8 samples, 31 Dec 2026.

| Machine | Frame times (s) | Full 19 s film | Use |
|---|---|---|---|
| Claude's workspace, 2 cores | 30, 19, 13, 13 | about 2.4 to 3.1 h | main |
| Precious's HP ProBook 650 G2, i5-6300U, 8 GB, Windows 11 | 26, 19, 16, 14 | about 2.5 h | equal backup, or share the work |

Sharing: both render the same shots with `--every 0/2` on one machine and `--every 1/2` on the other, then put all .exr files together. Same code version on both.
Laptop notes: engine is installed through uv (bpy 5.3.1, Python 3.13), use absolute output paths, built-in keyboard is faulty so launchers must be mouse only, power is unsteady (finished frames are kept, rerun to continue). Long runs may slow down with heat; not measured yet.
GitHub runners: light use only, for this repo's own films.
