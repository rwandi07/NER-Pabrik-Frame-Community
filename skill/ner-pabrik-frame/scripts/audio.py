"""Pustaka suara NER Pabrik Frame: suasana, dengung musik, efek horor, senandung tanpa kata, gerbang hening, campuran akhir.
Semua dibuat dengan kode (numpy/scipy) sehingga bebas hak cipta.

Pakai: python audio.py rencana.json campuran.wav   (format rencana: references/audio.md)
"""
import shutil
import numpy as np
from scipy import signal


def FF():
    f = shutil.which('ffmpeg')
    if f:
        return f
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

RATE = 24000
TAU = 2 * np.pi


def curve(t, pts):
    x, y = zip(*sorted(pts))
    return np.interp(t, x, y)


class Mixer:
    def __init__(self, duration, seed):
        self.n = round(duration * RATE)
        self.t = np.arange(self.n) / RATE
        self.rng = np.random.default_rng(seed)
        self.amb = np.zeros((self.n, 2))   # suasana ruang
        self.mus = np.zeros((self.n, 2))   # dengung musik
        self.fx = np.zeros((self.n, 2))    # efek kering
        self.wet = np.zeros((self.n, 2))   # efek yang diberi gema

    # ---------- alat dasar ----------
    def noise(self, n, lo, hi, order=3):
        x = self.rng.normal(size=n)
        x = signal.sosfilt(signal.butter(order, [lo, hi], fs=RATE, btype='band', output='sos'), x)
        return x / (np.std(x) + 1e-9)

    def put(self, bus, at, x, pan=.5):
        p = round(at * RATE)
        if p >= self.n:
            return
        c = min(len(x), self.n - p)
        bus[p:p + c] += x[:c, None] * np.sqrt([1 - pan, pan])

    def win(self, a, b, fade=.6):
        t = self.t
        return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)

    # ---------- suasana ----------
    def rain(self, level):
        hi = self.noise(self.n, 900, 6000) * .5 + self.noise(self.n, 300, 900) * .35
        # tetesan acak agar hujan tidak terdengar seperti desis datar
        drops = np.zeros(self.n)
        for p in self.rng.integers(0, self.n, size=int(self.n / RATE * 22)):
            k = min(240, self.n - p)
            drops[p:p + k] += self.rng.normal() * np.exp(-np.arange(k) / 30)
        drops = signal.sosfilt(signal.butter(2, [1500, 7000], fs=RATE, btype='band', output='sos'), drops)
        x = (hi + .6 * drops / (np.std(drops) + 1e-9)) * .02 * level
        self.amb[:, 0] += x
        self.amb[:, 1] += np.roll(x, 37)

    def hum(self, level, mains=100):
        t = self.t
        x = (np.sin(TAU * mains * t) + .35 * np.sin(TAU * 2 * mains * t) + .18 * np.sin(TAU * 3 * mains * t))
        x = x * (1 + .08 * np.sin(TAU * .31 * t)) * .011 + .004 * self.noise(self.n, 2000, 6000)
        self.amb += (x * level)[:, None]

    def room(self, level):
        x = self.noise(self.n, 60, 400) * .006 + self.noise(self.n, 400, 1500) * .0025
        self.amb += (x * level)[:, None]

    def clock(self, a, b, amp=.05, stop_soft=False):
        k = 0
        at = a
        while at < b:
            u = np.arange(round(.03 * RATE)) / RATE
            f = 3400 if k % 2 == 0 else 2700
            x = (np.sin(TAU * f * u) + .5 * self.rng.normal(size=len(u))) * np.exp(-u * 260) * amp
            self.put(self.fx, at, x, .63)
            self.put(self.wet, at, x * .5, .63)
            at += 1.0
            k += 1

    # ---------- musik ----------
    def drone(self, level):
        """Dengung D rendah + gesekan senar disonan (D–Eb) yang berdenyut pelan."""
        t = self.t
        out = np.zeros((self.n, 2))
        low = (np.sin(TAU * 36.71 * t + .3 * np.sin(.4 * t)) * .9 + np.sin(TAU * 73.42 * t) * .45
               + np.tanh(1.6 * np.sin(TAU * 36.71 * t)) * .2)
        for side in (0, 1):
            s = np.zeros_like(t)
            for j, (hz, w) in enumerate([(146.83, .5), (155.56, .42), (220.0, .22), (311.13, .12)]):
                ph = TAU * hz * (1 + (side - .5) * .002) * t + .22 * np.sin(TAU * (3.1 + j * .4) * t + j)
                s += w * sum(np.sin(k * ph) / k ** 1.4 for k in range(1, 6))
            breath = .7 + .3 * np.sin(TAU * .07 * t + side)
            air = self.noise(self.n, 300, 1400) * .06
            out[:, side] = (.10 * low + .045 * s * breath + air * .3) * level
        self.mus += out

    def heartbeat(self, a, b, bpm0, bpm1, amp=.16):
        at = a
        while at < b:
            f = (at - a) / max(b - a, .01)
            for dt, g in [(0, 1), (.19, .62)]:
                u = np.arange(round(.32 * RATE)) / RATE
                x = np.tanh(2.2 * np.sin(TAU * (52 * u + 1.2 * (1 - np.exp(-20 * u))))) * np.exp(-u * 13)
                x *= np.minimum(u / .006, 1) * amp * g * (.7 + .3 * f)
                self.put(self.fx, at + dt, x)
            at += 60 / (bpm0 + (bpm1 - bpm0) * f)

    # ---------- efek ----------
    def hit(self, at, amp=.5, tail=3.0, sting=True):
        """Dentuman rendah + senar tinggi disonan, dengan gema panjang."""
        u = np.arange(round(tail * RATE)) / RATE
        sub = np.sin(TAU * (34 * u + 30 * (1 - np.exp(-6 * u)) / 6)) * np.exp(-u * 1.6)
        thump = self.noise(len(u), 40, 300) * np.exp(-u * 18) * .5
        x = (sub + thump) * np.minimum(u / .004, 1) * amp
        self.put(self.fx, at, x)
        self.put(self.wet, at, x * .5)
        if sting:
            s = np.zeros_like(u)
            for f in (622.25, 659.26, 932.33):
                ph = TAU * f * u + .5 * np.sin(TAU * 5.5 * u)
                s += sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 5))
            s *= np.minimum(u / .02, 1) * np.exp(-u * 1.4) * amp * .09
            self.put(self.wet, at, s * 1.2, .4)
            self.put(self.fx, at, s * .5, .6)

    def riser(self, end, length, amp=.12):
        """Desis yang membesar lalu PUTUS mendadak tepat di `end`."""
        u = np.arange(round(length * RATE)) / RATE
        x = self.noise(len(u), 500, 5000) * (u / length) ** 3 * amp
        x[-round(.004 * RATE):] *= np.linspace(1, 0, round(.004 * RATE))
        self.put(self.fx, end - length, x)

    def step(self, at, amp=.11, pan=.5):
        u = np.arange(round(.35 * RATE)) / RATE
        x = (np.sin(TAU * (88 * u + 2 * (1 - np.exp(-u * 30)))) * np.exp(-u * 22)
             + .5 * self.noise(len(u), 300, 2500) * np.exp(-u * 45)) * amp
        self.put(self.fx, at, x * .5, pan)
        self.put(self.wet, at, x * 1.1, pan)

    def thud(self, at, amp=.35):
        u = np.arange(round(1.0 * RATE)) / RATE
        x = (np.sin(TAU * (55 * u + 3 * (1 - np.exp(-u * 25)))) * np.exp(-u * 9)
             + .7 * self.noise(len(u), 80, 900) * np.exp(-u * 30)) * amp
        self.put(self.fx, at, x)
        self.put(self.wet, at, x * .25)

    def splash(self, at, amp=.12):
        u = np.arange(round(.9 * RATE)) / RATE
        x = self.noise(len(u), 800, 7000) * np.exp(-u * 6) * np.minimum(u / .01, 1) * amp
        self.put(self.fx, at, x, .45)

    def glass(self, at, amp=.07):
        u = np.arange(round(1.2 * RATE)) / RATE
        x = sum(w * np.sin(TAU * f * u) for w, f in [(1, 1180), (.4, 3240), (.2, 5600)]) * np.exp(-u * 7) * amp
        x += self.noise(len(u), 1000, 5000) * np.exp(-u * 80) * amp * .6
        self.put(self.fx, at, x, .62)
        self.put(self.wet, at, x * .3, .62)

    def flicker(self, at, amp=.05, length=.25):
        """Bunyi 'tik-dzzt' lampu neon berkedip."""
        u = np.arange(round(length * RATE)) / RATE
        buzz = (np.sign(np.sin(TAU * 100 * u)) * .5 + self.noise(len(u), 1500, 6000)) * amp
        buzz *= np.exp(-u * 8) * (u > .01)
        click = self.noise(round(.012 * RATE), 1500, 9000) * amp * 2.2
        self.put(self.fx, at, buzz, .7)
        self.put(self.fx, at, click, .7)

    def breath_in(self, at, length=1.1, amp=.05):
        u = np.arange(round(length * RATE)) / RATE
        x = self.noise(len(u), 700, 3500) * np.sin(np.pi * u / length) ** 2 * amp
        self.put(self.wet, at, x, .35)

    # ---------- campuran akhir ----------
    def master(self, voice, amb_level, mus_level, silence, duck_db=6.0):
        """silence: [(mulai, selesai)] gerbang hening untuk semua lapisan selain suara."""
        t = self.t
        ir_t = np.arange(round(2.2 * RATE)) / RATE
        ir = self.rng.normal(size=(len(ir_t), 2)) * np.exp(-ir_t / .55)[:, None]
        ir[:, 0] = signal.sosfilt(signal.butter(2, [150, 5000], fs=RATE, btype='band', output='sos'), ir[:, 0])
        ir[:, 1] = signal.sosfilt(signal.butter(2, [150, 5000], fs=RATE, btype='band', output='sos'), ir[:, 1])
        ir /= np.sqrt((ir ** 2).sum(0))
        wet = np.stack([signal.fftconvolve(self.wet[:, c], ir[:, c])[:self.n] for c in (0, 1)], 1) * .9
        # Peredam di bawah narasi (lambat, supaya tidak memompa).
        block = RATE // 100
        m = len(voice) // block
        pw = np.sqrt(np.mean(voice[:m * block].reshape(m, block) ** 2, 1))
        env, g = 0., []
        for v in pw:
            target = 1. if v > .012 else 0.
            env += (.25 if target > env else .02) * (target - env)
            g.append(10 ** (-duck_db * env / 20))
        duck = np.interp(np.arange(self.n) / block, np.arange(len(g)), g)
        gate = np.ones(self.n)
        for a, b in silence:
            # turun cepat (0,25 dtk), naik pelan (0,8 dtk); sisa 3%
            g2 = 1 - .97 * np.clip((t - (a - .25)) / .25, 0, 1) * np.clip(((b + .8) - t) / .8, 0, 1)
            gate = np.minimum(gate, g2)
        amb = self.amb * curve(t, amb_level)[:, None]
        mus = self.mus * curve(t, mus_level)[:, None]
        bed = (amb + mus) * (duck * gate)[:, None]
        fx = (self.fx + wet)
        out = voice[:, None] + bed + fx
        peak = np.max(np.abs(out))
        out *= min(1, .89 / peak)
        return out


