"""Suara Part 2: dialog, musik, efek, suasana -> part2.wav; teks dialog -> part2.ass. Jalankan di folder ini: python3 suara2.py"""
import sys
sys.path[:0] = ['.', '../film']; import waktu2 as W; from racik import *
R = Racik(W); e = R.e; U = W.UCAP; T = R.T; S = R.suasana
R.ucapan({'21-bimo': .2, '22-yati': -.1, '23-bimo': .2, '24-yati': -.1, '26-darto': -.2, '27-bimo': .2, '28-darto': -.1, '30-cici': -.1, '32-darto': -.25, '33-bimo': .15, '34-bimo': .2, '36-bimo': .2, '38-bimo': .2}, {'32-darto': .14, '33-bimo': .13, '37-darto': .10, '39-darto': .10, '22-yati': .10}, lambda t: .05 if 60 < t < 90 else .13)
# ---- dapur subuh 0-30: jangkrik sisa malam, burung pertama, api kompor, adukan; adukan berhenti saat Bimo bertanya
R.lapis(S, 0, jangkrik(16.), .0035, .8, 9.); R.lapis(S, 11, burung(19.2), .010, 6., .8); R.lapis(S, 0, kompor(30.2), .0065, .8, .6)
t = .3
while t < 29:
    if not 7.4 < t < 25.9: e(t, aduk(), .55, -.1)
    t += .74
for i in range(5): e(.9 + i * .40, langkah(), .18 + .02 * i, .5 - .07 * i)
e(26.0, kain(), .45, .1)
# ---- bengkel 30-60: burung pagi, obeng, surat, usapan rambut, kipas akhirnya menyala
R.lapis(S, 29.8, burung(30.6), .018, .8, .8); R.lapis(S, 29.8, derau(30.6, 120, 700), .005, .8, .8)
for i in range(6): e(30.7 + i * .48, langkah(), .20, .5 - .05 * i)
for i in range(22):
    if 30.4 + i * .6 < 44.6: e(30.4 + i * .6, tik(), .035, -.45); e(30.52 + i * .6, goresan(.25), .10, -.45)
e(40.5, kain(.5), .4, .3); e(44.95, denting(1700, .3), .08, -.2); e(47.0, kertas(.5), .45); e(48.3, tepuk(), .16); e(48.8, tepuk(), .16); e(50.3, kertas(.4), .35)
for i in range(4): e(52.0 + i * .75, kain(.5), .35, .2)
e(56.95, plastik(), .5, -.35); R.lapis(R.efek, 57.1, kipas(3.4, 1.9), .055, .2, .8)
# ---- kampung 60-90: ramai gang, denting gerobak, tepuk tangan Cici, lalu hening sebelum "Bimo!"
R.lapis(S, 59.8, burung(30.4), .013, .5, .6); R.lapis(S, 59.8, ramai(20.6), .0065, .6, .4); R.lapis(S, 82., ramai(8.2), .004, 1.5, .5)
for i in range(10): e(60.0 + i * .44, langkah(), .17, -.15)
for i in range(3): e(64.9 + i * .22, denting(2300, .4), .10, .2)
[e(69.42 + i * .36, tepuk(), .26, -.25) for i in range(4)]; [e(71.05 + i * .16, langkah(), .13, -.2 + .05 * i) for i in range(6)]; [e(71.2 + i * .45, langkah(), .15, -.3) for i in range(5)]
for k in W.KATA['31-darto']['kata']: e(U['31-darto'] + k[1] - .12, tik(), .05)
e(82.55, tepuk(), .30, .35); e(86.0, meong(), .16, .3); e(88.9, meong(.5), .09, .3); e(87.2, tepuk(), .14, -.3)
# ---- kotak jahit 90-128: jangkrik, jam, kipas yang tadi diperbaiki, kaleng, benang, amplop
R.lapis(S, 89.8, jangkrik(38.2), .0050, .8, 1.); [R.tambah(S, 90.5 + i, tik(), .008 if i % 2 else .011, .3) for i in range(37)]; R.lapis(S, 89.8, kipas(38.2), .0040, .8, 1.)
e(91.25, kaleng(), .11); e(92.88, kaleng(), .09, -.25)
for t in (94.7, 95.1, 96.3): e(t, tik(), .16, .15); e(t + .01, tepuk(), .10, .15)
e(96.4, kertas(.8), .40); [e(108.7 + i * .8, kain(.6), .40) for i in range(4)]; e(119.4, kain(.6), .40); e(123.7, kertas(.5), .22)
# ---- musik
R.lembut(.4, [(0, (45, 52, 60), 76), (2.4, (41, 48, 57), 72)], .6); R.lembut(8.2, [(0, (45, 52, 60), 0), (3.0, (41, 48, 57), 72), (6.0, (48, 55, 64), 76), (8.6, (43, 50, 59), 74)], .65); R.lembut(24.6, [(0, (41, 48, 57), 81), (2.2, (43, 50, 59), 79), (4.2, (48, 55, 64), 84)], .85)
R.ringan(30.2, 34.4, .75); R.lembut(37.4, [(0, (45, 52, 60), 72), (2.6, (41, 48, 57), 69)], .65); R.lembut(50.4, [(0, (41, 48, 57), 77), (2.4, (43, 50, 59), 79), (4.8, (48, 55, 64), 84)], .95); R.dawai(50.2, (53, 57, 60), 6.8, .8); R.ringan(57.1, 59.8, .9)
R.ringan(60., 80.3, 1.05, 112, True); R.e(80.35, petik(48, .9), .10); R.ringan(86.4, 89.9, 1., 112, True)
R.lembut(97.6, [(0, (45, 52, 60), 76), (2.6, (41, 48, 57), 72)], .7); R.lembut(108.2, [(0, (45, 52, 60), 76), (2.4, (41, 48, 57), 72), (4.8, (48, 55, 64), 79), (7.2, (43, 50, 59), 74)], .85); R.lembut(121.4, [(0, (41, 48, 57), 81), (2.0, (43, 50, 59), 79), (4.0, (48, 55, 64), 84)], 1.15); R.dawai(120.8, (53, 57, 60, 65), 7.)
R.simpan('part2.wav')
teks(W, 'part2.ass', [judul(.4, 3.7, 'Kacamata Ayah\\NKetinggalan\\N{\\fs78\\c&H0098E0FF&}Part 2'), judul(125.2, T, 'Lanjut ke Part 3', '\\fad(500,300)\\fs96')], ('31-darto',))
