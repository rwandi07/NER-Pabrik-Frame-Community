"""Merakit compositions/krayon.html dari krayon.tmpl + waktu narasi (video Bersalin Aman di Faskes, gaya krayon).

    python3 sisip_jeda.py   (sekali, setelah narasi.wav turun dari GitHub)
    python3 rakit.py && python3 buat_musik_krayon.py

Jadwal semua gerakan dihitung dari narasi.json, dipakai animasi (krayon.tmpl) dan efek suara
(buat_musik_krayon.py) lewat waktu.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import buat_caption as bc  # noqa: E402

LEBAR_BARIS = 28
TEKAN = {"wajib", "bidan", "dokter", "bersih", "dicatat", "dirujuk", "puskesmas", "rencanakan", "perdarahan",
         "ketuban", "janin", "segera", "selamat", "tepat"}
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
    S = {"P1": 0.0, "P2": W[1][0] - 0.4, "P3": W[2][0] - 0.4, "P4": W[3][0] - 0.4, "P5": W[4][0] - 0.4,
         "P6": W[5][0] - 0.4, "P7": W[6][0] - 0.4, "Z": T_END}
    S = {k: round(v, 3) for k, v in S.items()}
    T = {
        "p1kal": 0.9, "p1hati": saat(0, "selamat", -0.2),
        "p2pkm": S["P2"] + 0.3, "p2wajib": saat(1, "wajib", -0.2), "p2bidan": saat(1, "bidan", -0.25), "p2dokter": saat(1, "dokter", -0.25),
        "p3": [saat(2, "alat", -0.3), saat(2, "dicatat", -0.3), saat(2, "dirujuk", -0.3)],
        "p4label": saat(3, "kecamatan", -0.2), "p4jalan": S["P4"] + 0.3, "p4pkm": saat(3, "puskesmas", -0.3),
        "p5": [saat(4, "tempat", -0.2), saat(4, "pendamping", -0.2), saat(4, "kendaraan", -0.2), saat(4, "calon", -0.2)],
        "p6": [saat(5, "perdarahan", -0.25), saat(5, "ketuban", -0.25), saat(5, "gerakan", -0.25)], "p6segera": saat(5, "segera", -0.2),
        "p7": S["P7"] + 0.2, "p7kutip": W[6][0],
        "kartuLogo": T_END + 0.5, "sehat": T_END + 0.9, "foto": T_END + 1.5, "nama": T_END + 2.2,
        "jabatan": T_END + 2.7, "bintang": T_END + 3.3,
    }

    data = {"W": W, "CAP": cap, "T": T, "S": S, "T_END": T_END, "DUR": DUR, "TEKAN": sorted(TEKAN)}
    json.dump(data, open(os.path.join(HERE, "waktu.json"), "w"), ensure_ascii=False, indent=1)
    src = open(os.path.join(HERE, "krayon.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "compositions", "krayon.html"), "w", encoding="utf-8").write(
        src.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).replace("__DUR__", str(DUR)))
    idx = open(os.path.join(HERE, "index.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(
        idx.replace("__DUR__", str(DUR)).replace("__NARASI__", str(nar["durasi"])))
    print("durasi", DUR, "| T_END", T_END)
    for c in cap:
        print(" ", c["a"], c["b"], " / ".join(c["baris"]))


if __name__ == "__main__":
    main()
