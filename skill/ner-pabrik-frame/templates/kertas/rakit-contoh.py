"""Merakit compositions/kertas.html dari kertas.src.html + waktu narasi.

    python3 rakit.py

- Waktu tiap kalimat diambil dari narasi.json.
- Caption dibuat dengan mode frasa (tools/buat_caption.py): potongan kalimat yang berganti di jeda nyata.
- Waktu munculnya benda yang disebut di kalimat ("ban bekas", "kaleng", ...) diperkirakan dari posisi
  katanya di dalam kalimat.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import buat_caption as bc  # noqa: E402

PENUTUP = 8.4  # detik penutup setelah narasi: foto Kepala Puskesmas 4,6 + logo 3,8
LEBAR_BARIS = 28  # perkiraan huruf per baris caption (Fredoka 49 px, lebar maks 800 px)
TEKAN = {"dbd", "3m", "plus", "jentik", "seminggu", "sekali", "kuras", "tutup", "daur", "ulang", "larvasida", "kelambu", "fogging"}


def bungkus(teks, lebar=LEBAR_BARIS):
    if len(teks) <= lebar:
        return [teks]
    w = teks.split()
    pilihan = []
    for i in range(1, len(w)):  # dua baris seimbang
        a, b = " ".join(w[:i]), " ".join(w[i:])
        if len(a) <= lebar and len(b) <= lebar:
            pilihan.append((max(len(a), len(b)), [a, b]))
    if pilihan:
        return min(pilihan)[1]
    baris, cur = [], ""
    for w in teks.split():
        if cur and len(cur) + 1 + len(w) > lebar:
            baris.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        baris.append(cur)
    return baris


def main():
    narasi = json.load(open(os.path.join(HERE, "narasi.json"), encoding="utf-8"))
    kal = narasi["kalimat"]
    waktu = [[k["mulai"], k["selesai"]] for k in kal]
    gaps = bc.fine_gaps(os.path.join(HERE, "assets", "audio", "narasi.wav"))

    cap = []
    for k in kal:
        for g in bc.phrase_groups(k["teks"], k["mulai"], k["selesai"], gaps, 7, set()):
            teks = " ".join(w for w, _ in g)
            cap.append({"a": g[0][1][0], "b": g[-1][1][1], "baris": bungkus(teks)})
    # tampil sedikit lebih awal, tahan sampai frasa berikutnya
    for i, c in enumerate(cap):
        c["a"] = round(max(0.0, c["a"] - 0.08), 3)
        nxt = cap[i + 1]["a"] - 0.08 if i + 1 < len(cap) else c["b"] + 0.4
        c["b"] = round(min(nxt, c["b"] + 0.45) if nxt - c["b"] > 0.6 else nxt, 3)

    def saat(idx, kata):
        k = kal[idx]
        pos = k["teks"].lower().find(kata)
        return round(k["mulai"] + (k["selesai"] - k["mulai"]) * pos / len(k["teks"]) - 0.15, 3)

    def saat_cap(kata):  # posisi kata di dalam potongan caption (titik potongnya mengikuti jeda nyata)
        for c in cap:
            teks = " ".join(c["baris"]).lower()
            pos = teks.find(kata)
            if pos >= 0:
                return round(c["a"] + 0.08 + (c["b"] - c["a"]) * pos / len(teks) - 0.1, 3)
        raise SystemExit("kata tidak ditemukan di caption: " + kata)

    benda = [saat_cap(x) for x in ("ban bekas", "kaleng", "pot bunga", "tatakan", "bak mandi")]
    plus = [saat_cap("taburkan"), saat_cap("kelambu")]
    durasi = round(narasi["durasi"] + 0.35 + PENUTUP, 2)

    data = {"W": waktu, "CAP": cap, "BENDA": benda, "PLUS": plus, "DUR": durasi, "TEKAN": sorted(TEKAN)}
    W = waktu
    adegan = {"B": W[2][0] - 0.25, "C": W[3][0] - 0.2, "D": W[8][0] - 0.25, "E": W[11][0] - 0.25, "END": W[12][1] + 0.35}
    kartu_c = [W[i][0] - 0.1 for i in (4, 5, 6, 7)]
    adegan["SOBEK"] = adegan["END"] + 0.6
    adegan["LOGO"] = adegan["END"] + 4.6
    json.dump({**data, "ADEGAN": adegan, "KARTU_C": kartu_c, "NYAMUK": 3.4,
               "EMBER_TUMPAH": W[10][0] + 0.6},
              open(os.path.join(HERE, "waktu.json"), "w"), ensure_ascii=False, indent=1)
    src = open(os.path.join(HERE, "kertas.tmpl"), encoding="utf-8").read()
    out = src.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).replace("__DUR__", str(durasi))
    open(os.path.join(HERE, "compositions", "kertas.html"), "w", encoding="utf-8").write(out)
    idx = open(os.path.join(HERE, "index.tmpl"), encoding="utf-8").read().replace("__DUR__", str(durasi)).replace(
        "__NARASI__", str(narasi["durasi"]))
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(idx)
    print("durasi", durasi, "| caption", len(cap), "| benda", benda, "| plus", plus)
    for c in cap:
        print(" ", c["a"], c["b"], " / ".join(c["baris"]))


if __name__ == "__main__":
    main()