# ---------------------------------------------------------------- bunyi tambahan

def hummer(notes, shift=1.0, seed=0, rough=0.0):
    """Senandung 'mmm' tertutup (anak / orang tua) dengan luncuran antarnada."""
    r = np.random.default_rng(seed)
    total = sum(d for _, d in notes)
    m = int(total * RATE)
    u = np.arange(m) / RATE
    f0, amp, pos = np.zeros(m), np.zeros(m), 0
    for midi, d in notes:
        k = int(d * RATE)
        f0[pos:pos + k] = 440 * 2 ** ((midi - 69) / 12) * shift
        e = np.ones(k)
        a = int(.06 * RATE)
        e[:a] = np.linspace(.35, 1, a)
        e[-a:] = np.linspace(1, .55, a)
        amp[pos:pos + k] = e
        pos += k
    f0 = signal.sosfiltfilt(signal.butter(2, 9, fs=RATE, output='sos'), f0)
    f0 *= 1 + .006 * np.sin(TAU * (5.1 + r.random()) * u) + .1 * np.cumsum(r.normal(size=m)) / m
    ph = TAU * np.cumsum(f0) / RATE
    src = sum(np.sin(k * ph) / k ** 1.5 for k in range(1, 22))
    if rough:
        src *= 1 + rough * signal.sosfilt(signal.butter(2, 60, fs=RATE, output='sos'), r.normal(size=m))
    x = signal.sosfilt(signal.butter(2, 1100, fs=RATE, output='sos'), src)
    b, a = signal.iirpeak(270 * shift ** .5, 3, fs=RATE)
    x = x + 2.2 * signal.lfilter(b, a, x)
    x += .05 * signal.sosfilt(signal.butter(3, [400, 2600], fs=RATE, btype='band', output='sos'), r.normal(size=m)) * amp
    x *= amp * np.clip(u / .25, 0, 1) * np.clip((total - u) / .4, 0, 1)
    return x / (np.abs(x).max() + 1e-9)


