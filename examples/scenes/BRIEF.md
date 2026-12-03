# Scene timing test

Three original Indonesian lines are synthesized independently using eSpeak NG as a zero-API offline fallback. The goal is to test a generic measured scene timeline, not voice quality. Captions switch at actual audio-segment boundaries; this is not word-level alignment. The same assembly command accepts WAV recordings or individually generated Gemini WAV files. No Gemini key is used by this CI test. eSpeak NG is a separate dependency and its license must be reviewed before redistribution; it is installed from the runner's package manager, not bundled.
