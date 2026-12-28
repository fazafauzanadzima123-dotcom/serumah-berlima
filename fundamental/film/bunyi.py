"""Bunyi buatan sendiri (numpy), bebas hak cipta: efek, suasana, dan alat musik. Semua mengembalikan deret mono 48 kHz."""
import numpy as np, subprocess
L = 48000; g = np.random.default_rng(7); waktu = lambda d: np.arange(int(d * L)) / L; hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def baca(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(L), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def saring(x, lo, hi): F = np.fft.rfft(x); f = np.maximum(np.fft.rfftfreq(len(x), 1 / L), 1); return np.fft.irfft(F / (1 + (lo / f) ** 4) / (1 + (f / hi) ** 4), len(x))
def derau(d, lo, hi): x = saring(g.normal(size=int(d * L)), lo, hi); return x / (np.std(x) + 1e-9)
def gema(x, d=.9, k=.16): t = waktu(d); r = g.normal(size=len(t)) * np.exp(-t * 6 / d); r = saring(r, 200, 5000); r /= np.sqrt((r ** 2).sum()); n = len(x) + len(r); return np.fft.irfft(np.fft.rfft(np.pad(x, (0, len(r)))) * (1 + k * np.fft.rfft(r, n)), n)
# efek
def langkah(): t = waktu(.16); return .7 * np.sin(2 * np.pi * (85 + 40 * np.exp(-t * 70)) * t) * np.exp(-t * 34) + .10 * derau(.16, 500, 3500) * np.exp(-t * 55)
def kertas(d=.35): t = waktu(d); e = np.clip(np.interp(t, np.linspace(0, d, 14), g.uniform(.1, 1, 14)), 0, 1) * np.sin(np.pi * t / d) ** .7; return .22 * derau(d, 1800, 9000) * e
def denting(f=2400, d=.5, k=1.): t = waktu(d); return k * sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * (9 + 5 * i)) for i, (m, a) in enumerate([(1, .5), (2.76, .3), (5.4, .12)])) * np.minimum(1, t * 3000)
def tepuk(): t = waktu(.13); return .5 * np.sin(2 * np.pi * (150 + 90 * np.exp(-t * 80)) * t) * np.exp(-t * 48) + .13 * derau(.13, 400, 2500) * np.exp(-t * 60)
def tik(): t = waktu(.05); return (np.sin(2 * np.pi * 2100 * t) + .6 * np.sin(2 * np.pi * 3700 * t)) * np.exp(-t * 190)
def plastik(k=1.): t = waktu(.14); return k * (.5 * np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 75) + .35 * np.sin(2 * np.pi * 2900 * t) * np.exp(-t * 95) + .12 * derau(.14, 900, 6000) * np.exp(-t * 70))
def goresan(d): t = waktu(d); return .10 * derau(d, 2200, 8000) * (.25 + .75 * np.abs(np.sin(2 * np.pi * 3.3 * t)) ** 1.5) * np.minimum(1, t * 20) * np.minimum(1, (d - t) * 20)
def kain(d=.4): t = waktu(d); return .12 * derau(d, 300, 2600) * np.sin(np.pi * t / d) ** 1.5
# suasana
def burung(d):
    x = np.zeros(int(d * L)); t = .4
    while t < d - 1:
        f = g.uniform(2600, 4300); k = g.uniform(.25, 1.)
        for i in range(g.integers(2, 6)):
            u = waktu(g.uniform(.05, .12)); s = np.sin(2 * np.pi * (f * u + g.uniform(-4000, 6000) * u ** 2)) * np.sin(np.pi * u / u[-1]) ** 2 * k; a = int((t + i * .13) * L); x[a:a + len(s)] += s[:max(0, len(x) - a)]
        t += g.uniform(.9, 2.8)
    return x
