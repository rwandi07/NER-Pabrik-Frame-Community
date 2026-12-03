# Quick start (development preview)

1. Create a free GitHub account and use a free AI chat of your choice.
2. Read AGENTS.md and WORKFLOW.md. Give the AI those instructions along with your topic.
3. Ask for a brief first, then a storyboard and complete source files. Review the files before running them.
4. For the initial demo, use Node.js 22+, Python 3 and FFmpeg on your computer. From the repository root run:

```sh
cd examples/demo
npm install
python3 ../../tools/generate_music.py assets/music.wav 12
npm run check
npm run snapshot
npm run render
```

Install the browser if prompted by HyperFrames, following its CLI documentation. Output: examples/demo/output/demo.mp4. On Windows use python instead of python3 if needed.

The development branch includes a limited GitHub Actions smoke test for this same example; open Actions and inspect the run/artifact if successful. This is a test, not a hosted video service. No key is required for this demo.

For voice, use Google AI Studio's speech generation with an eligible free account, download WAV, and measure its length using ffprobe. If the free tier is unavailable, use your own recording. Automatic integration and 3D templates are not yet implemented.

Suggested AI prompt: "Follow AGENTS.md and WORKFLOW.md. Draft an Indonesian 60-second motion graphic brief, using only free tools. Wait for my script approval. Do not invent narration timing, and do not claim rendering succeeds unless tested."
