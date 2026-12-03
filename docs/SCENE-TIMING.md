# Measured scene timing (development)

Each scene has a short title and narration in scenes.json. Supply separately recorded WAVs named 001.wav, 002.wav, etc. in a chosen folder. Run from the repo root:

    python tools/prepare_scenes.py examples/scenes examples/scenes/assets/voice

This concatenates normalized audio with a 0.25-second inter-scene gap, measures exact sample lengths, builds a scene timeline and generates a caption per scene. It also synthesizes original music and mixes it beneath narration. Then use the example's npm install, check and render commands (Node, Python, FFmpeg, browser required).

To use eSpeak NG offline, install it and run:

    python tools/scene_voice.py examples/scenes/scenes.json examples/scenes/assets/voice --engine espeak

The offline voice is robotic; it is a fallback, not the preferred narrator. To use Gemini Kore, set the GEMINI_API_KEY environment variable securely, verify your free-tier billing status and quota, and run the same command with --engine gemini --confirm-free-tier. One request per scene, no paid fallback or automatic retry. Do not generate again when clips already exist. Store them locally for reuse. Never commit private audio or keys.

The scene smoke test uses no Gemini requests. It checks real audio boundaries, not word-level alignment. Visual inspection of snapshots and full video is required after CI. The Gemini multi-scene route has not yet been tested.
