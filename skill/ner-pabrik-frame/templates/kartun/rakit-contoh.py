"""Merakit compositions/kartun.html dari kartun.tmpl + waktu narasi (video 3, gaya kartun 2D datar).

    python3 sisip_jeda.py   (sekali, setelah narasi.wav turun dari GitHub)
    python3 rakit.py && python3 buat_musik_kartun.py

Jadwal semua gerakan dihitung dari narasi.json, dipakai animasi (kartun.tmpl) dan efek suara
(buat_musik_kartun.py) lewat waktu.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import buat_caption as bc  # noqa: E402

LEBAR_BARIS = 30
TEKAN = {"diare", "banjir", "kotor", "kuman", "dimasak", "mendidih", "tutup", "sabun", "mengalir", "oralit",
         "zinc", "puskesmas", "lemas", "cekung", "bersih", "keluarga", "cairan"}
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
    S = {"A": 0.0, "B": W[2][0] - 0.75, "C": W[3][0] - 0.75, "D": W[4][0] - 0.75, "E": W[5][0] - 0.75,
         "E2": W[6][0] - 0.3, "F": W[7][0] - 0.75, "Z": T_END}
    S = {k: round(v, 3) for k, v in S.items()}
    DUR = round(T_END + PENUTUP, 2)

    T = {
        # A: banjir
        "banjir": [0.3, 3.2], "kotor": saat(0, "mencemari", -0.2), "judulKeluar": W[1][0] - 0.15,
        "kuman": W[1][0] - 0.2, "awas": W[1][0] + 0.45, "reda": W[1][1] - 0.6,
        # B: jalur kuman
        "item": [saat(2, "air minum", -0.25), saat(2, "makanan", -0.25), saat(2, "tangan", -0.25)],
        "sakit": W[2][1] - 0.2,
        # C: masak air, tutup makanan
        "mendidih": saat(3, "mendidih", -0.2), "tutup": saat(3, "tutup", -0.3),
        # D: CTPS 5 waktu
        "baris": [saat(4, "sebelum makan"), saat(4, "sebelum menyiapkan"), saat(4, "sebelum menyusui"),
                  saat(4, "sesudah buang"), saat(4, "sesudah menceboki")],
        # E: oralit, zinc, tanda bahaya
        "oralit": saat(5, "oralit", -0.3), "zinc": saat(5, "zinc", -0.3), "pkm": W[6][0] + 0.1,
        "bahaya": [saat(6, "lemas", -0.2), saat(6, "mata cekung", -0.2), saat(6, "diare tidak", -0.2)],
        # F: keluarga
        "keluarga": S["F"] + 0.45, "perisai": saat(7, "melindungi", -0.25), "usir": saat(7, "dari diare", -0.35),
        # Z: penutup
        "kartuLogo": T_END + 0.5, "sehat": T_END + 0.9, "foto": T_END + 1.5, "nama": T_END + 2.2,
        "jabatan": T_END + 2.7, "bintang": T_END + 3.3,
    }
    T["kumanB"] = [T["item"][i] + 0.6 for i in range(3)]

    data = {"W": W, "CAP": cap, "T": T, "S": S, "T_END": T_END, "DUR": DUR, "TEKAN": sorted(TEKAN)}
    json.dump(data, open(os.path.join(HERE, "waktu.json"), "w"), ensure_ascii=False, indent=1)
    src = open(os.path.join(HERE, "kartun.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "compositions", "kartun.html"), "w", encoding="utf-8").write(
        src.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).replace("__DUR__", str(DUR)))
    idx = open(os.path.join(HERE, "index.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(
        idx.replace("__DUR__", str(DUR)).replace("__NARASI__", str(nar["durasi"])))
    print("durasi", DUR, "| adegan", S)
    for c in cap:
        print(" ", c["a"], c["b"], " / ".join(c["baris"]))


if __name__ == "__main__":
    main()
