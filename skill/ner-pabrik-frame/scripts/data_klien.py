"""Data dasar untuk gaya klien/promosi (kertas, papan, kartun, tipo, komik, krayon) dari timing.json.

Pakai:  python data_klien.py kerja/timing.json naskah.txt kerja/data-dasar.json [--penutup 9.5]
Hasil:  {"W": [[mulai, selesai] per kalimat], "CAP": [{"a","b","baris":[..]}], "T_END", "DUR", "TEKAN": [],
         "KLIEN": {...}, "KATA": [[kalimat_ke, "kata", detik], ...]}
Lalu lengkapi kunci khusus gaya (T, S, dst.) mengikuti templates/<gaya>/rakit-contoh.py, mis. dengan fungsi saat():

    import json; D = json.load(open('kerja/data-dasar.json'))
    def saat(i, kata, geser=-0.15):   # detik saat 'kata' diucapkan di kalimat ke-i (0 = pertama)
        return next(t for k, w, t in D['KATA'] if k == i and w.lower().startswith(kata.lower())) + geser
"""
import argparse, json, re
from pathlib import Path


def bungkus(teks, lebar=28):
    if len(teks) <= lebar:
        return [teks]
    w = teks.split()
    pil = [(max(len(' '.join(w[:i])), len(' '.join(w[i:]))), [' '.join(w[:i]), ' '.join(w[i:])])
           for i in range(1, len(w)) if len(' '.join(w[:i])) <= lebar and len(' '.join(w[i:])) <= lebar]
    if pil:
        return min(pil)[1]
    baris, cur = [], ''
    for x in w:
        if cur and len(cur) + 1 + len(x) > lebar:
            baris.append(cur)
            cur = x
        else:
            cur = (cur + ' ' + x).strip()
    return baris + ([cur] if cur else [])


ap = argparse.ArgumentParser()
ap.add_argument('timing')
ap.add_argument('naskah')
ap.add_argument('keluar')
ap.add_argument('--penutup', type=float, default=9.5, help='lama penutup klien (logo, slogan, foto, nama) setelah narasi')
a = ap.parse_args()
tm = json.loads(Path(a.timing).read_text(encoding='utf-8'))
J = tm['jangkar']
lines = [l.strip() for l in Path(a.naskah).read_text(encoding='utf-8').splitlines() if l.strip()]
W = [[J[f's{i}.0'], J[f's{i}.end']] for i in range(len(lines))]
CAP = []
caps = tm['caps']
for j, (s, e, t) in enumerate(caps):
    s2 = max(0.0, s - .08)
    nxt = caps[j + 1][0] - .08 if j + 1 < len(caps) else e + .4
    e2 = min(nxt, e + .45) if nxt - e > .6 else nxt
    CAP.append({'a': round(s2, 3), 'b': round(e2, 3), 'baris': bungkus(t)})
KATA = []
for i, l in enumerate(lines):
    clauses = [p.strip() for p in re.split(r'(?<=[.,?!…])\s+', l) if p.strip()]
    for k, c in enumerate(clauses):
        a0 = J.get(f's{i}.{k}')
        a1 = J.get(f's{i}.{k + 1}', J.get(f's{i}.end'))
        if a0 is None:
            continue
        span = [s for s, e, t in caps if abs(s - a0) < .02]
        end = next((e for s, e, t in caps if abs(s - a0) < .02), a1)
        words = c.split()
        tot = sum(len(w) + 1 for w in words)
        pos = 0
        for w in words:
            KATA.append([i, re.sub(r'[^\w-]', '', w), round(a0 + (end - .15 - a0) * pos / tot, 3)])
            pos += len(w) + 1
T_END = round(W[-1][1] + .35, 3)
out = dict(W=W, CAP=CAP, T_END=T_END, DUR=round(T_END + a.penutup, 2), TEKAN=[],
           KLIEN=dict(instansi1='Nama Instansi', instansi2='Daerah', slogan='Slogan Kampanye', nama='Nama Pimpinan', jabatan='Jabatan'),
           KATA=KATA)
Path(a.keluar).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'data dasar: {a.keluar}  ({len(W)} kalimat, {len(CAP)} caption, DUR {out["DUR"]} dtk)')