LULLABY = [(62, .3), (65, .3), (64, .3), (62, .55), (62, .3), (65, .3), (64, .3), (62, .55), (60, .35), (62, .35), (57, .4), (57, .9)]


def lullaby(mx, at, reps=1, speed=1.0, gain=.16, kids=3, shift=1.0, rough=0.0, wet=.6):
    notes = [(n, d / speed) for n, d in LULLABY] * reps
    for j, (sh, dl, g, pan) in enumerate([(1.0, 0, 1, .5), (1.008, .05, .7, .28), (.994, .09, .62, .74)][:kids]):
        h = hummer(notes, sh * shift, 10 + j, rough) * gain * g
        mx.put(mx.fx, at + dl, h * .6, pan)
        mx.put(mx.wet, at + dl, h * wet, pan)


def crickets(mx, level):
    t = mx.t
    out = np.zeros(mx.n)
    rng = np.random.default_rng(3)
    for k in range(6):
        f = 4100 + k * 330
        ph = rng.random() * 2
        rate = .42 + .09 * k
        env = (np.sin(TAU * (27 + k) * t) > .2) * (((t + ph) % rate) < .11).astype(float)
        env = signal.sosfilt(signal.butter(1, 200, fs=RATE, output='sos'), env)
        out += np.sin(TAU * f * t) * env * .0075
    lv = np.interp(t, *zip(*level))
    mx.amb[:, 0] += out * lv
    mx.amb[:, 1] += np.roll(out, 211) * lv


