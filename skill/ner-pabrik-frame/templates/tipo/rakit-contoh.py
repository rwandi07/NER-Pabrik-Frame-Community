"""Merakit compositions/tipo.html dari tipo.tmpl + waktu narasi (video 4, gaya teks bergerak + ikon).

    python3 sisip_jeda.py   (sekali, setelah narasi.wav turun dari GitHub)
    python3 rakit.py && python3 buat_musik_tipo.py

Jadwal semua gerakan dihitung dari narasi.json, dipakai animasi (tipo.tmpl) dan efek suara
(buat_musik_tipo.py) lewat waktu.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import buat_caption as bc  # noqa: E402

LEBAR_BARIS = 30
TEKAN = {"sepele", "sakit", "baju", "basah", "kedinginan", "cuci", "tangan", "sabun", "genangan", "minum", "tidur",
         "periksa", "fit", "ubah"}
PENUTUP = 9.5  # logo + "Sehat di Musim Hujan" + foto Kepala Puskesmas + nama


def bungkus(teks, lebar=LEBAR_BARIS):
    if len(teks) <= lebar:
        return [teks]
    w = teks.split()
    pil = [(max(len(" ".join(w[:i])), len(" ".join(w[i:]))), [" ".join(w[:i]), " ".join(w[i:])])
           for i in range(1, len(w)) if len(" ".join(w[:i])) <= lebar and len(" ".join(w[i:])) <= lebar]
    if pil:
        return min(pil)[1]
    baris, cur = [], ""
    for x in w:
        if cur and len(cur) + 1 + len(x) > lebar:
            baris.append(cur); cur = x
        else:
            cur = (cur + " " + x).strip()
    return baris + ([cur] if cur else [])


def main():
    nar = json.load(open(os.path.join(HERE, "narasi.json"), encoding="utf-8"))
    kal = nar["kalimat"]
    W = [[k["mulai"], k["selesai"]] for k in kal]
    gaps = bc.fine_gaps(os.path.join(HERE, "assets", "audio", "narasi.wav"))
    cap = []
    for k in kal:
        for g in bc.phrase_groups(k["teks"], k["mulai"], k["selesai"], gaps, 7, set()):
            cap.append({"a": g[0][1][0], "b": g[-1][1][1], "baris": bungkus(" ".join(w for w, _ in g))})
    for i, c in enumerate(cap):
        c["a"] = round(max(0.0, c["a"] - 0.08), 3)
        nxt = cap[i + 1]["a"] - 0.08 if i + 1 < len(cap) else c["b"] + 0.4
        c["b"] = round(min(nxt, c["b"] + 0.45) if nxt - c["b"] > 0.6 else nxt, 3)

    def saat(i, kata, geser=-0.15):
        t = kal[i]["teks"].lower(); p = t.find(kata)
        if p < 0:
            raise SystemExit("kata tidak ada: %s" % kata)
        return round(W[i][0] + (W[i][1] - W[i][0]) * p / len(t) + geser, 3)

    T_END = round(W[-1][1] + 0.35, 3)
    DUR = round(T_END + PENUTUP, 2)
    naik = [None] + [round(W[i][0] - 1.5, 3) for i in range(1, 6)]
    akhir = round(W[6][0] - 1.5, 3)
    turun = [None] + [naik[i + 1] if i < 5 else akhir for i in range(1, 6)]
    T = {
        # pembuka
        "jatuh": W[0][0] + 0.2, "kata": [saat(0, "sering"), saat(0, "dianggap"), saat(0, "biasa")],
        "cap": saat(0, "padahal", -0.1), "judulKeluar": round(W[0][1] + 0.3, 3),
        # lima poin
        "naik": naik, "turun": turun,
        "baris1": [None] + [round(W[i][0] - 0.25, 3) for i in range(1, 6)],
        "baris2": [None] + [round(W[i][0] + 0.35, 3) for i in range(1, 6)],
        # penutup kalimat: kartu berbalik jadi centang
        "akhir": akhir, "cek": [round(W[6][0] + 0.1 + j * 0.16, 3) for j in range(5)],
        "ubah": saat(6, "ubah", -0.1), "fit": saat(6, "tetap fit", -0.2),
        # penutup gabungan
        "Z": T_END, "kartuLogo": T_END + 0.5, "sehat": T_END + 0.9, "foto": T_END + 1.5, "nama": T_END + 2.2,
        "jabatan": T_END + 2.7, "bintang": T_END + 3.3,
    }

    data = {"W": W, "CAP": cap, "T": T, "T_END": T_END, "DUR": DUR, "TEKAN": sorted(TEKAN)}
    json.dump(data, open(os.path.join(HERE, "waktu.json"), "w"), ensure_ascii=False, indent=1)
    src = open(os.path.join(HERE, "tipo.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "compositions", "tipo.html"), "w", encoding="utf-8").write(
        src.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).replace("__DUR__", str(DUR)))
    idx = open(os.path.join(HERE, "index.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(
        idx.replace("__DUR__", str(DUR)).replace("__NARASI__", str(nar["durasi"])))
    print("durasi", DUR, "| T_END", T_END)
    for c in cap:
        print(" ", c["a"], c["b"], " / ".join(c["baris"]))


if __name__ == "__main__":
    main()
