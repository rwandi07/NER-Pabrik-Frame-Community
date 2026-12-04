"""Musik + efek untuk video Stop Perundungan gaya komik (dibuat dengan kode, bebas hak cipta).

    python3 buat_musik_komik.py   (setelah rakit.py, membaca waktu.json)

Petikan ceria yang turun volumenya saat narator bicara, dentum kata,
bunyi letup saat benda muncul, denting centang, desir pergantian adegan, dan arpeggio penutup.
"""
import json, os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "waktu.json")))
SR = 44100; DUR = D["DUR"]; n = int(SR * DUR); t = np.arange(n) / SR
rng = np.random.default_rng(21)
L = np.zeros(n); R = np.zeros(n)


def lp(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def add(sig, start, pan=0.5, gain=1.0):
    i = int(start * SR)
    if i >= n:
        return
    m = min(len(sig), n - i)
    L[i:i + m] += sig[:m] * gain * (1 - pan) * 1.2; R[i:i + m] += sig[:m] * gain * pan * 1.2


def pluck(f, dur=0.7, bright=1.0):
    m = int(dur * SR); tt = np.arange(m) / SR; s = np.zeros(m)
    for h, a in [(1, 1.0), (2, 0.45 * bright), (3, 0.22 * bright), (4, 0.1 * bright)]:
        s += a * np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (5 + 3 * h))
    return s * np.clip(tt / 0.004, 0, 1)


# musik: G - Em - C - D, 104 bpm
beat = 60 / 104
chords = [[196.0, 246.94, 293.66], [164.81, 196.0, 246.94], [130.81, 164.81, 196.0], [146.83, 185.0, 220.0]]
pola = [0, 2, 1, 2, 0, 2, 1, 2]
mL = np.zeros(n); mR = np.zeros(n)
b = 0; tb = 0.3
while tb < DUR - 0.6:
    bar = int(b // 8) % 4; ch = chords[bar]; st = b % 8
    sig = pluck(ch[pola[st]] * 2, 0.6) * 0.15; i = int(tb * SR); m = min(len(sig), n - i)
    pan = 0.4 if st % 2 == 0 else 0.6
    mL[i:i + m] += sig[:m] * (1 - pan) * 2; mR[i:i + m] += sig[:m] * pan * 2
    if st in (0, 4):
        sb = pluck(ch[0] / 2, 0.9, 0.3) * 0.26; m2 = min(len(sb), n - i); mL[i:i + m2] += sb[:m2]; mR[i:i + m2] += sb[:m2]
    for half in (0, 0.5):
        j = int((tb + half * beat) * SR); mm = int(0.05 * SR)
        if j + mm < n:
            sh = rng.normal(0, 1, mm) * np.exp(-np.arange(mm) / (0.01 * SR)) * (0.03 if half else 0.045)
            sh = sh - lp(sh, 0.3); mL[j:j + mm] += sh; mR[j:j + mm] += sh
    b += 1; tb += beat / 2
env = np.clip(t / 0.8, 0, 1) * np.clip((DUR - t) / 1.0, 0, 1)
duck = np.ones(n)
for a, e in D["W"]:
    duck[int(max(0, a - 0.08) * SR):int(min(DUR, e + 0.15) * SR)] = 0.42
k = int(0.12 * SR); duck = np.convolve(duck, np.ones(k) / k, mode="same")
L += mL * env * duck; R += mR * env * duck


def boing(start, f0=260, pan=0.5, g=0.22):
    m = int(0.35 * SR); tt = np.arange(m) / SR
    f = f0 * (1 + 0.9 * np.exp(-tt * 14)) * (1 + 0.04 * np.sin(2 * np.pi * 18 * tt))
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * np.clip(tt / 0.005, 0, 1) * g, start, pan)


def letup(start, f=900, pan=0.5, g=0.16):
    m = int(0.09 * SR); tt = np.arange(m) / SR
    add(np.sin(2 * np.pi * f * (1 - 0.5 * tt / 0.09) * tt) * np.exp(-tt * 45) * g, start, pan)


def ding(start, g=0.16):
    for j, f in enumerate([1318.5, 1975.5]):
        add(pluck(f, 0.8, 0.3) * g, start + j * 0.07, 0.5)


