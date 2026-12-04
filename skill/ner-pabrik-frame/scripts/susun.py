"""Susun proyek video siap render dari template gaya + data + audio.

Pakai:
  python susun.py --gaya siluet --data data.json --audio campuran.wav --out proyek/
Hasil: proyek/index.html (halaman mandiri, 1080x1920) + proyek/assets/ (huruf, gambar, audio.wav).
Halaman menggambar frame lewat event 'hf-seek' (window.dispatchEvent) sehingga bisa dirender per frame oleh render.py.
"""
import argparse, json, re, shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent

SHIM = """<script>
window.__timelines = {};
window.gsap = { timeline: function () { return {}; } };
</script>"""


def susun(gaya, data, audio, out):
    tdir = SKILL / 'templates' / gaya
    src = (tdir / 'film.html').read_text(encoding='utf-8')
    m = re.search(r'<template>(.*)</template>', src, re.S)
    inner = m.group(1) if m else src
    dur = float(data.get('dur') or data.get('DUR'))
    inner = inner.replace('__DUR__', str(dur)).replace('/*DATA*/null', json.dumps(data, ensure_ascii=False))
    html = ('<!doctype html><html lang="id"><head><meta charset="utf-8">'
            '<style>html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#000}'
            '#root{position:relative;width:1080px;height:1920px;overflow:hidden}</style>'
            f'<script>window.__DATA = {json.dumps(data, ensure_ascii=False)};</script>{SHIM}</head>'
            f'<body><div id="root">{inner}</div></body></html>')
    out = Path(out)
    (out / 'assets').mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL / 'templates' / 'fonts', out / 'assets' / 'fonts', dirs_exist_ok=True)
    if (tdir / 'assets').exists():
        shutil.copytree(tdir / 'assets', out / 'assets', dirs_exist_ok=True)
    if audio:
        # AAC kecil (±2 MB) supaya paket render ringan diunggah ke GitHub/dikirim
        import subprocess
        try:
            ffm = shutil.which('ffmpeg') or __import__('imageio_ffmpeg').get_ffmpeg_exe()
            subprocess.run([ffm, '-v', 'error', '-y', '-i', str(audio), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                            str(out / 'assets' / 'audio.m4a')], check=True)
        except Exception:
            shutil.copy(audio, out / 'assets' / 'audio.wav')
    (out / 'index.html').write_text(html, encoding='utf-8')
    (out / 'proyek.json').write_text(json.dumps({'gaya': gaya, 'durasi': dur, 'audio': bool(audio)}, indent=1))
    print(f'proyek siap: {out}/index.html  ({dur} detik)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--gaya', required=True, help='nama folder di templates/ (siluet, ukiran)')
    ap.add_argument('--data', required=True)
    ap.add_argument('--audio')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    susun(a.gaya, json.loads(Path(a.data).read_text(encoding='utf-8')), a.audio, a.out)
