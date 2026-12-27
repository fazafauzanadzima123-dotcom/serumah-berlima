"""Suara Part 1: dialog, efek, dan musik buatan sendiri; lalu berkas teks dialog. python suara1.py"""
import json, wave, numpy as np, sys
R = 48000; J = json.load(open('part1.json')); K = json.load(open('suara/kata.json')); T = J['selesai']; N = int(T * R); g = np.random.default_rng(5); M = J['mulai']
def baca(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
def tambah(a, t, s, v=1.): i = int(t * R); s = s[:max(0, len(a) - i)]; a[i:i + len(s)] += s * v
def saring(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(F * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)), len(x))
waktu = lambda d: np.arange(int(d * R)) / R
def ketuk(): t = waktu(.22); return (np.sin(2 * np.pi * (105 + 60 * np.exp(-t * 60)) * t) * np.exp(-t * 26) + .5 * saring(g.normal(size=len(t)), 300, 2200) * np.exp(-t * 70))
def desis(d=.28): t = waktu(d); return saring(g.normal(size=len(t)), 500, 3500) * np.sin(np.pi * t / d) ** 2
def petik(f, d=.55): t = waktu(d); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 4 * k)) for k, a in ((1, 1), (2, .45), (3, .22), (4, .08))) * np.minimum(1, t * 400)
def pop(f=520): t = waktu(.12); return np.sin(2 * np.pi * (f * t + 1700 * t * t)) * np.exp(-t * 32)
dialog, efek, musik = np.zeros(N), np.zeros(N), np.zeros(N)
V = {n: baca(f'suara/{n}.wav') for n in K}
for m, n in zip(M, sorted(K)): x = V[n] / np.percentile(np.abs(V[n]), 99) * .5; tambah(dialog, m, x)
for t in J['gedor']: tambah(efek, t, ketuk(), .75)
t = waktu(T); air = saring(g.normal(size=N), 500, 4200) * (.8 + .2 * np.sin(t * 2.3) * np.sin(t * 5.1)); dekat = np.interp(t, [0, 2, 5, 14, 14.4, M[6] - .4, M[6] - .3, J['akhir'], J['curiga'], J['curiga'] + .4, T - .1, T], [1, .9, .5, .4, .4, .4, .15, .5, .6, 2.6, 3.0, 0]); efek += air / np.std(air) * .011 * dekat
tt = J['geser']; tambah(efek, tt - .1, desis(), .22); tambah(efek, tt + .08, ketuk(), .3)
for i in range(4): tambah(efek, tt - .95 + i * .24, saring(ketuk(), 150, 900), .22)
tambah(efek, M[4] - .22, desis(.2), .12); [tambah(efek, M[4] + .47 + i * .08, desis(.22), .14) for i in range(2)]; tambah(efek, M[6] - .3, desis(), .16); tambah(efek, M[6] - .02, pop(), .16); tambah(efek, J['akhir'] + .25, pop(700), .10); tambah(efek, J['akhir'] + .75, pop(560), .10)
# musik: petikan ringan C - Am - F - G, 104 ketuk per menit; berhenti saat semua curiga
b = 60 / 104; C = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]; hz = lambda n: 440 * 2 ** ((n - 69) / 12); mel = [76, 0, 79, 76, 0, 74, 72, 0, 72, 0, 76, 72, 0, 71, 69, 0, 69, 0, 72, 77, 0, 76, 74, 0, 74, 0, 71, 74, 0, 79, 77, 0]
mulai, henti = 4.6, J['curiga'] - .05; i = 0
while mulai + i * b / 2 < henti:
    s = mulai + i * b / 2; c = C[i // 8 % 4]
    if i % 4 == 0: tambah(musik, s, petik(hz(c[0] - 12), .8), .8)
    if i % 2: [tambah(musik, s + j * .012, petik(hz(n), .3), .28) for j, n in enumerate(c)]
    if mel[i % 32]: tambah(musik, s, petik(hz(mel[i % 32]), .5), .42)
    i += 1
q = J['curiga']; e = waktu(1.8); tambah(musik, q + .35, sum(np.sin(2 * np.pi * hz(n) * e * (1 + .0015 * np.sin(e * 38))) for n in (41, 47, 53, 59)) * np.minimum(1, e * 3) * np.minimum(1, (1.8 - e) * 6), .45)
h = np.convolve(np.abs(dialog), np.ones(R // 8) / (R // 8), 'same'); musik *= .11 / (1 + 1.4 * np.minimum(1, h / .05))
c = dialog + efek + musik; c = np.tanh(c * 1.15); c = c / np.abs(c).max() * .89; w = wave.open('part1.wav', 'wb'); w.setparams((1, 2, R, 0, 'NONE', '')); w.writeframes((c * 32767).astype(np.int16).tobytes())
# ---- teks dialog: potongan 1-4 kata, kata yang diucapkan berwarna ----
W = dict(bimo='FF8C2B', rini='7FD39B', darto='F4F1EA', yati='FFC93C'); bgr = lambda h: f'&H00{h[4:]}{h[2:4]}{h[:2]}&'; jam = lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'; E = []
for m, n in zip(M, sorted(K)):
    G = [[]]
    for k in K[n]:
        if G[-1] and (len(G[-1]) >= 4 or sum(len(x[0]) for x in G[-1]) + len(k[0]) > 17 or G[-1][-1][0][-1] in '.?!'): G.append([])
        G[-1].append(k)
    for a, L in enumerate(G):
        ujung = G[a + 1][0][1] if a + 1 < len(G) else L[-1][2] + .25
        for i, k in enumerate(L):
            z = L[i + 1][1] if i + 1 < len(L) else ujung; E.append(f"Dialogue: 0,{jam(m + k[1])},{jam(m + z)},Dialog,,0,0,0,,{'{\\fscx92\\fscy92\\t(0,80,\\fscx100\\fscy100)}' if i == 0 else ''}" + ' '.join('{\\c' + bgr(W[n[3:]]) + '}' + x[0] + '{\\c&H00FFFFFF&}' if j == i else x[0] for j, x in enumerate(L)))
E.append(f"Dialogue: 1,0:00:00.00,{jam(1.7)},Label,,0,0,50,,{{\\fad(0,150)\\fs80}}SIAPA DI KAMAR MANDI?\\N{{\\fs60\\c&H003CC9FF&}}PART 1"); E.append(f"Dialogue: 1,{jam(q + .55)},{jam(T)},Akhir,,0,0,0,,{{\\fscx60\\fscy60\\t(0,140,\\fscx108\\fscy108)\\t(140,220,\\fscx100\\fscy100)}}TERUS, YANG DI DALAM\\N{{\\c&H003CC9FF&}}SIAPA?!"); E.append(f"Dialogue: 1,{jam(q + 1.0)},{jam(T)},Label,,0,0,1500,,{{\\an2\\pos(540,1560)\\fad(150,0)}}Lanjut ke Part 2")
gaya = lambda n, u, al, mv: f"Style: {n},Baloo 2,{u},&H00FFFFFF&,&H00FFFFFF&,&H00231610&,&H78000000&,-1,0,0,0,100,100,0,0,1,9,3,{al},70,70,{mv},1"
open('part1.ass', 'w', encoding='utf8').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n' + '\n'.join([gaya('Dialog', 122, 2, 450), gaya('Label', 88, 8, 180), gaya('Akhir', 104, 8, 300)]) + '\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n' + '\n'.join(E) + '\n')
print('ok', T, len(E), 'puncak dialog', np.abs(dialog).max().round(2), 'rms musik', musik.std().round(4), 'rms dialog', dialog[np.abs(dialog) > .01].std().round(3))
