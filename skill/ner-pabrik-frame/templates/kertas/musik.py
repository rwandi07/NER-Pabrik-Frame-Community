"""Musik latar + efek suara untuk video gaya kertas (dibuat dengan kode, bebas hak cipta).

    python3 buat_musik_kertas.py   (setelah rakit.py, membaca waktu.json)

Musik: petikan ceria (marimba/ukulele) 100 bpm, bas lembut, shaker. Volume turun saat narator bicara.
Efek: hujan, tetes, kertas ditempel, dengung nyamuk, desis fogging, air tumpah, pita penutup.
"""
import json, os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "waktu.json")))
SR = 44100
DUR = D["DUR"]
n = int(SR * DUR)
t = np.arange(n) / SR
rng = np.random.default_rng(11)
L = np.zeros(n); R = np.zeros(n)


def lp(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def add(sig, start, pan=0.5, gain=1.0):
    i = int(start * SR)
    if i >= n or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]; i = 0
    m = min(len(sig), n - i)
    L[i:i + m] += sig[:m] * gain * (1 - pan) * 1.2
    R[i:i + m] += sig[:m] * gain * pan * 1.2


def pluck(freq, dur=0.7, bright=1.0):
    m = int(dur * SR); tt = np.arange(m) / SR
    s = np.zeros(m)
    for h, a in [(1, 1.0), (2, 0.45 * bright), (3, 0.22 * bright), (4, 0.12 * bright)]:
        s += a * np.sin(2 * np.pi * freq * h * tt) * np.exp(-tt * (5 + 3 * h))
    att = np.clip(tt / 0.004, 0, 1)
    return s * att


# ---------------- musik ----------------
musik_L = np.zeros(n); musik_R = np.zeros(n)
bpm = 100; beat = 60 / bpm
# progresi F - C - Dm - Bb (nyaman, ceria)
chords = [[174.61, 220.0, 261.63], [130.81, 164.81, 196.0], [146.83, 174.61, 220.0], [116.54, 146.83, 174.61]]
melodi_pola = [0, 2, 1, 2, 0, 2, 1, 2]
start_musik = 1.6
b = 0
tb = start_musik
while tb < DUR - 0.6:
    bar = int(b // 8) % 4
    ch = chords[bar]
    step = b % 8
    note = ch[melodi_pola[step]] * 2
    sig = pluck(note, 0.6, 1.0) * 0.16
    i = int(tb * SR); m = min(len(sig), n - i)
    pan = 0.4 if step % 2 == 0 else 0.6
    musik_L[i:i + m] += sig[:m] * (1 - pan) * 2; musik_R[i:i + m] += sig[:m] * pan * 2
    if step in (0, 4):  # bas
        sb = pluck(ch[0] / 2, 0.9, 0.3) * 0.28
        m2 = min(len(sb), n - i); musik_L[i:i + m2] += sb[:m2]; musik_R[i:i + m2] += sb[:m2]
    if step in (3, 7) and bar in (1, 3):  # hiasan glockenspiel
        sg = pluck(ch[2] * 4, 0.5, 0.2) * 0.05
        m3 = min(len(sg), n - i); musik_L[i:i + m3] += sg[:m3] * 0.6; musik_R[i:i + m3] += sg[:m3]
    # shaker tiap setengah ketukan
    for half in (0, 0.5):
        j = int((tb + half * beat) * SR); mm = int(0.06 * SR)
        if j + mm < n:
            sh = rng.normal(0, 1, mm) * np.exp(-np.arange(mm) / (0.012 * SR)) * (0.035 if half else 0.05)
            sh = sh - lp(sh, 0.3)
            musik_L[j:j + mm] += sh; musik_R[j:j + mm] += sh
    b += 1
    tb += beat / 2
# masuk pelan & keluar pelan
env = np.clip((t - start_musik) / 1.2, 0, 1) * np.clip((DUR - t) / 1.0, 0, 1)
# ducking saat narator bicara
duck = np.ones(n)
for a, e in D["W"]:
    duck[int(max(0, a - 0.08) * SR):int(min(DUR, e + 0.15) * SR)] = 0.42
k = int(0.12 * SR); duck = np.convolve(duck, np.ones(k) / k, mode="same")
musik_L *= env * duck; musik_R *= env * duck
L += musik_L; R += musik_R

# ---------------- efek ----------------
noise = rng.normal(0, 1, int(2.2 * SR))
rain = lp(noise, 0.35) - lp(noise, 0.02)
tt = np.arange(len(rain)) / SR
rain *= np.clip(1 - (tt - 1.2) / 0.8, 0, 1) * np.clip(tt / 0.08, 0, 1) * 0.2
add(rain, 0.0, 0.5, 1.0)
for s in [0.55, 0.95, 1.35, D["NYAMUK"]]:
    m = int(0.18 * SR); tt = np.arange(m) / SR; f = 1400 * np.exp(-tt * 22) + 380
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 28) * 0.3, s, 0.55)


