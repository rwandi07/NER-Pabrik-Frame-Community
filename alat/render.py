"""Render proyek (index.html) menjadi MP4, per potongan supaya aman dari batas waktu dan bisa dilanjutkan.

Pakai:
  python render.py proyek/ --potong 0          # render potongan ke-0 (default 10 detik per potongan)
  python render.py proyek/ --semua             # render semua potongan yang belum ada (berhenti bila waktu habis)
  python render.py proyek/ --gabung out.mp4    # gabung semua potongan + audio menjadi MP4 final
  python render.py proyek/ --still 0.1,12,40 --lembar storyboard.jpg   # gambar diam (storyboard)
Opsi: --detik-per-potong 10, --fps 30, --batas-waktu 240 (detik kerja per panggilan; untuk --semua)

Butuh: Python 'playwright' (+ browser Chromium) dan ffmpeg (atau paket 'imageio-ffmpeg').
"""
import argparse, json, math, os, shutil, subprocess, sys, time
from pathlib import Path


def ffmpeg_exe():
    f = shutil.which('ffmpeg')
    if f:
        return f
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit('ffmpeg tidak ada. Coba: pip install imageio-ffmpeg')


def browser(pw):
    """Urutan: NER_BROWSER (path) -> Chromium bawaan Playwright -> Microsoft Edge -> Google Chrome -> chromium di PATH."""
    args = ['--allow-file-access-from-files']
    tries = []
    if os.environ.get('NER_BROWSER'):
        tries.append(dict(executable_path=os.environ['NER_BROWSER']))
    tries += [dict(), dict(channel='msedge'), dict(channel='chrome')]
    for name in ('google-chrome', 'chromium', 'chromium-browser', 'msedge', 'chrome'):
        p = shutil.which(name)
        if p:
            tries.append(dict(executable_path=p))
    err = ''
    for kw in tries:
        try:
            return pw.chromium.launch(args=args, **kw)
        except Exception as e:
            err = str(e)[:200]
    sys.exit('Browser tidak bisa dijalankan. Pasang Microsoft Edge/Chrome, atau: python -m playwright install chromium\n' + err)


def open_page(pw, proj):
    b = browser(pw)
    page = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
    page.goto((Path(proj).resolve() / 'index.html').as_uri())
    page.wait_for_function('document.fonts && document.fonts.status === "loaded"', timeout=30000)
    page.wait_for_timeout(400)
    return b, page


def seek(page, t):
    page.evaluate(f'window.dispatchEvent(new CustomEvent("hf-seek", {{detail: {{time: {t:.5f}}}}}))')


def info(proj):
    return json.loads((Path(proj) / 'proyek.json').read_text())


