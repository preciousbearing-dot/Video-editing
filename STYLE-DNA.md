# Editing DNA (studied 2026-12-29 from his Pinterest recording, 7 clips opened)
Learn the principle, never copy a layout. Pick 3-4 moves per video, not all of them.

1. **Real background stays.** Text and cards sit between the person and their own room. Edges look perfect because the background still matches. Replace the background only for a deliberate beat.
2. **Headroom is the stage.** Speaker fills the lower 60-70%; type lives above and tucks behind the head. Tight selfie footage must be scaled down and the wall extended.
3. **Two caption levels.** Quiet: 1-3 words, small, tight-tracked bold grotesque, plain cut or fast fade. Hero: one word per sentence goes huge, in a contrasting font (serif or script), often behind the head.
4. **One accent colour**, used on the hero word only (pink "income", dark red "inauthentic").
5. **Comments: his rule (2026-12-29) is a quick pop, a small bounce, then settle and drift gently; never static.** What the references did: cards are cut on. Small white screenshot-style cards, plain corners, avatar + name + Reply. One appears per beat, in 1-2 frames, staggered left/right, and stays until the pile is full. Then all cleared by one cut.
6. **Graphics match the exact word** (checklist ticks, chart grows, fonts named are shown in that font).
7. **Punch-in ladder** 1.0 / 1.4 / 1.8 on stressed words; slow drift between.
8. **Light as an edit:** the frame dims before an important line, then returns.
9. **Moody separation:** warm practical light behind, controlled face, soft background blur.
10. **Pattern breaks** every 2-4 s: frame break, phone frame, pull-back, zoom-through. Never two big ones together.
11. **Voice** is close, warm, dark on top. Our first pass over-boosted 2-12 kHz and sounded like a phone.

## Technical rules
- Cutout: kit/cut.py `clean()` (choke edge, rebuild edge colour from inside the person). Never mirror clothing to extend a frame; it makes a fake seam.
- Voice: DeepFilterNet (GitHub release v0.5.6, `--pf -a 22`), then kit/voice.py matches the tone curve, compresses, -14 LUFS.
