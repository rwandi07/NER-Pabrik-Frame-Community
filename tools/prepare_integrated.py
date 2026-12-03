"""Prepare a demo using an already approved, single-segment WAV and JSON."""
import argparse
import html
import json
import math
from pathlib import Path
import subprocess
import wave

def prepare(folder, voice_dir):
    folder, voice_dir = Path(folder), Path(voice_dir)
    wav, meta = voice_dir / "narration.wav", voice_dir / "narration.json"
    info = json.loads(meta.read_text(encoding="utf-8"))
    with wave.open(str(wav), "rb") as f:
        speech = f.getnframes() / f.getframerate()
    if not 1 <= speech <= 90 or abs(speech - float(info["duration_seconds"])) > 0.05:
        raise ValueError("Narration timing invalid")
    text = info["text"].strip()
    if not text or len(text) > 250:
        raise ValueError("Demo caption must fit one readable segment")
    total = math.ceil((speech + 2.5) * 30) / 30
    assets = folder / "assets"
    assets.mkdir(exist_ok=True)
    output = folder / "output"
    output.mkdir(exist_ok=True)
    subprocess.run(["python3", str(Path(__file__).with_name("generate_music.py")), str(assets / "music.wav"), str(total)], check=True)
    # Keep music low under speech; normalize the output format and pad the ending.
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav), "-i", str(assets / "music.wav"),
        "-filter_complex", "[0:a]volume=1,apad[v];[1:a]volume=0.22[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]",
        "-map", "[a]", "-t", str(total), "-ar", "48000", "-ac", "2", str(assets / "mix.wav")], check=True)
    template = (folder / "template.html.txt").read_text(encoding="utf-8")
    (folder / "index.html").write_text(template.replace("__TOTAL__", str(total)).replace("__SPEECH__", str(speech)).replace("__CAPTION__", html.escape(text)), encoding="utf-8")
    (output / "timing.json").write_text(json.dumps({"speech_seconds":speech,"video_seconds":total,"caption_segments":[{"start":0,"end":speech,"text":text}]},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Speech {speech:.3f}s; video {total:.3f}s; one measured caption segment.")
if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("voice_dir")
    a=p.parse_args()
    prepare(a.folder,a.voice_dir)
