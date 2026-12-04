"""Merakit compositions/komik.html dari komik.tmpl + waktu narasi (video Stop Perundungan, gaya komik strip).

    python3 sisip_jeda.py   (sekali, setelah narasi.wav turun dari GitHub)
    python3 rakit.py && python3 buat_musik_komik.py

Jadwal semua gerakan dihitung dari narasi.json, dipakai animasi (komik.tmpl) dan efek suara
(buat_musik_komik.py) lewat waktu.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import buat_caption as bc  # noqa: E402

LEBAR_BARIS = 28
TEKAN = {"perundungan", "terluka", "bercanda", "terlihat", "salahmu", "keluarga", "guru", "teman", "tertawa",
         "menyebarkan", "temani", "laporkan", "dengarkan", "hotline", "berani", "stop", "menyendiri"}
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
    for c in cap:  # angka di layar, huruf di suara
        c["baris"] = bungkus(" ".join(c["baris"]).replace("U-P-T-D P-P-A", "UPTD PPA"))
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
    S = {"P1": 0.0, "P2": W[1][0] - 0.45, "P3": W[2][0] - 0.4, "P4": W[3][0] - 0.4, "P5": W[4][0] - 0.4,
         "P6": W[5][0] - 0.4, "P7": W[6][0] - 0.4, "P8": W[7][0] - 0.4, "Z": T_END}
    S = {k: round(v, 3) for k, v in S.items()}
    T = {
        "p1b": 0.55, "p1balon": 1.2, "p1c": saat(0, "tapi kalau", -0.2), "p1cap": saat(0, "itu perundungan", -0.15),
        "p2judul": S["P2"] + 0.35,
        "p2": [saat(1, "pukulan", -0.3), saat(1, "ejekan", -0.3), saat(1, "dikucilkan", -0.3), saat(1, "hinaan", -0.3)],
        "p3kotak": W[2][0], "p3hati": saat(2, "tidak selalu", -0.1), "p3kotak2": saat(2, "korban", -0.2),
        "p4atas": S["P4"] + 0.3, "p4bukan": saat(3, "bukan salahmu", -0.2),
        "p4": [saat(3, "keluarga", -0.25), saat(3, "guru", -0.25), saat(3, "teman", -0.25)],
        "p5": [saat(4, "jangan ikut tertawa", -0.3), saat(4, "jangan ikut menyebarkan", -0.3), saat(4, "temani", -0.3)],
        "p5lapor": saat(4, "laporkan", -0.2),
        "p6": S["P6"] + 0.3, "p6dengar": saat(5, "dengarkan", -0.2), "p6sepele": saat(5, "jangan disepelekan", -0.2),
        "p7sapa": saat(6, "hotline", -0.25), "p7telp": saat(6, "u-p-t-d", -0.25), "p7wa": saat(6, "nomornya", -0.45),
        "p7layar": saat(6, "nomornya", -0.2),
        "p8": S["P8"] + 0.25, "p8pita": W[7][0] + 0.1, "p8stop": saat(7, "stop", -0.15),
        "kartuLogo": T_END + 0.5, "sehat": T_END + 0.9, "foto": T_END + 1.5, "nama": T_END + 2.2,
        "jabatan": T_END + 2.7, "bintang": T_END + 3.3,
    }

    data = {"W": W, "CAP": cap, "T": T, "S": S, "T_END": T_END, "DUR": DUR, "TEKAN": sorted(TEKAN)}
    json.dump(data, open(os.path.join(HERE, "waktu.json"), "w"), ensure_ascii=False, indent=1)
    src = open(os.path.join(HERE, "komik.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "compositions", "komik.html"), "w", encoding="utf-8").write(
        src.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).replace("__DUR__", str(DUR)))
    idx = open(os.path.join(HERE, "index.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(
        idx.replace("__DUR__", str(DUR)).replace("__NARASI__", str(nar["durasi"])))
    print("durasi", DUR, "| T_END", T_END)
    for c in cap:
        print(" ", c["a"], c["b"], " / ".join(c["baris"]))


if __name__ == "__main__":
    main()
