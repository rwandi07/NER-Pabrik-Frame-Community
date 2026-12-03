"""Build a measured multi-scene timeline from separate WAVs; no network or API key."""
import argparse
import html
import json
import math
from pathlib import Path
import subprocess
import sys
import wave
from tempfile import TemporaryDirectory

RATE = 24000
GAP = 0.25
TAIL = 2.5

def command(*args):
    subprocess.run(list(args), check=True)

def prepare(folder, voice_dir):
    folder, voice_dir = Path(folder), Path(voice_dir)
    scenes = json.loads((folder / "scenes.json").read_text(encoding="utf-8"))
    if not isinstance(scenes, list) or not 2 <= len(scenes) <= 20:
        raise ValueError("Expected 2–20 scenes")
    assets, output = folder / "assets", folder / "output"
    assets.mkdir(exist_ok=True)
    output.mkdir(exist_ok=True)
    timings, cursor = [], 0
    speech_file = assets / "speech.wav"
    with TemporaryDirectory() as tmp, wave.open(str(speech_file), "wb") as joined:
        joined.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for i, scene in enumerate(scenes):
            title, text = scene["title"].strip(), scene["text"].strip()
            if not 1 <= len(title) <= 36 or not 1 <= len(text) <= 130:
                raise ValueError("Keep scene titles/captions concise")
            path = Path(tmp) / f"{i:03}.wav"
            command("ffmpeg", "-v", "error", "-y", "-i", str(voice_dir / f"{i+1:03}.wav"), "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(path))
            with wave.open(str(path), "rb") as segment:
                frames = segment.getnframes()
                if not RATE//2 <= frames <= RATE*60:
                    raise ValueError("Unexpected scene duration")
                raw = segment.readframes(frames)
            if len(raw) != frames*2:
                raise ValueError("Truncated audio")
            start = cursor / RATE
            joined.writeframes(raw)
            cursor += frames
            end = cursor / RATE
            timings.append(dict(title=title, text=text, start=start, end=end, duration=end-start))
            if i+1 < len(scenes):
                silence = round(RATE*GAP)
                joined.writeframes(b"\0"*(2*silence))
                cursor += silence
    speech = cursor / RATE
    total = math.ceil((speech + TAIL)*30)/30
    if total > 300:
        raise ValueError("Demo exceeds 300s")
    command(sys.executable, str(Path(__file__).with_name("generate_music.py")), str(assets/"music.wav"), str(total))
    command("ffmpeg","-v","error","-y","-i",str(speech_file),"-i",str(assets/"music.wav"),"-filter_complex","[0:a]apad[v];[1:a]volume=0.22[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]","-map","[a]","-t",str(total),"-ar","48000","-ac","2",str(assets/"mix.wav"))
    # JSON in a script context: escape less-than to prevent HTML/script injection.
    embedded = json.dumps(timings, ensure_ascii=True).replace("<", "\\u003c")
    page = (folder/"template.html.txt").read_text(encoding="utf-8")
    for token,value in {"__TOTAL__":str(total),"__SPEECH__":str(speech),"__SCENES__":embedded,"__CAPTION__":html.escape(timings[0]["text"]),"__TITLE__":html.escape(timings[0]["title"])}.items():
        page = page.replace(token,value)
    (folder/"index.html").write_text(page,encoding="utf-8")
    (output/"timing.json").write_text(json.dumps(dict(speech_seconds=speech,video_seconds=total,scenes=timings),ensure_ascii=False,indent=2),encoding="utf-8")
    for s in timings:
        print(f'{s["title"]}: {s["start"]:.3f}–{s["end"]:.3f}s')
    print(f"Total video: {total:.3f}s")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("voice_dir")
    a=p.parse_args()
    prepare(a.folder,a.voice_dir)