def creak(mx, at, amp=.05, pan=.55):
    rng = mx.rng
    L = int(.35 * RATE)
    u = np.arange(L) / RATE
    pulses = np.zeros(L)
    for p in np.cumsum(rng.uniform(.006, .016, 60)):
        if p < .33:
            pulses[int(p * RATE)] = rng.uniform(.5, 1)
    cr = signal.sosfilt(signal.butter(3, [350, 1400], fs=RATE, btype='band', output='sos'),
                        signal.lfilter([1], [1, -.97], pulses)) * np.sin(np.pi * u / .35)
    cr /= np.abs(cr).max() + 1e-9
    mx.put(mx.fx, at, cr * amp, pan)


def chitter(mx, at, length=1.0, amp=.09, pan=.5):
    """Tawa kecil yang bukan tawa manusia: kikik cepat bernada tinggi."""
    n = int(length * RATE)
    u = np.arange(n) / RATE
    rate = 11 + 3 * np.sin(TAU * .9 * u)
    gate = (np.sin(TAU * np.cumsum(rate) / RATE) > .35).astype(float)
    gate = signal.sosfilt(signal.butter(1, 120, fs=RATE, output='sos'), gate)
    f = 1150 + 380 * np.sin(TAU * 2.3 * u) + 260 * u / length
    tone = np.sin(TAU * np.cumsum(f) / RATE) + .5 * np.sin(2 * TAU * np.cumsum(f) / RATE)
    x = (tone * .6 + mx.noise(n, 1500, 4500) * .5) * gate * np.sin(np.pi * u / length) ** .6 * amp
    mx.put(mx.fx, at, x * .6, pan)
    mx.put(mx.wet, at, x * .7, pan)


def scratch(mx, at, length=1.2, amp=.05, pan=.5):
    n = int(length * RATE)
    u = np.arange(n) / RATE
    env = (np.sin(TAU * 3.2 * u) > -.2) * np.sin(np.pi * u / length)
    x = mx.noise(n, 1800, 7000) * env * amp * (1 + .5 * mx.rng.normal(size=n) * 0)
    mx.put(mx.fx, at, x, pan)


def run_steps(mx, at, count=10, gap=.17, amp=.07):
    for k in range(count):
        mx.step(at + k * gap + mx.rng.uniform(-.02, .02), amp * mx.rng.uniform(.7, 1), mx.rng.uniform(.2, .8))




# ---------------------------------------------------------------- dari rencana.json