def slap(g=0.5):
    m = int(0.12 * SR)
    return lp(rng.normal(0, 1, m), 0.5) * np.exp(-np.arange(m) / (0.025 * SR)) * g


def swoosh(g=0.35):
    m = int(0.45 * SR); tt = np.arange(m) / SR
    s = rng.normal(0, 1, m); s = lp(s, 0.25) - lp(s, 0.03)
    return s * np.sin(np.pi * tt / 0.45) ** 2 * g


for key in ("B", "C", "D", "E", "END"):
    a = D["ADEGAN"][key]
    add(swoosh(), a - 0.05, 0.6)
    add(slap(0.45), a + 0.4, 0.5)
for tt0 in D["BENDA"] + D["KARTU_C"]:
    add(slap(0.35), tt0, 0.5)
# dengung nyamuk (pelan, di bawah narasi)
i0 = D["NYAMUK"]; m = int(2.2 * SR); tt = np.arange(m) / SR
f = 610 + 25 * np.sin(2 * np.pi * 7 * tt) + 15 * np.sin(2 * np.pi * 2.3 * tt)
saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
add(lp(saw, 0.25) * 0.035 * np.clip(tt / 0.3, 0, 1) * np.clip((2.2 - tt) / 0.4, 0, 1), i0, 0.7)
# desis fogging
td = D["ADEGAN"]["D"] + 0.5; m = int(2.4 * SR); tt = np.arange(m) / SR
hiss = rng.normal(0, 1, m); hiss = hiss - lp(hiss, 0.2)
add(hiss * 0.06 * np.clip(tt / 0.2, 0, 1) * np.clip((2.4 - tt) / 0.6, 0, 1), td, 0.35)
# air tumpah
tk = D["EMBER_TUMPAH"] + 0.3; m = int(0.7 * SR); tt = np.arange(m) / SR
spl = rng.normal(0, 1, m); spl = lp(spl, 0.4) - lp(spl, 0.05)
add(spl * 0.25 * np.exp(-tt * 4), tk, 0.6)
# kertas disobek (penutup foto) + dua pita ditempel
ts = D["ADEGAN"]["SOBEK"]; m = int(0.55 * SR); tt = np.arange(m) / SR
rip = rng.normal(0, 1, m); rip = (rip - lp(rip, 0.15)) * (0.6 + 0.4 * (rng.random(m) > 0.85))
add(rip * np.clip(tt / 0.02, 0, 1) * np.exp(-tt * 3.5) * 0.45, ts, 0.5)
for dt in (0.35, 0.65, 0.95, 1.35, 1.65):
    add(slap(0.4), ts + dt, 0.5)
# penutup logo: arpeggio naik
tz = D["ADEGAN"]["SOBEK"] + 1.9
for j, fq in enumerate([349.23, 440.0, 523.25, 698.46]):
    add(pluck(fq, 0.9, 0.6) * 0.2, tz + j * 0.12, 0.5)

mx = max(np.abs(L).max(), np.abs(R).max())
L /= mx / 0.8; R /= mx / 0.8
st = (np.stack([L, R], 1) * 32767).astype(np.int16)
w = wave.open(sys.argv[2] if len(sys.argv) > 2 else "musik.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print("musik.wav", round(DUR, 2), "detik")
