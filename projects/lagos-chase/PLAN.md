# Lagos night chase (code-made, 19 s, vertical)
Story: crimson supercar flees two interceptors through a wet Lagos night, ends by jumping an opening drawbridge.
Shots live in shots.py as data. 24 fps + 144 BPM = 10 frames a beat, so all cuts land on the beat.
Render: two processes `render.py --scale 40 --samples 8 --every 0/2` and `1/2`, then `post.py --w 1080`, `sound.py`, mux.
Higher quality: raise --scale to 75 or 100 and --samples to 24 or more.
Parallel rendering on GitHub works (.github/workflows/render-farm.yml, started by changing farm.json), but its result storage cannot be reached from the Claude workspace.
Fixes learned: see the cinematic-realism-director skill.
