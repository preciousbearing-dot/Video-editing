# Talking-head editing kit (v0.1, 2026-12-29)

    bash setup.sh && export MODELS=$PWD/models
    python3 edit.py plan   raw.mp4 job/            # transcript + cut list
    python3 edit.py render raw.mp4 job/ final.mp4 --behind "BIG WORD" 0.6 2.6

Claude reviews `job/edl.json` (segments, zoom) and `job/words.json` (spelling, cuts) before every render.

**Tested on a synthetic take:** word timings, pause and retake cuts, punch-in zooms, voice clean-up, word-highlight captions, text behind the speaker.

**Not tested yet:** real phone footage, Nigerian accent accuracy, um/uh removal on real speech, 16:9, long takes.

**Not built yet:** sound effects, music ducking, b-roll, motion graphics (plan: HyperFrames, Apache 2.0).

Rules: every sound effect needs a cause on screen. Never commit raw footage to git. English only for now (speech model is Parakeet v2).