def render_part(pw, proj, k, sec, fps):
    dur = info(proj)['durasi']
    nfr = math.ceil(dur * fps)
    f0, f1 = k * sec * fps, min(nfr, (k + 1) * sec * fps)
    if f0 >= nfr:
        return False
    parts = Path(proj) / 'potongan'
    parts.mkdir(exist_ok=True)
    final = parts / f'p{k:03d}.mp4'
    if final.exists():
        return True
    tmp = parts / f'tmp-p{k:03d}.mp4'
    b, page = open_page(pw, proj)
    enc = subprocess.Popen([ffmpeg_exe(), '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(fps), str(tmp)],
                           stdin=subprocess.PIPE)
    for f in range(f0, f1):
        seek(page, f / fps)
        enc.stdin.write(page.screenshot(type='jpeg', quality=92))
    enc.stdin.close()
    ok = enc.wait() == 0
    b.close()
    if not ok:
        sys.exit(f'ffmpeg gagal di potongan {k}')
    tmp.rename(final)
    print(f'potongan {k} selesai: frame {f0}-{f1 - 1}')
    return True


def gabung(proj, out, fps, wa=False):
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    parts = sorted((Path(proj) / 'potongan').glob('p*.mp4'))
    dur = info(proj)['durasi']
    lst = Path(proj) / 'potongan' / 'daftar.txt'
    lst.write_text(''.join(f"file '{p.name}'\n" for p in parts))
    tmp = Path(proj) / 'tmp-visual.mp4'
    subprocess.run([ffmpeg_exe(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(tmp)], check=True)
    cands = [Path(proj) / 'assets' / n for n in ('audio.m4a', 'audio.wav', 'audio.mp3')]
    audio = next((c for c in cands if c.exists()), cands[0])
    tout = Path(out).with_name('tmp-' + Path(out).name)
    cmd = [ffmpeg_exe(), '-v', 'error', '-y', '-i', str(tmp)]
    if audio.exists():
        cmd += ['-i', str(audio), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    else:
        cmd += ['-c:v', 'copy']
    subprocess.run(cmd + ['-movflags', '+faststart', str(tout)], check=True)
    tout.rename(out)
    tmp.unlink()
    print(f'selesai: {out}  ({len(parts)} potongan)')
    if wa:
        wout = Path(out).with_name(Path(out).stem + '-wa.mp4')
        twa = wout.with_name('tmp-' + wout.name)
        subprocess.run([ffmpeg_exe(), '-v', 'error', '-y', '-i', str(out), '-vf', 'scale=720:1280', '-c:v', 'libx264', '-preset', 'veryfast',
                        '-crf', '27', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(twa)], check=True)
        twa.rename(wout)
        print(f'versi ringan: {wout}')


def stills(pw, proj, times, sheet, labels=None):
    from PIL import Image, ImageDraw
    b, page = open_page(pw, proj)
    ims = []
    for t in times:
        seek(page, t)
        p = Path(proj) / f'still-{t:07.2f}.jpg'
        page.screenshot(path=str(p), type='jpeg', quality=90)
        ims.append(Image.open(p).convert('RGB').resize((300, 533)))
    b.close()
    cols = min(5, len(ims))
    rows = math.ceil(len(ims) / cols)
    W = cols * 316 + 16
    H = rows * 600 + 20
    c = Image.new('RGB', (W, H), '#0d0b09')
    d = ImageDraw.Draw(c)
    for i, (im, t) in enumerate(zip(ims, times)):
        x, y = 16 + (i % cols) * 316, 16 + (i // cols) * 600
        c.paste(im, (x, y))
        lab = f'{int(t // 60)}:{t % 60:04.1f}' + (f'  {labels[i]}' if labels and i < len(labels) else '')
        d.text((x, y + 540), lab, fill='#e6dccb')
    c.save(sheet, quality=88)
    print('storyboard:', sheet)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('proyek')
    ap.add_argument('--potong', type=int)
    ap.add_argument('--semua', action='store_true')
    ap.add_argument('--gabung')
    ap.add_argument('--still')
    ap.add_argument('--label')
    ap.add_argument('--lembar', default='storyboard.jpg')
    ap.add_argument('--detik-per-potong', type=int, default=10)
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--batas-waktu', type=float, default=240, help='0 = tanpa batas (laptop/GitHub)')
    ap.add_argument('--wa', action='store_true', help='buat juga versi ringan -wa (720x1280)')
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    if a.gabung:
        gabung(a.proyek, a.gabung, a.fps, a.wa)
        sys.exit()
    with sync_playwright() as pw:
        if a.still:
            stills(pw, a.proyek, [float(x) for x in a.still.split(',')], a.lembar, a.label.split('|') if a.label else None)
        elif a.potong is not None:
            render_part(pw, a.proyek, a.potong, a.detik_per_potong, a.fps)
        elif a.semua:
            t0, k = time.time(), 0
            while render_part(pw, a.proyek, k, a.detik_per_potong, a.fps):
                k += 1
                if a.batas_waktu and time.time() - t0 > a.batas_waktu:
                    print(f'BERHENTI sementara (batas waktu). Lanjutkan dengan perintah yang sama. Potongan berikutnya: {k}')
                    break
            else:
                print('SEMUA POTONGAN SELESAI. Jalankan --gabung.')
