# Sound
**Voice.** `voice.py`. Do not boost highs to get "clarity": that is the phone sound. Creators' voices roll off above 2 kHz and are full at 120-500 Hz.

**Effects.** Each one has a cause on screen and lands on its picture. Vary pitch and left/right for repeats. Start near: pops -14 dB, paper -13, whoosh -18, impacts -10, shutter -5. If a word becomes hard to transcribe, the effect on top of it is too loud.

**Music.** Fit the topic's energy and let the user pick. Energetic edits: 2-5 dB under the voice with light ducking. Calm: 8-12. Silence is an effect: cut the music on a freeze, muffle it under an aside, bring it back on the turn.

**Finding sounds.** Freesound works through a small GitHub Action: put `assets/freesound-workflow.yml` in `.github/workflows/`, `freesound_fetch.py` as `sound/fetch.py`, a `sound/requests.json` like `{"pop":["bubble pop",0.03,1,5]}` (query, shortest, longest, how many) and the key in the repository secret `FREESOUND_API_KEY`. It only takes CC0 sounds. Short plain queries work best.

**Levels.** -14 LUFS, peaks under -1 dB.
