"""Merakit compositions/papan.html dari papan.tmpl + waktu narasi (video 2, gaya papan tulis).

    python3 rakit.py && python3 buat_musik_papan.py

Semua jadwal gambar (kapan spidol menggambar apa) dihitung di sini dari narasi.json, lalu dipakai
oleh animasi (papan.tmpl) dan oleh suara spidol (buat_musik_papan.py) lewat waktu.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import buat_caption as bc  # noqa: E402

LEBAR_BARIS = 28
TEKAN = {"ispa", "batuk", "pilek", "demam", "tenggorokan", "sesak", "cepat", "puskesmas", "masker", "lengan",
         "jendela", "sabun", "tidur", "bergizi", "lembap", "rentan"}
PENUTUP = 9.5  # satu layar penutup: logo + foto Kepala Puskesmas + nama + slogan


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

    T = {}
    def jadwal(nama, a, dur):
        T[nama] = [round(a, 3), round(a + dur, 3)]

    # ---- adegan & hapusan ----
    hapus = {"B": W[2][0] - 0.55, "C": W[3][0] - 0.5, "D": W[6][0] - 0.5, "E": W[11][0] - 0.5}
    T_END = W[-1][1] + 0.35
    hapus["F"] = T_END
    mulai = {k: v + 0.45 for k, v in hapus.items()}
    DUR = round(T_END + PENUTUP, 2)

    # ---- A: cuaca ----
    jadwal("stabilo", 0.45, 0.3)
    jadwal("awan", 0.2, 0.7); jadwal("hujan", 0.9, 0.4); jadwal("angin", 1.3, 0.4)
    t = saat(0, "suhu turun"); jadwal("termo", t - 0.2, 0.5); jadwal("raksa", t + 0.3, 0.6)
    jadwal("panahT", t + 0.45, 0.3); jadwal("tTurun", t + 0.6, 0.5)
    t = saat(0, "lembap"); jadwal("tLembap", t, 0.45)
    t = W[1][0] - 0.1; jadwal("kepala", t, 0.35); jadwal("badan", t + 0.35, 0.35); jadwal("wajah", t + 0.7, 0.15)
    jadwal("bersin", t + 0.95, 0.5); jadwal("tHachi", t + 0.95, 0.25)
    t = saat(1, "rentan", -0.6); jadwal("tKet1", t, 0.35); jadwal("tKet2", t + 0.35, 0.3)
    jadwal("panahK", t + 0.6, 0.25); jadwal("lingkar", t + 0.65, 0.3)
    # ---- B: gejala ----
    b = mulai["B"]; jadwal("judulB", b, 0.6)
    for kata, nama in (("batuk", "gBatuk"), ("pilek", "gPilek"), ("tenggorokan", "gTeng"), ("demam", "gDemam")):
        s = saat(2, kata, -0.35 if nama != "gBatuk" else -0.25); jadwal(nama, max(s, b + 0.4), 0.6); jadwal(nama + "T", max(s, b + 0.4) + 0.35, 0.4)
    # ---- C: anak & lansia, BaNaNa, Puskesmas ----
    c = mulai["C"]; jadwal("judulC", c, 0.6)
    jadwal("anak", max(saat(3, "anak", -0.3), c + 0.4), 0.55)
    jadwal("lansia", saat(3, "lansia", -0.3), 0.55)
    jadwal("paru", saat(3, "napas cepat", -0.3), 0.7)
    jadwal("pisang", W[4][0] - 0.1, 0.5); jadwal("tBanana", W[4][0] + 0.1, 0.45)
    jadwal("l1", saat(4, "batuk", -0.1), 0.35); jadwal("l2", saat(4, "napas cepat", -0.1), 0.45); jadwal("l3", saat(4, "sesak", -0.1), 0.45)
    jadwal("pkm", W[5][0] - 0.1, 0.6); jadwal("panahP", W[5][0] + 0.2, 0.3); jadwal("tPkm", W[5][0] + 0.45, 0.4)
    # ---- D: lindungi keluarga ----
    d = mulai["D"]; jadwal("judulD", d, 0.6)
    poin = [W[7][0], W[8][0], W[9][0], W[10][0], saat(10, "cukup tidur", -0.2)]
    for i, tp in enumerate(poin):
        tp = max(tp - 0.1, d + 0.5); jadwal("ik%d" % i, tp, 0.5); jadwal("tx%d" % i, tp + 0.2, 0.5); jadwal("cek%d" % i, tp + 0.75, 0.2)
    # ---- E: keluarga sehat ----
    e = mulai["E"]; jadwal("judulE", e, 0.6)
    jadwal("keluarga", e + 0.3, 0.9); jadwal("payung", e + 1.1, 0.5); jadwal("hujanE", e + 1.6, 0.35)
    jadwal("hati", saat(11, "daya tahan", -0.2), 0.4); jadwal("matahariE", saat(11, "musim hujan", -0.3), 0.45)
    # ---- penutup ----
    f = mulai["F"]
    jadwal("kartuLogo", f, 0.4); jadwal("logoMuncul", f + 0.3, 0.3)
    jadwal("stabiloZ", f + 0.6, 0.3); jadwal("sehat", f + 0.7, 0.6)
    jadwal("bingkai", f + 1.4, 0.5); jadwal("foto", f + 1.8, 0.35)
    jadwal("nama", f + 2.3, 0.8); jadwal("jabatan", f + 3.1, 0.7)
    jadwal("bintang", f + 3.9, 0.6)

    data = {"W": W, "CAP": cap, "T": T, "HAPUS": hapus, "MULAI": mulai, "T_END": T_END, "DUR": DUR, "TEKAN": sorted(TEKAN)}
    json.dump(data, open(os.path.join(HERE, "waktu.json"), "w"), ensure_ascii=False, indent=1)
    src = open(os.path.join(HERE, "papan.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "compositions", "papan.html"), "w", encoding="utf-8").write(
        src.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).replace("__DUR__", str(DUR)))
    idx = open(os.path.join(HERE, "index.tmpl"), encoding="utf-8").read()
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(
        idx.replace("__DUR__", str(DUR)).replace("__NARASI__", str(nar["durasi"])))
    print("durasi", DUR, "| caption", len(cap))
    for c in cap:
        print(" ", c["a"], c["b"], " / ".join(c["baris"]))


if __name__ == "__main__":
    main()
