"""Generate a single approved narration segment with Gemini 3.8 TTS.
Only the Python standard library is required. No automatic retries or paid fallback.
Use a free-tier project with billing disabled; an API key alone does not prove its billing tier.
"""
import argparse
import base64
import io
import json
import os
from pathlib import Path
import struct
import urllib.error
import urllib.request
import wave

MODEL = "gemini-3.8-flash-tts"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

def generate(text, out, voice="Kore"):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is missing. Configure your own free-tier key.")
    if not 1 <= len(text) <= 1200:
        raise SystemExit("Narration must be 1–1200 characters.")
    payload = {
        "model": MODEL,
        "input": [{"type": "user_input", "content": [{
            "type": "text", "text": text,
            "annotations": [{"type": "speech_metadata",
                             "style": "Clear, natural narration, moderate pace, Indonesian pronunciation"}]
        }]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
        "store": False,
    }
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as res:
            result = json.loads(res.read(16 * 1024 * 1024))
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"Gemini HTTP {exc.code}. Check free-tier access/quota. No retries or paid fallback.") from None
    except (urllib.error.URLError, TimeoutError):
        raise SystemExit("Gemini connection failed. No automatic retry.") from None
    blocks = [part for step in result.get("steps", []) if step.get("type") == "model_output"
              for part in step.get("content", []) if part.get("type") == "audio" and part.get("data")]
    if not blocks:
        raise SystemExit("Gemini returned no audio; inspect account/model availability.")
    raw = base64.b64decode(blocks[-1]["data"], validate=True)
    with wave.open(io.BytesIO(raw), "rb") as w:
        rate, channels, width, frames = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        if (rate, channels, width) != (24000, 1, 2):
            raise SystemExit("Unexpected WAV format.")
        samples = w.readframes(frames)
    duration = frames / rate
    if not 0.5 <= duration <= 120 or len(samples) != frames * 2:
        raise SystemExit("Unexpected audio duration or truncated WAV.")
    peak = max(abs(v[0]) for v in struct.iter_unpack("<h", samples))
    if peak < 100:
        raise SystemExit("Audio is silent.")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    info = {"model": MODEL, "voice": voice, "text": text, "duration_seconds": round(duration, 6),
            "sample_rate": rate, "channels": channels, "peak": peak,
            "segments": [{"text": text, "start": 0, "end": round(duration, 6)}]}
    out.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated WAV: {duration:.2f}s, {rate} Hz, mono. Model: {MODEL}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--voice", choices=["Kore", "Charon", "Puck"], default="Kore")
    args = parser.parse_args()
    generate(args.script.read_text(encoding="utf-8").strip(), args.output, args.voice)
