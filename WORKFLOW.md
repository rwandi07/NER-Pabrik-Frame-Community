# Production workflow

1. Topic and purpose: user decides length, format and visual style.
2. Brief: AI writes scene-by-scene narration, visual plan and factual sources; user approves.
3. Voice: generate via an eligible Gemini free tier or record locally. Save WAV; measure durations with ffprobe. Keep the speech file separate from animation.
4. Storyboard: AI builds a deterministic composition and samples frames at key scene times. User approves the static frames.
5. Assembly: animate to actual audio timings; add captions, original synthesized background music and effects. Lower music beneath speech. Do not reuse private NER branding.
6. Validate: check composition, inspect snapshot images, render MP4, review full video and audio.
7. Publish only after approval; retain source, brief and dependency information locally.

## Development milestones

- [x] Clean repository and AI-agnostic instructions
- [x] Original no-key 2D demo and synthesized music script (implementation)
- [x] Confirm CI smoke test and inspect artifact (user approved)
- [x] Gemini TTS single-segment smoke test and user voice approval (billing verification pending)
- [x] Offline eSpeak NG fallback (CI passed)
- [x] Verify integration smoke test: measured segment caption, synthesized music and audio mix (CI passed, user approved)
- [x] Verify multi-scene measured timing and offline voice smoke test (CI passed; user viewed artifact)
- [ ] Verify optional Gemini multi-scene route (three-clip diorama test added)
- [ ] Finer caption timing
- [ ] Verify Three.js CPU-rendered diorama and inspect storyboard (implementation added)
- [ ] Reusable 3D templates and optional WebGL path
- [ ] Full 60-second 1080 × 1920 zero-cost test
- [ ] Dependency and project license review before release
