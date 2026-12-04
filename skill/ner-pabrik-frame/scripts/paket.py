"""Buat PAKET RENDER (satu zip) dari folder proyek, untuk dirender di laptop/PC atau GitHub.

Pakai: python paket.py proyek/ <nama-video> keluar/
Hasil: keluar/<nama-video>-paket-render.zip berisi proyek/, render.py, PASANG.bat, RENDER.bat, render.sh, BACA-DULU.txt, nama.txt
"""
import re, shutil, sys, zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent

proj, nama, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
nama = re.sub(r'[^A-Za-z0-9._-]+', '-', nama).strip('-') or 'video'
out.mkdir(parents=True, exist_ok=True)
z = out / f'{nama}-paket-render.zip'
tmp = z.with_name('tmp-' + z.name)
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as f:
    for p in proj.rglob('*'):
        rel = p.relative_to(proj)
        if p.is_file() and rel.parts[0] not in ('potongan', 'qa') and not p.name.startswith(('still-', 'tmp-')) and p.suffix != '.mp4':
            f.write(p, Path(nama) / 'proyek' / rel)
    f.write(SKILL / 'scripts' / 'render.py', Path(nama) / 'render.py')
    for n in ('PASANG.bat', 'RENDER.bat', 'render.sh', 'BACA-DULU.txt'):
        f.write(SKILL / 'render-lokal' / n, Path(nama) / n)
    f.writestr(str(Path(nama) / 'nama.txt'), nama + '\r\n')
tmp.rename(z)
print(f'paket render: {z} ({z.stat().st_size / 1e6:.1f} MB)')