EFEK = {
    'senandung': lambda m, e: lullaby(m, e['t'], e.get('ulang', 1), e.get('cepat', 1.0), e.get('kuat', .16)),
    'senandung_tua': lambda m, e: lullaby(m, e['t'], e.get('ulang', 1), e.get('cepat', .9), e.get('kuat', .2), 1, .5, .25, .7),
    'derit': lambda m, e: creak(m, e['t'], e.get('kuat', .05)),
    'kikik': lambda m, e: chitter(m, e['t'], e.get('lama', 1.0), e.get('kuat', .08)),
    'cakar': lambda m, e: scratch(m, e['t'], e.get('lama', 1.2), e.get('kuat', .05)),
    'lari': lambda m, e: run_steps(m, e['t'], e.get('jumlah', 12), e.get('jarak', .16), e.get('kuat', .06)),
    'langkah': lambda m, e: m.step(e['t'], e.get('kuat', .1), e.get('pan', .5)),
    'detak': lambda m, e: m.heartbeat(e['t'], e['sampai'], e.get('bpm', 62), e.get('bpm_akhir', 95), e.get('kuat', .13)),
    'dentum': lambda m, e: m.hit(e['t'], e.get('kuat', .5), e.get('ekor', 3.0), e.get('senar', True)),
    'desis_naik': lambda m, e: m.riser(e['t'], e.get('lama', 1.0), e.get('kuat', .08)),
    'gedebuk': lambda m, e: m.thud(e['t'], e.get('kuat', .35)),
    'cipratan': lambda m, e: m.splash(e['t'], e.get('kuat', .12)),
    'gelas': lambda m, e: m.glass(e['t'], e.get('kuat', .07)),
    'kedip_lampu': lambda m, e: m.flicker(e['t'], e.get('kuat', .05)),
    'napas': lambda m, e: m.breath_in(e['t'], e.get('lama', 1.0), e.get('kuat', .04)),
    'jam': lambda m, e: m.clock(e['t'], e['sampai'], e.get('kuat', .045)),
}


def dari_rencana(path_rencana, out_wav):
    """rencana.json -> campuran.wav (48 kHz stereo). Lihat references/audio.md untuk format."""
    import json, subprocess
    from pathlib import Path
    from scipy.io import wavfile
    P = json.loads(Path(path_rencana).read_text(encoding='utf-8'))
    base = Path(path_rencana).parent
    dur = float(P['dur'])
    mx = Mixer(dur, P.get('benih', 7))
    v = np.zeros(mx.n)
    if P.get('narasi'):
        tmp = '/tmp/_narasi24.wav'
        subprocess.run([FF(), '-v', 'error', '-y', '-i', str(base / P['narasi']), '-ac', '1', '-ar', str(RATE), tmp], check=True)
        sr, x = wavfile.read(tmp)
        x = x.astype(float) / 32768
        v[:min(len(x), mx.n)] = x[:mx.n] * P.get('gain_narasi', .95)
    mx.room(np.full(mx.n, P.get('ruang', .8)))
    for s in P.get('suasana', []):
        lv = np.interp(mx.t, *zip(*s['kurva'])) if 'kurva' in s else np.full(mx.n, s.get('level', 1.0))
        j = s['jenis']
        if j == 'jangkrik':
            crickets(mx, s.get('kurva', [(0, s.get('level', 1)), (dur, s.get('level', 1))]))
        elif j == 'hujan':
            mx.rain(lv)
        elif j == 'dengung_lampu':
            mx.hum(lv)
        elif j == 'ruang':
            mx.room(lv)
    mus = P.get('musik', [[0, 0], [dur, 0]])
    if max(y for _, y in mus) > 0:
        mx.drone(1)
    for e in P.get('efek', []):
        EFEK[e['jenis']](mx, e)
    out = mx.master(v, [(0, 1), (dur, 1)], [tuple(p) for p in mus], [tuple(h) for h in P.get('hening', [])], P.get('redam_db', 7))
    wavfile.write('/tmp/_mix24.wav', RATE, (out * 32767).astype(np.int16))
    subprocess.run([FF(), '-v', 'error', '-y', '-i', '/tmp/_mix24.wav', '-ar', '48000', str(out_wav)], check=True)
    print('campuran:', out_wav, f'({dur} detik)')


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        sys.exit('pakai: python audio.py rencana.json campuran.wav')
    dari_rencana(sys.argv[1], sys.argv[2])