def desir(start, g=0.12):
    m = int(0.5 * SR); tt = np.arange(m) / SR; s = rng.normal(0, 1, m)
    s = lp(s, 0.25) - lp(s, 0.03); add(s * np.sin(np.pi * tt / 0.5) ** 2 * g, start, 0.5)


T = D["T"]; S = D["S"]


def dentum(start, f=170, g=0.5):
    m = int(0.25 * SR); tt = np.arange(m) / SR
    s = np.sin(2 * np.pi * f * (1 - 0.4 * tt / 0.25) * tt) * np.exp(-tt * 16) + rng.normal(0, 1, m) * np.exp(-tt * 60) * 0.35
    add(s * g, start, 0.5)


def ledak(start, g=0.9):
    m = int(1.2 * SR); tt = np.arange(m) / SR
    boom = np.sin(2 * np.pi * np.cumsum(45 + 120 * np.exp(-tt * 18)) / SR) * np.exp(-tt * 4)
    nz = rng.normal(0, 1, m); crash = (nz - lp(nz, 0.1)) * np.exp(-tt * 3.5) * 0.35
    add((boom + crash) * g, start, 0.5)


for k in ["P2", "P3", "P4", "P5", "P6", "P7", "P8", "Z"]:
    desir(S[k], 0.14)
letup(T["p1b"], 700); letup(T["p1balon"], 520)
for i in range(3):
    letup(T["p1b"] + 0.5 + i * 0.18, 800 + i * 140, 0.3 + i * 0.2, 0.14)
letup(T["p1c"], 600)
for i, f in enumerate([330, 311, 294]):
    add(pluck(f, 1.0, 0.2) * 0.14, T["p1c"] + 0.3 + i * 0.3, 0.5)
desir(T["p1cap"] - 0.15, 0.12); ledak(T["p1cap"], 0.55)
letup(T["p2judul"], 700)
for a in T["p2"]:
    letup(a, 640)
dentum(T["p2"][0] + 0.35, 150, 0.45)
for i in range(3):
    letup(T["p2"][3] + 0.3 + i * 0.35, 1100, 0.6, 0.1)
for i, f in enumerate([262, 247, 220, 196]):
    add(pluck(f, 1.4, 0.15) * 0.16, S["P3"] + 0.5 + i * 0.9, 0.5)
letup(T["p3kotak"], 600); letup(T["p3kotak2"], 600)
letup(T["p4atas"], 700); dentum(T["p4bukan"] + 0.1, 160, 0.5); ding(T["p4bukan"] + 0.2, 0.1)
for a in T["p4"]:
    letup(a, 760)
for a in T["p5"]:
    letup(a, 700)
dentum(T["p5lapor"] + 0.1, 150, 0.5)
letup(T["p6"], 620); letup(T["p6"] + 0.35, 760); dentum(T["p6dengar"] + 0.1, 160, 0.5); ding(T["p6dengar"] + 0.3, 0.08); letup(T["p6sepele"], 700)
dentum(T["p7sapa"] + 0.1, 150, 0.55); letup(T["p7telp"], 760); letup(T["p7wa"], 860); ding(T["p7layar"] + 0.1, 0.08)
for i in range(5):
    letup(T["p8"] + i * 0.08 + 0.3, 600 + i * 100, 0.2 + i * 0.15, 0.1)
letup(T["p8pita"], 700); desir(T["p8stop"] - 0.15, 0.16); ledak(T["p8stop"], 0.9)
for j, f in enumerate([523, 659, 784]):
    add(pluck(f, 1.0, 0.8) * 0.12, T["p8stop"] + 0.2 + j * 0.08, 0.5)
letup(T["kartuLogo"], 700)
for j, f in enumerate([392.0, 493.88, 587.33, 783.99]):
    add(pluck(f, 0.9, 0.6) * 0.2, T["sehat"] + j * 0.12, 0.5)
letup(T["foto"], 820)

mx = max(np.abs(L).max(), np.abs(R).max()); L /= mx / 0.8; R /= mx / 0.8
stx = (np.stack([L, R], 1) * 32767).astype(np.int16)
w = wave.open(sys.argv[2] if len(sys.argv) > 2 else "musik.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(stx.tobytes()); w.close()
print("musik.wav", DUR, "detik")
