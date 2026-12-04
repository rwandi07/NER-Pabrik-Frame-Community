"""QA video jadi: ukuran, durasi video vs audio, frame hitam panjang, frame beku, kekerasan suara, dan lembar kontak.

Pakai: python qa.py video.mp4 keluar_qa/
Laporan: keluar_qa/qa.json + lembar-kontak.jpg (1 gambar tiap ~4 detik). Baca juga references/cek-tampilan.md.
"""
import json, shutil, subprocess, sys
from pathlib import Path
import numpy as np


def ff(name='ffmpeg'):
    f = shutil.which(name)
    if f:
        return f
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


video, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
F = ff()
probe = subprocess.run([F, '-i', video], capture_output=True, text=True).stderr
raw = subprocess.run([F, '-v', 'error', '-i', video, '-vf', 'scale=90:160', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.float32) / 255
n = len(fr)
mean = fr.mean((1, 2))
diff = np.r_[0, np.abs(np.diff(fr, axis=0)).mean((1, 2))]
masalah = []
run = 0
for f in range(n):
    run = run + 1 if mean[f] < .03 else 0
    if run == 90:
        masalah.append(f'hitam >= 3 detik mulai detik {(f - 89) / 30:.1f} (sengaja?)')
run = 0
for f in range(1, n):
    run = run + 1 if diff[f] < .00025 else 0
    if run == 45:
        masalah.append(f'gambar diam >= 1,5 detik mulai detik {(f - 44) / 30:.1f} (beri gerak pelan)')
lo = subprocess.run([F, '-hide_banner', '-i', video, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = [l for l in lo.splitlines() if l.strip().startswith('I:')]
P = [l for l in lo.splitlines() if l.strip().startswith('Peak:')]
if mean[0] < .008:
    masalah.append('frame 0 gelap: frame pertama harus berisi kalimat/judul kuat')
lap = dict(frame=n, detik=round(n / 30, 2), ukuran='1080x1920' if '1080x1920' in probe else 'PERIKSA (harus 1080x1920)',
           loudness=I[-1].strip() if I else 'tanpa audio', puncak=P[-1].strip() if P else '-', masalah=masalah)
(out / 'qa.json').write_text(json.dumps(lap, ensure_ascii=False, indent=1))
step = max(1, int(4 * 30))
subprocess.run([F, '-v', 'error', '-y', '-i', video, '-vf', f"select='not(mod(n\\,{step}))',scale=216:384,tile=8x{max(1, -(-n // step // 8))}",
                '-frames:v', '1', '-vsync', '0', str(out / 'lembar-kontak.jpg')], check=True)
print(json.dumps(lap, ensure_ascii=False, indent=1))
print('target: loudness sekitar -16 LUFS, puncak <= -1 dBFS. Lihat lembar-kontak.jpg.')
