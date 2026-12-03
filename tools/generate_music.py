"""Original procedural background music using only Python's standard library."""
import math
import struct
import sys
import wave
from pathlib import Path

def generate(path, duration):
    if not 0 < duration <= 300:
        raise ValueError("Duration must be between 0 and 300 seconds")
    rate = 24000
    chords = [(220, 261.63, 329.63), (174.61, 220, 261.63),
              (130.81, 164.81, 196), (196, 246.94, 293.66)]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = bytearray()
    for i in range(round(rate * duration)):
        t = i / rate
        chord = chords[int(t / 2) % len(chords)]
        beat = t % 0.5
        note = chord[int(t * 4) % 3] * 2
        pad = sum(math.sin(2 * math.pi * f * t) for f in chord) * 0.035
        pluck = math.sin(2 * math.pi * note * t) * math.exp(-13 * (t % 0.25)) * 0.09
        kick = math.sin(2 * math.pi * 58 * beat) * math.exp(-24 * beat) * 0.1
        fade = min(1, t / 0.3, (duration - t) / 0.6)
        sample = round(32767 * (pad + pluck + kick) * fade)
        data.extend(struct.pack("<h", max(-32768, min(32767, sample))))
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(data)

if __name__ == "__main__":
    generate(sys.argv[1], float(sys.argv[2]))