def jangkrik(d):
    t = waktu(d); x = np.zeros(len(t))
    for f, r, p, k in ((4350, 17, 1.9, 1.), (4800, 21, 2.7, .55), (3900, 14, 3.4, .4)): x += k * np.sin(2 * np.pi * f * t + p) * np.clip(np.sin(2 * np.pi * r * t), 0, 1) * np.clip(np.sin(2 * np.pi * t / p + p) * 3, 0, 1)
    return x
def ramai(d):
    """Gumam orang banyak: derau di pita suara manusia yang naik turun seperti suku kata."""
    x = np.zeros(int(d * L)); t = waktu(d)
    for i in range(14):
        f = g.uniform(260, 900); n = int(d * 5) + 2; e = np.interp(t, np.linspace(0, d, n), g.uniform(0, 1, n) ** 2 * (g.uniform(0, 1, n) > .3)); x += derau(d, f * .8, f * 1.5) * e + .35 * derau(d, f * 2.3, f * 3.4) * e
    return x / np.std(x)
# alat musik
def petik(n, d=.7, v=1.): f = hz(n); t = waktu(d); return v * sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4.5 + 3.5 * k)) for k, a in ((1, 1), (2, .45), (3, .22), (4, .08))) * np.minimum(1, t * 500) * np.minimum(1, (d - t) * 30)
def piano(n, d=3., v=1.): f = hz(n); t = waktu(d); return v * sum(a * np.sin(2 * np.pi * f * k * np.sqrt(1 + .0003 * k * k) * t) * np.exp(-t * (.9 + .55 * k) * (f / 262) ** .35) for k, a in ((1, 1), (2, .5), (3, .22), (4, .12), (5, .05))) * np.minimum(1, t * 180) * np.minimum(1, (d - t) * 6)
def gambang(n, d=.45, v=1.): f = hz(n); t = waktu(d); return v * (np.sin(2 * np.pi * f * t) * np.exp(-t * 11) + .35 * np.sin(2 * np.pi * f * 3.95 * t) * np.exp(-t * 32)) * np.minimum(1, t * 900)
def dawai(n, d, v=1.):
    t = waktu(d); f = hz(n); return v * sum(np.sin(2 * np.pi * f * k * t * (1 + s) + p + .25 * np.sin(2 * np.pi * 5 * t)) / k ** 1.7 for k in (1, 2, 3, 4) for s, p in ((0, 0), (.0021, 1), (-.0019, 2))) / 3 * np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.2)
# tambahan Part 2 dan 3
def kompor(d): return derau(d, 180, 1400) * (1 + .15 * np.sin(2 * np.pi * 7 * waktu(d)))
def aduk(d=.6): t = waktu(d); return .10 * derau(d, 150, 900) * np.sin(np.pi * t / d) ** 2 + .02 * derau(d, 1500, 4000) * np.sin(np.pi * t / d) ** 4
def kipas(d, mulai=0.):
    """Dengung motor dan embusan baling-baling; mulai = lama putaran naik (detik)."""
    t = waktu(d); r = np.minimum(1, t / mulai) if mulai else np.ones(len(t)); p = 2 * np.pi * np.cumsum(r) / L; return (.35 * np.sin(100 * p) + .18 * np.sin(200 * p) + .5 * derau(d, 150, 1300) * (1 + .3 * np.sin(24 * p))) * r
def meong(d=.75):
    t = waktu(d); f = np.interp(t / d, [0, .25, .55, 1], [520, 760, 700, 430]); p = 2 * np.pi * np.cumsum(f) / L; return sum(a * np.sin(k * p) for k, a in ((1, .5), (2, .8), (3, .45), (4, .2), (5, .1))) * np.sin(np.pi * t / d) ** .8 * .4
def tetes(): t = waktu(.12); f = g.uniform(900, 1700); return np.sin(2 * np.pi * (f * t + 2600 * t ** 2)) * np.exp(-t * 45) * np.minimum(1, t * 900)
def kaleng(k=1.): x = denting(1150, .45, .6); y = denting(1830, .45, .35); return k * (x + y)
