"""Waktu narasi dari rekaman Google AI Studio (atau rekaman lain) + naskah, lalu sisipkan jeda horor/dramatis.

Pakai:
  python timing.py suara.wav naskah.txt keluar/ [--jeda s3.2=0.8,s6.1=1.0] [--antar-kalimat 0.7] [--maks-jeda 0.62] [--awal 0.6]
naskah.txt : satu kalimat per baris, PERSIS seperti yang dibacakan (baris kosong diabaikan).
Hasil di keluar/ :
  narasi-siap.wav  rekaman yang sudah diberi jeda (24 kHz mono)
  timing.json      {"durasi", "caps": [[mulai, selesai, teks]...], "jangkar": {"s<i>.<k>": detik, "s<i>.end": detik}}
                   s<i> = kalimat ke-i (mulai 0), <k> = klausa ke-k di kalimat itu (dipisah koma/titik).
Cara kerja: rekaman dipotong di jeda sunyi (>= 0,28 dtk); potongan dipasangkan dengan klausa naskah berurutan.
Periksa hasilnya: bila jumlah potongan jauh berbeda dari jumlah klausa, waktu caption bisa meleset sedikit.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

RATE = 24000


def ff():
    f = shutil.which('ffmpeg')
    if f:
        return f
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def load(path):
    subprocess.run([ff(), '-v', 'error', '-y', '-i', str(path), '-ac', '1', '-ar', str(RATE), '/tmp/_suara24.wav'], check=True)
    _, x = wavfile.read('/tmp/_suara24.wav')
    return x.astype(float) / 32768


def units(x, thr=-45, min_gap=.28):
    b = RATE // 50
    n = len(x) // b
    r = 20 * np.log10(np.sqrt((x[:n * b].reshape(n, b) ** 2).mean(1)) + 1e-9)
    thr = max(thr, np.percentile(r, 95) - 38)
    segs, s, quiet = [], None, 0
    for i, a in enumerate(r > thr):
        if a:
            s = i if s is None else s
            quiet = 0
        elif s is not None:
            quiet += 1
            if quiet * .02 >= min_gap:
                segs.append([s * .02, (i - quiet + 1) * .02])
                s, quiet = None, 0
    if s is not None:
        segs.append([s * .02, n * .02])
    return [(max(0, a - .04), min(len(x) / RATE, b2 + .08)) for a, b2 in segs if b2 - a > .08]


def clauses(text):
    return [p.strip() for p in re.split(r'(?<=[.,?!…])\s+', text) if p.strip()]


def align(us, cls):
    """Pasangkan klausa (berurutan) dengan potongan ucapan."""
    if len(us) == len(cls):
        return [(a, b) for a, b in us]
    a0, a1 = us[0][0], us[-1][1]
    w = np.array([max(len(c), 3) for c in cls], float)
    targets = a0 + np.cumsum(w)[:-1] / w.sum() * (a1 - a0)
    gaps = [(u1[1], u2[0]) for u1, u2 in zip(us, us[1:])]
    need = len(cls) - 1
    if len(gaps) >= need:
        chosen, last = [], -1
        for j, tg in enumerate(targets):
            lo, hi = last + 1, len(gaps) - (need - j)
            k = min(range(lo, hi + 1), key=lambda q: abs((gaps[q][0] + gaps[q][1]) / 2 - tg))
            chosen.append(k)
            last = k
        bounds = [a0] + [v for k in chosen for v in gaps[k]] + [a1]
        return [(bounds[2 * i], bounds[2 * i + 1]) for i in range(len(cls))]
    edges = np.concatenate([[a0], targets, [a1]])
    return [(edges[i], edges[i + 1]) for i in range(len(cls))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('suara')
    ap.add_argument('naskah')
    ap.add_argument('keluar')
    ap.add_argument('--jeda', default='', help='hening tambahan sebelum klausa, mis. s3.2=0.8,s6.1=1.0')
    ap.add_argument('--antar-kalimat', type=float, default=.7)
    ap.add_argument('--maks-jeda', type=float, default=.62, help='jeda alami antar-klausa dibatasi segini')
    ap.add_argument('--awal', type=float, default=.6, help='hening di awal video (detik)')
    a = ap.parse_args()
    x = load(a.suara)
    lines = [l.strip() for l in Path(a.naskah).read_text(encoding='utf-8').splitlines() if l.strip()]
    cls = [(i, k, c) for i, l in enumerate(lines) for k, c in enumerate(clauses(l))]
    us = units(x)
    print(f'{len(us)} potongan ucapan, {len(cls)} klausa')
    spans = align(us, [c for _, _, c in cls])
    extra = {}
    for item in filter(None, a.jeda.split(',')):
        k, v = item.split('=')
        extra[k.strip()] = float(v)
    out, caps, anchor, clock = [], [], {}, a.awal
    prev = None
    for (i, k, c), (s0, s1) in zip(cls, spans):
        if prev is not None:
            if prev[0] != i:
                anchor[f's{prev[0]}.end'] = round(clock, 3)
                gap = a.antar_kalimat
            else:
                gap = min(max(s0 - prev[1], .25), a.maks_jeda)
            clock += gap + extra.get(f's{i}.{k}', 0)
        seg = x[round(s0 * RATE):round(s1 * RATE)].copy()
        r = np.linspace(0, 1, round(.008 * RATE))
        if len(seg) > 2 * len(r):
            seg[:len(r)] *= r
            seg[-len(r):] *= r[::-1]
        out.append((clock, seg))
        anchor[f's{i}.{k}'] = round(clock, 3)
        caps.append([round(clock, 3), round(clock + len(seg) / RATE + .15, 3), c])
        clock += len(seg) / RATE
        prev = (i, s1)
    anchor[f's{prev[0]}.end'] = round(clock, 3)
    for j in range(len(caps) - 1):
        caps[j][1] = min(caps[j][1], caps[j + 1][0])
    # klausa panjang dipecah dua supaya caption <= 2 baris
    final = []
    for s, e, t in caps:
        w = t.split()
        if len(w) > 8:
            h = (len(w) + 1) // 2
            m = s + (e - s) * len(' '.join(w[:h])) / len(t)
            final += [[s, round(m, 3), ' '.join(w[:h])], [round(m, 3), e, ' '.join(w[h:])]]
        else:
            final.append([s, e, t])
    dur = round(clock + .2, 3)
    y = np.zeros(round(dur * RATE))
    for at, seg in out:
        p = round(at * RATE)
        y[p:p + len(seg)] += seg[:max(0, len(y) - p)]
    o = Path(a.keluar)
    o.mkdir(parents=True, exist_ok=True)
    wavfile.write(o / 'narasi-siap.wav', RATE, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    (o / 'timing.json').write_text(json.dumps(dict(durasi=dur, caps=final, jangkar=anchor), ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'narasi siap: {dur} detik, {len(final)} caption -> {o}')
    for s, e, t in final:
        print(f'  {s:6.2f}-{e:6.2f}  {t}')


if __name__ == '__main__':
    main()
