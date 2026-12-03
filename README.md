# NER Pabrik Frame Community

**Free AI. Open tools. Zero-cost video production.**

A beginner-oriented, AI-agnostic workflow for creating code-based motion graphics. Use a free AI chat to write HTML, CSS, JavaScript and animation timelines, then render with HyperFrames. Unlike a generative video service, every scene is editable code.

**Status: v0.1.0 development preview.** The zero-cost end-to-end test is not yet complete. No paid service is required by the initial demo; real-world limits and terms still apply.

## Start here

- [Quick start (English)](docs/QUICKSTART.md)
- [Panduan Bahasa Indonesia](docs/QUICKSTART-ID.md)
- [AI instructions](AGENTS.md)
- [Production workflow](WORKFLOW.md)
- [Free-tier guardrails](docs/FREE-TIER.md)
- [Security](SECURITY.md)
- [Measured scene timing (development)](docs/SCENE-TIMING.md)
- [3D diorama (development)](docs/DIORAMA.md)

## Pipeline

Idea → script approval → voice and actual timings → storyboard approval → animation code → captions and original synthesized music → preview/check → MP4 → final review.

The original 12-second no-key rendering demo and isolated Gemini narration smoke test passed and were approved by the maintainer. The integration smoke test also passed and was approved by the maintainer. Multi-scene timing with offline eSpeak NG fallback passed. A Three.js CPU-rendered 3D diorama with separate Gemini narration clips is in testing. The WebGL path, reusable templates and 60-second end-to-end free-account trial remain pending. No personal NER production assets are included.

## Tools

HyperFrames, GSAP, Node.js, Python, FFmpeg and optionally Gemini TTS. Free AI chat accounts can produce code manually; direct repository access and autonomous agents are optional. Use local rendering for routine production. GitHub Actions is intended for limited software development, example and CI validation runs subject to GitHub's terms, not an unlimited video render farm.

## License

Project licensing is pending maintainer review. Public visibility is not an open-source license. Third-party dependencies retain their own terms. Do not assume commercial rights over external audio, fonts or AI outputs.

