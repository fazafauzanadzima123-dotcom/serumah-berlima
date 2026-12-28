"""Suara Part 1: dialog, musik, efek, suasana -> part1.wav; teks dialog -> part1.ass. Jalankan di folder ini: python3 suara1.py"""
import sys, os, wave, numpy as np
sys.path[:0] = ['.', '../film']; import waktu1 as W; from bunyi import *
T = W.SELESAI; N = int(T * L); U = W.UCAP; dialog, efek, suasana, musik = (np.zeros((N, 2)) for _ in range(4))
def tambah(a, t, s, v=1., arah=0.):
    i = int(t * L); s = s[max(0, -i):]; i = max(0, i); s = s[:max(0, N - i)]; a[i:i + len(s), 0] += s * v * (1 - max(0, arah)); a[i:i + len(s), 1] += s * v * (1 + min(0, arah))
def lapis(a, b, s, v, masuk=.5, keluar=.5): t = waktu(len(s) / L)[:len(s)]; tambah(a, b, s * np.minimum(1, t / masuk) * np.minimum(1, (t[-1] - t) / keluar), v)
PAN = {'01-bimo': -.25, '03-bimo': -.2, '05-yati': -.25, '07-bimo': .3, '08-cici': -.3, '09-rini': .2, '11-yati': .1, '12-darto': -.2, '13-rini': .15}
for k, t in U.items():
    x = baca(f'suara/{k}.mp3'); x = x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * {'11-yati': .085, '13-rini': .085, '16-darto': .075}.get(k, .11); tambah(dialog, t, gema(x, .5, .10 if t < 58 else .13), 1, PAN.get(k, 0))
