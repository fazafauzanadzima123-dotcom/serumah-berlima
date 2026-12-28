"""Suara Part 3: dialog, musik, efek, suasana -> part3.wav; teks dialog -> part3.ass. Penutup ayat ditambahkan oleh film/penutup.py. Jalankan di folder ini: python3 suara3.py"""
import sys
sys.path[:0] = ['.', '../film']; import waktu3 as W; from racik import *
R = Racik(W); e = R.e; U = W.UCAP; T = R.T; S = R.suasana
R.ucapan({'44-rini': .15, '46-rini': .2, '48-rini': .15, '47-darto': -.1, '50-cici': -.2, '51-rini': .15}, {'40-darto': .10, '41-darto': .095, '42-darto': .085, '43-darto': .10, '47-darto': .10, '51-rini': .10, '52-darto': .10}, lambda t: .07 if t < 79 else .13)
# ---- teras 0-79: sisa hujan menetes dari genting, jangkrik, katak jauh, angin basah
R.lapis(S, 0, jangkrik(79.4), .0045, 1., .8); R.lapis(S, 0, derau(79.4, 200, 1500), .0028, 1., .8); rng = np.random.default_rng(3); t = .4
while t < 78.6: e(t, tetes(), rng.uniform(.03, .085) * (1.5 if 26.4 < t < 30.2 else 1), rng.uniform(-.6, .6)); t += rng.uniform(.22, .95)
def katak(): u = waktu(.22); return np.sin(2 * np.pi * 410 * u + 2.2 * np.sin(2 * np.pi * 62 * u)) * np.sin(np.pi * u / .22) ** 1.2
for t in np.arange(1.2, 78, 5.7): [R.tambah(S, t + i * .34, katak(), .011, .5) for i in range(3)]
e(5.3, kertas(.4), .22); [e(U['40-darto'] + k[1] - .15, kain(.2), .16) for k in W.KATA['40-darto']['kata']]; e(18.7, kertas(1.3), .42); e(20.75, kertas(.4), .25)
for n in ('41-darto', '42-darto'): [e(U[n] + k[1] - .15, kain(.2), .14) for k in W.KATA[n]['kata']]
e(36.1, kertas(1.2), .30); e(37.6, kain(.8), .30)
for i in range(8): e(40.5 + i * .41, langkah(), .06 + .010 * i, .45); e(40.53 + i * .41, tetes(), .05 + .008 * i, .45)
for i in range(6): e(54.3 + i * .45, langkah(), .15 + .012 * i, .4 - .05 * i); e(54.33 + i * .45, tetes(), .06, .3)
e(56.9, kain(.7), .40, .25); e(73.2, kain(1.), .35, .1)
# ---- kasur 79-119: jangkrik di luar jendela, jam, selimut, buku
R.lapis(S, 78.8, jangkrik(40.2), .0030, .8, 1.); [R.tambah(S, 79.5 + i, tik(), .007 if i % 2 else .010, -.3) for i in range(39)]
e(79.6, kain(.8), .35); e(83.7, kertas(.5), .32); e(90.0, kertas(.4), .22); [e(94.8 + i * .62, kain(.45), .22, (-.3, .3)[i % 2]) for i in range(6)]
e(100.55, tepuk(), .26, .1); e(100.5, kertas(.4), .30, .1); e(102.0, kain(.8), .35, .2); e(103.9, plastik(.25), .25); e(105.2, plastik(.2), .22); e(106.1, kain(.7), .22); e(113.4, kain(.7), .18, .3)
# ---- musik: piano sendirian saat mengeja, dawai saat surat selesai, petikan hangat saat tertawa; berhenti sebelum ayat
A, F, C, G_ = (45, 52, 60), (41, 48, 57), (48, 55, 64), (43, 50, 59)
R.lembut(.5, [(0, A, 76), (2.6, F, 72), (5.2, C, 0)], .65); R.lembut(12.7, [(0, F, 77), (2.4, G_, 79), (4.8, C, 84)], .8)
R.lembut(26.8, [(0, A, 72)], .5); R.lembut(35.3, [(0, F, 81), (2.5, C, 79), (5.0, G_, 74), (7.5, A, 76), (10.0, F, 72)], .95); R.dawai(34.8, (53, 57, 60, 65), 6.6); R.dawai(40.6, (52, 55, 60, 64), 7.)
R.lembut(53.8, [(0, G_, 74)], .5); R.lembut(63.9, [(0, F, 77), (2.6, G_, 79)], .7); R.lembut(72.6, [(0, C, 84), (2.3, G_, 83), (4.6, F, 81)], 1.2); R.dawai(72.2, (55, 60, 64, 67), 7.2, 1.2)
R.ringan(79.4, 84.2, .7, 84); R.ringan(94.5, 99.6, .95, 104); R.lembut(101.9, [(0, F, 81), (2.4, C, 79)], .8); R.lembut(108.0, [(0, F, 77), (2.6, C, 76), (5.2, G_, 74), (7.8, C, 72)], .75); R.dawai(107.4, (53, 57, 60), 7.6, .7)
R.simpan('part3.wav', .5)
teks(W, 'part3.ass', [judul(.4, 3.7, 'Kacamata Ayah\\NKetinggalan\\N{\\fs78\\c&H0098E0FF&}Part 3')], ('40-darto',))
