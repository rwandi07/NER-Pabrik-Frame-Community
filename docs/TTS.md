# Gemini voice: development test

Use only a project explicitly marked Free Tier in Google AI Studio with billing disabled. The script cannot verify your billing tier from an API key. Check https://ai.google.dev/gemini-api/docs/pricing before use.

The development smoke test makes one request to Gemini 3.8 Flash TTS (listed with a free tier on 2026-12-03), using the Interactions REST API and voice Kore. It outputs WAV and JSON with measured segment length. No automatic retries, paid fallback or third-party packages. It does not provide word-level timestamps. A successful response does not prove zero billing; verify usage in your account.

For local use, set GEMINI_API_KEY in your environment securely, then run:

    python3 tools/generate_voice.py examples/voice-smoke/narration.txt output/narration.wav

Do not paste the key into chat or commit it. The development CI uses an isolated, read-only job, no render code and a public sample only. Artifacts from a public repository are publicly downloadable; never use private client scripts here. The test triggers only on trusted development-branch changes to its own files, not pull requests. Review any changes before pushing. For release, redesign as explicit opt-in with protected secrets and review workflow security.

Fallback: record your own speech offline if quota or model availability fails. See https://ai.google.dev/gemini-api/docs/speech-generation for the REST schema.