# ---- teras 0-37.5
lapis(suasana, 0, burung(38.), .022, .8, .9); lapis(suasana, 0, derau(38., 120, 700), .006, .8, .9)
for i in range(6): tambah(efek, .35 + i * .42, langkah(), .22 + .02 * i, -.5 + .06 * i)
tambah(efek, 2.45, denting(2700, .35), .10, .4); tambah(efek, 5.25, kertas(.6), .5); tambah(efek, 8.9, kertas(.5), .45); tambah(efek, 9.9, kertas(.35), .35); [tambah(efek, t, tepuk(), .40, .2) for t in (11.45, 11.95, 12.25)]; tambah(efek, 13.4, tepuk(), .28, .2); tambah(efek, 14.5, kertas(.4), .4); tambah(efek, 27.2, kertas(.4), .35); tambah(efek, 28.3, goresan(1.6), .8); tambah(efek, 30.4, kertas(.5), .4); tambah(efek, 31.7, kertas(.4), .25)
# ---- ruang makan 37.5-58.5
lapis(suasana, 37.2, jangkrik(22.), .0045, .8, .8); [tambah(suasana, 37.6 + i, tik(), .010 if i % 2 else .013, .4) for i in range(21)]
for i, t in enumerate((38.0, 38.9, 39.7, 40.6, 41.6, 43.0)): tambah(efek, t, denting(3000 + 260 * (i % 3), .22), .055, (-.4, .4, 0)[i % 3])
for i in range(4): tambah(efek, 37.7 + i * .40, langkah(), .22, -.5)
tambah(efek, 41.95, kertas(.4), .4); tambah(efek, 42.3, denting(2500, .3), .07); tambah(efek, 47.4, kain(), .5, .3); tambah(efek, 49.3, kertas(.35), .4)
# ---- hajatan 58.5-92.5: gumam tamu dan gambang; hening saat semua sadar
diam = 82.85; lapis(suasana, 58.3, ramai(diam - 58.3), .020, .5, .10); lapis(suasana, 86.5, ramai(6.3), .007, 2.5, .5); b = 60 / 126; M = [72, 74, 76, 79, 76, 74, 72, 69, 67, 69, 72, 74, 72, 69, 67, 64]; i = 0
while 58.4 + i * b / 2 < diam:
    s = 58.4 + i * b / 2; tambah(musik, s, gambang(M[i % 16] + (12 if i % 32 > 23 else 0)), .034 * (1 if i % 2 == 0 else .7), .25); 
    if i % 4 == 0: tambah(musik, s, petik((48, 43, 45, 43)[i // 8 % 4], .5), .050)
    if i % 4 == 2: tambah(musik, s, tepuk(), .055)
    i += 1
for i in range(8): tambah(efek, 59.4 + i * 1.35, denting(2900 + 300 * (i % 4), .25), .04, (-.5, .3, 0, .5)[i % 4])
tambah(efek, 83.6, denting(2100, .8), .13, -.4); tambah(efek, 77.2, kertas(.3), .3); t = waktu(2.4); tambah(efek, 85.5, .05 * derau(2.4, 900, 4000) * (.3 + .7 * np.abs(np.sin(t * 9))) * np.sin(np.pi * t / 2.4), .55); tambah(efek, 87.95, tepuk(), .32)
# ---- malam 92.5-128
lapis(suasana, 92.2, jangkrik(35.8), .0060, .8, 1.); [tambah(suasana, 93 + i, tik(), .008 if i % 2 else .011, -.4) for i in range(35)]
tambah(efek, 93.0, kain(.9), .6); tambah(efek, 94.65, denting(1900, .3), .12); tambah(efek, 95.95, kain(.3), .3); tambah(efek, 96.36, plastik(), .55, .1); tambah(efek, 96.50, plastik(.6), .45, .15); tambah(efek, 96.66, plastik(.35), .45, .15); tambah(efek, 97.5, kain(.6), .45); tambah(efek, 98.8, plastik(.3), .3); tambah(efek, 102.25, plastik(.25), .3)
for i in range(5): tambah(efek, 107.75 + i * .32, langkah(), .13 - .012 * i, -.2 + .08 * i)
for k in W.KATA['16-darto']['kata']: tambah(efek, U['16-darto'] + k[1] - .22, kertas(.25), .10)
# ---- musik: petikan ringan di rumah, piano pelan saat jujur
b = 60 / 92; A = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]; mel = [76, 0, 79, 76, 0, 74, 72, 0, 72, 0, 76, 72, 0, 71, 69, 0, 69, 0, 72, 77, 0, 76, 74, 0, 74, 0, 71, 74, 0, 79, 77, 0]
def ringan(a, z, v=1.):
    i = 0
    while a + i * b / 2 < z:
        s = a + i * b / 2; c = A[i // 8 % 4]
        if i % 4 == 0: tambah(musik, s, petik(c[0] - 12, .9), .070 * v, -.1)
        if i % 2: [tambah(musik, s + j * .014, petik(n, .35), .020 * v, .15) for j, n in enumerate(c)]
        if mel[i % 32]: tambah(musik, s, petik(mel[i % 32], .7), .034 * v, .25)
        i += 1
ringan(.3, 14.6); ringan(23.6, 31.6); ringan(37.6, 44.6, .85); ringan(47.2, 51.6, .85); ringan(91.0, 92.4, .8)
def lembut(a, urut, v=1.):
    for i, (dt, akor, m) in enumerate(urut): s = a + dt; [tambah(musik, s + j * .05, piano(n, 3.6), .036 * v, -.15 + .1 * j) for j, n in enumerate(akor)]; tambah(musik, s + .05, piano(m, 3.4), .050 * v, .1) if m else None
lembut(32.4, [(0, (45, 52, 60), 72), (1.7, (41, 48, 57), 69), (3.3, (43, 50, 59), 67)], .8); lembut(52.0, [(0, (45, 52, 60), 76), (2.1, (41, 48, 57), 72), (4.2, (43, 50, 59), 74)], .7)
lembut(107.4, [(0, (45, 52, 60), 76), (2.6, (41, 48, 57), 72), (5.2, (48, 55, 64), 79), (7.8, (43, 50, 59), 74)], .8); lembut(120.7, [(0, (41, 48, 57), 81), (2.2, (43, 50, 59), 79), (4.4, (45, 52, 60), 76)], 1.15); [tambah(musik, 120.4, dawai(n, 7.4), .017) for n in (53, 57, 60, 65)]
# campur: musik dan suasana merunduk saat ada dialog
h = np.convolve(np.abs(dialog).sum(1), np.ones(L // 6) / (L // 6), 'same'); k = (1 / (1 + 1.5 * np.minimum(1, h / .05)))[:, None]; c = dialog + efek * .9 + suasana * (.55 + .45 * k) + musik * k * 1.35; t = np.arange(N) / L; c *= np.minimum(1, (T - t) / .9)[:, None]; c = np.tanh(c * 1.6); c = c / np.abs(c).max() * .89
w = wave.open('part1.wav', 'wb'); w.setparams((2, 2, L, 0, 'NONE', '')); w.writeframes((c * 32767).astype(np.int16).tobytes())
# ---- teks dialog: potongan pendek, kata yang diucapkan berwarna
C = dict(bimo='FF9A3D', rini='9BD6A8', darto='FFE3B8', yati='FFC93C', cici='FF9DB0'); bgr = lambda x: f'&H00{x[4:]}{x[2:4]}{x[:2]}&'; jam = lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'; E = []
for n, m in U.items():
    if n == '08-cici': continue     # diucapkan bersama Bimo
    G = [[]]
    for q in W.KATA[n]['kata']:
        if G[-1] and (len(G[-1]) >= 5 or sum(len(x[0]) + 1 for x in G[-1]) + len(q[0]) > 22 or (G[-1][-1][0][-1] in '.?!' and n != '16-darto')): G.append([])
        G[-1].append(q)
    for a, B in enumerate(G):
        ujung = G[a + 1][0][1] if a + 1 < len(G) else B[-1][2] + .45
        for i, q in enumerate(B): z = B[i + 1][1] if i + 1 < len(B) else ujung; E.append(f"Dialogue: 0,{jam(m + q[1])},{jam(m + z)},Dialog,,0,0,0,," + ' '.join('{\\c' + bgr(C[n[3:]]) + '}' + x[0] + '{\\c&H00FFFFFF&}' if j == i else x[0] for j, x in enumerate(B)))
E += [f"Dialogue: 1,{jam(.4)},{jam(3.7)},Judul,,0,0,0,,{{\\fad(500,400)}}Kacamata Ayah\\NKetinggalan\\N{{\\fs78\\c&H0098E0FF&}}Part 1", f"Dialogue: 1,{jam(125.2)},{jam(T)},Judul,,0,0,0,,{{\\fad(500,300)\\fs96}}Lanjut ke Part 2"]
gaya = lambda n, u, tepi, al, mv: f"Style: {n},Baloo 2,{u},&H00FFFFFF&,&H00FFFFFF&,&H00231610&,&H90000000&,-1,0,0,0,100,100,0,0,1,{tepi},3,{al},80,80,{mv},1"
open('part1.ass', 'w', encoding='utf-8').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n' + '\n'.join([gaya('Dialog', 108, 6, 2, 400), gaya('Judul', 136, 6, 8, 230)]) + '\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n' + '\n'.join(E) + '\n')
r = lambda a: round(20 * np.log10(np.sqrt(np.mean(a[np.abs(a).sum(1) > 1e-4] ** 2)) + 1e-9), 1); print('dB dialog', r(dialog), 'musik', r(musik), 'efek', r(efek), 'suasana', r(suasana), 'baris teks', len(E))
