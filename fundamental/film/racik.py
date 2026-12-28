"""Peracik suara satu part: empat lapisan (dialog, efek, suasana, musik), campuran akhir, dan teks dialog .ass."""
import os, wave, numpy as np
from bunyi import *

class Racik:
    def __init__(R, W):
        R.W = W; R.T = W.SELESAI; R.N = int(R.T * L); R.dialog, R.efek, R.suasana, R.musik = (np.zeros((R.N, 2)) for _ in range(4))
    def tambah(R, a, t, s, v=1., arah=0.):
        i = int(t * L); s = s[max(0, -i):]; i = max(0, i); s = s[:max(0, R.N - i)]; a[i:i + len(s), 0] += s * v * (1 - max(0, arah)); a[i:i + len(s), 1] += s * v * (1 + min(0, arah))
    def lapis(R, a, b, s, v, masuk=.5, keluar=.5): t = waktu(len(s) / L + 1)[:len(s)]; R.tambah(a, b, s * np.minimum(1, t / masuk) * np.minimum(1, (t[-1] - t) / keluar), v)
    def e(R, t, s, v=1., arah=0.): R.tambah(R.efek, t, s, v, arah)
    def ucapan(R, pan={}, keras={}, ruang=lambda t: .12):
        for k, t in R.W.UCAP.items():
            if not os.path.exists(f'suara/{k}.mp3'): print('BELUM ADA SUARA', k); continue
            x = baca(f'suara/{k}.mp3'); x = x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * keras.get(k, .11); R.tambah(R.dialog, t, gema(x, .5, ruang(t)), 1, pan.get(k, 0))
    def ringan(R, a, z, v=1., bpm=92, gam=False):
        """Petikan ringan; gam=True memakai gambang untuk nada utamanya."""
        b = 60 / bpm; A = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]; mel = [76, 0, 79, 76, 0, 74, 72, 0, 72, 0, 76, 72, 0, 71, 69, 0, 69, 0, 72, 77, 0, 76, 74, 0, 74, 0, 71, 74, 0, 79, 77, 0]; i = 0
        while a + i * b / 2 < z:
            s = a + i * b / 2; c = A[i // 8 % 4]
            if i % 4 == 0: R.tambah(R.musik, s, petik(c[0] - 12, .9), .070 * v, -.1)
            if i % 2: [R.tambah(R.musik, s + j * .014, petik(n, .35), .020 * v, .15) for j, n in enumerate(c)]
            if mel[i % 32]: R.tambah(R.musik, s, gambang(mel[i % 32]) if gam else petik(mel[i % 32], .7), .038 * v, .25)
            i += 1
    def lembut(R, a, urut, v=1.):
        for dt, akor, m in urut:
            s = a + dt; [R.tambah(R.musik, s + j * .05, piano(n, 3.6), .036 * v, -.15 + .1 * j) for j, n in enumerate(akor)]
            if m: R.tambah(R.musik, s + .05, piano(m, 3.4), .050 * v, .1)
    def dawai(R, t, nada, d, v=1.): [R.tambah(R.musik, t, dawai(n, d), .017 * v) for n in nada]
    def simpan(R, nama, keluar=.9):
        """Musik dan suasana merunduk saat ada dialog."""
        h = np.convolve(np.abs(R.dialog).sum(1), np.ones(L // 6) / (L // 6), 'same'); k = (1 / (1 + 1.5 * np.minimum(1, h / .05)))[:, None]; c = R.dialog + R.efek * .9 + R.suasana * (.55 + .45 * k) + R.musik * k * 1.35; t = np.arange(R.N) / L
        c *= np.minimum(1, (R.T - t) / keluar)[:, None]; c = np.tanh(c * 1.6); c = c / np.abs(c).max() * .89; w = wave.open(nama, 'wb'); w.setparams((2, 2, L, 0, 'NONE', '')); w.writeframes((c * 32767).astype(np.int16).tobytes())
        r = lambda a: round(20 * np.log10(np.sqrt(np.mean(a[np.abs(a).sum(1) > 1e-4] ** 2)) + 1e-9), 1); print('dB dialog', r(R.dialog), 'musik', r(R.musik), 'efek', r(R.efek), 'suasana', r(R.suasana))

jam = lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'
judul = lambda a, z, s, tag='\\fad(500,400)': f"Dialogue: 1,{jam(a)},{jam(z)},Judul,,0,0,0,,{{{tag}}}{s}"
def teks(W, nama, tambahan, eja=()):
    """Potongan pendek, kata yang sedang diucapkan berwarna. eja: suara yang dieja, tidak dipotong di titik."""
    C = dict(bimo='FF9A3D', rini='9BD6A8', darto='FFE3B8', yati='FFC93C', cici='FF9DB0'); bgr = lambda x: f'&H00{x[4:]}{x[2:4]}{x[:2]}&'; E = []
    for n, m in W.UCAP.items():
        G = [[]]
        for q in W.KATA[n]['kata']:
            if G[-1] and (len(G[-1]) >= 5 or sum(len(x[0]) + 1 for x in G[-1]) + len(q[0]) > 22 or (G[-1][-1][0][-1] in '.?!' and n not in eja)): G.append([])
            G[-1].append(q)
        for a, B in enumerate(G):
            ujung = min(G[a + 1][0][1], B[-1][2] + .9) if a + 1 < len(G) else B[-1][2] + .45
            for i, q in enumerate(B): z = B[i + 1][1] if i + 1 < len(B) else ujung; E.append(f"Dialogue: 0,{jam(m + q[1])},{jam(m + z)},Dialog,,0,0,0,," + ' '.join('{\\c' + bgr(C[n[3:]]) + '}' + x[0] + '{\\c&H00FFFFFF&}' if j == i else x[0] for j, x in enumerate(B)))
    gaya = lambda n, u, tepi, al, mv: f"Style: {n},Baloo 2,{u},&H00FFFFFF&,&H00FFFFFF&,&H00231610&,&H90000000&,-1,0,0,0,100,100,0,0,1,{tepi},3,{al},80,80,{mv},1"
    open(nama, 'w', encoding='utf-8').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n' + '\n'.join([gaya('Dialog', 108, 6, 2, 400), gaya('Judul', 136, 6, 8, 230)]) + '\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n' + '\n'.join(E + tambahan) + '\n'); print('baris teks', len(E))
