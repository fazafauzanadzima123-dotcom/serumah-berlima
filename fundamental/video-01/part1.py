"""Part 1: adegan 1-3. blender -b --factory-startup -P part1.py -- folder sampel lebar tinggi awal akhir langkah"""
import sys, os, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../blender'); import panggung as P
from panggung import *
from tokoh import kap, smax, isi
out, N, w, h, a, b, c = sys.argv[sys.argv.index('--') + 1:]
J = json.load(open(D + '/part1.json')); K = json.load(open(D + '/suara/kata.json')); G = P.Panggung(); G.getar = J['gedor']; M = J['mulai']
for o in [o for o in bpy.data.objects if o.parent and o.parent.name == 'Ruang Makan']: bpy.data.objects.remove(o)  # meja menutupi kamera
papan = np.array((.20, .055, .010)); o = jaring('papan', *isi(kotak((0, 0, 0), papan, .009), -papan - .02, papan + .02, .006), kain('papan', '#fff3d9')); o.location = (4.05, 9.440, 1.62); G.S.collection.objects.link(o); G.di_pintu(o)
G.di_pintu(G.tulisan('KAMAR MANDI', (4.05, 9.427, 1.62), .058, D + '/../sumber-3d/b8.ttf', '#5a2f1a'))

km = lambda A, B, r, w, q=None: (lambda x, y, z: kap(x, y, z, A, B, r, q), (np.array(A) + B) / 2, np.abs(np.subtract(B, A)) / 2 + max(r, q or 0), kain('barang ' + w, w))
kt = lambda c, h, r, w: (kotak(c, h, r), c, h, kain('barang ' + w, w))
# ---- pemain dan barang ----
bim = G.masuk('bimo', x=3.62, y=9.00, h=78, kp=8, Lm=58, Lb=62, Ls=48, Rm=20, Rb=8, Rs=95, an=.2, am=-.8, senyum=0, datar=.6); T = bim.T; B, d = T.u['B'], T.u['d']; q = kain('handuk bimo', '#f3f7f8'); gr = kain('garis handuk', '#5fa3c4')
T.blok('handuk', 'badan', (0, B + .012, -.01), (.150, .034, d + .034), .030, q, res=.006)
for g in (1, -1): T.blok('handuk', 'badan', (g * .112, B - .125, d + .024), (.038, .135, .013), .011, q, res=.005); T.blok('garis', 'badan', (g * .112, B - .225, d + .026), (.040, .010, .014), .008, gr, res=.004)
T.ayun('R', 20, 8, 95); Warga.pegang(T, 'R', [km((0, -.05, 0), (0, .12, 0), .008, '#3fa7c9'), kt((0, .138, .012), (.009, .022, .013), .005, '#fbfdff')], (0, 0, .045), 12)
rin = G.masuk('rini', x=5.75, y=9.02, lompat=-9, h=-90, senyum=0, datar=.5, am=-.3)
dar = G.masuk('darto', x=4.08, y=7.35, h=180, lompat=-9, Rm=28, Rb=6, Rs=72, Rp=15, senyum=0, datar=1, an=.1); T = dar.T; T.ayun('R', 28, 6, 72, 15)
gy = lambda x, y, z: smax(np.maximum(np.hypot(x, z - .10) - .075 - .12 * (y - .05), np.abs(y - .045) - .055) - .004, -np.maximum(np.hypot(x, z - .10) - .068 - .12 * (y - .05), .0 - y), .003)
Warga.pegang(T, 'R', [(gy, (0, .045, .10), (.10, .07, .10), kain('gayung', '#e0473e')), km((0, .075, .02), (0, .055, -.10), .013, '#e0473e')], (0, .0, .10))
yat = G.masuk('yati', x=2.45, y=9.95, lompat=-9, h=0, Rm=30, Rb=22, Rs=100, senyum=0, am=-.5); T = yat.T; T.ayun('R', 30, 22, 100)
Warga.pegang(T, 'R', [km((0, -.10, 0), (0, .17, 0), .010, '#8a5633'), kt((0, .225, 0), (.045, .060, .007), .006, '#b9c0c4')], (0, 0, .04), -10)
for i, n in enumerate(sorted(K)): G.pemain[n[3:]].bicara(M[i], K[n], f'{D}/suara/{n}.wav')
m1, m2, m3, m4, m5, m6, m7 = M; hb = J['akhir']

# ---- adegan 1: Bimo menggedor ----
bim.gedor = J['gedor']
bim.k(m1 + 1.25, .25, h=66, kp=0, km=-4, Lm=30, Lb=30, Ls=70, an=.6); bim.k(m1 + 2.3, .2, bm=6, Lm=45, Lb=22, Ls=95); bim.k(J['gedor'][-4] - .3, .2, h=78, kp=8, Lm=58, Lb=62, Ls=48, bm=0, km=0)
# ---- adegan 2: Rini datang dan menggeser Bimo ----
s = J['geser']; rin.k(s - 1.1, 0, lompat=0); rin.k(s - 1.05, 1.1, x=4.14); rin.k(s, .2, Rm=55, Rb=6, Rs=25, bs=0, bm=8); rin.k(s + .35, .3, Rm=8, Rs=15, bm=0)
bim.k(s, .32, x=3.38, bs=-12, am=.4, an=1, datar=0, O=.7, h=70, Lm=25, Lb=45, Ls=40); bim.k(s + .4, .35, bs=0, h=52, Lm=6, Lb=6, Ls=12, O=0, am=-.4, an=.4)
rin.k(s + .30, .45, h=-42, x=4.36, y=8.95); rin.k(m2, .3, Rm=35, Rb=8, Rs=95, Rp=0); rin.k(m2 + .9, .3, Rm=25, Rb=2, Rs=88, Rp=50, Lm=25, Lb=2, Ls=88, Lp=50, km=-5, an=.4, senyum=.5, datar=0)
bim.k(m3 + .1, .25, an=1.2, am=.5, bm=-4, senyum=0); bim.k(m3 + 1.0, .3, Rm=30, Rb=14, Rs=88, Lm=52, Lb=22, Ls=30, bm=3, ks=5); bim.k(m3 + 2.5, .3, Lm=6, Lb=6, Ls=12, ks=0, bm=0)
rin.k(m4, .3, ks=-7, senyum=0, tx=-.6, an=.9); rin.k(m4 + 1.55, .25, Rm=30, Rb=2, Rs=98, Rp=45, ks=4, an=1.2, km=-2); rin.k(m4 + 2.7, .3, Rm=10, Rs=20, Rp=0, Rb=5, Lm=30, Lb=25, Ls=60, Lp=0, ks=-4, senyum=.6); rin.k(m4 + 3.9, .3, Lm=6, Lb=5, Ls=12)
# ---- adegan 3: Ayah sudah di belakang mereka ----
t = m5 - .25; dar.k(t, 0, lompat=0); dar.k(t, 0, y=7.05); bim.k(t, 0, x=3.60, y=8.30, h=150); rin.k(t, 0, x=4.55, y=8.30, h=-150, senyum=0)
bim.k(m5 + .45, .28, h=28, kp=-8, an=1.4, am=.3, O=.6, bm=-5); rin.k(m5 + .53, .28, h=-28, kp=8, an=1.4, O=.6, bm=-5); bim.k(m5 + 1.5, .3, O=0, bm=0, an=.4); rin.k(m5 + 1.5, .3, O=0, bm=0, an=.3)
dar.k(m5 + 1.45, .35, ks=6, an=.7); dar.k(m6 - .2, .3, ks=0, an=.1)
dar.k(m6 - .05, 0, lompat=-9); rin.k(m6 - .05, 0, h=-140, kp=-8, x=4.62, y=8.5); rin.k(m6, .4, Rm=30, Rb=4, Rs=100, Rp=25, tx=-.8, ty=.8, ks=6, an=.3, datar=.4); rin.k(m6 + 1.7, .25, ks=0, tx=0, ty=0, Rm=10, Rs=20, Rp=0, an=1.4, am=.3, datar=0)
bim.k(m6 - .05, 0, h=150, x=3.40); bim.k(m6 + 1.8, .3, kp=25)
# ---- Bu Yati melongok dari dapur ----
yat.k(m7 - .4, 0, lompat=0); bim.k(m7 - .35, 0, lompat=-9); rin.k(m7 - .35, 0, lompat=-9); yat.k(m7 - .30, .38, x=1.66, bs=-9, h=6); yat.k(m7 + .95, .2, Rm=62, Rs=70, bm=5, an=.3); yat.k(m7 + 1.65, .2, Rm=36, Rs=108, bm=0, an=.8)
# ---- penutup: bertiga saling pandang, lalu ke pintu ----
yat.k(hb, 0, lompat=-9); bim.k(hb, 0, lompat=0, x=3.36, y=8.62, h=62, kp=0, bm=0, Rm=20, Rb=8, Rs=95, Lm=6, Lb=6, Ls=12, an=.3, am=.4, datar=.7); rin.k(hb, 0, lompat=0, x=4.70, y=8.62, h=-62, kp=0, datar=.7, senyum=0, an=.3, am=.4, Rm=6, Rs=12); dar.k(hb, 0, lompat=0, x=4.05, y=8.70, h=0, datar=1, an=.2)
dar.k(hb + .25, .25, kp=-38, tx=-.8); bim.k(hb + .3, .25, tx=.5); dar.k(hb + .75, .3, kp=38, tx=.8)
z = J['curiga']; dar.k(z, .35, h=165, kp=8, an=1.3); bim.k(z + .05, .35, h=128, kp=14, tx=.9, an=1.5, O=.7, datar=0, bm=-5); rin.k(z + .1, .35, h=-128, kp=-14, tx=-.9, an=1.5, O=.7, datar=0, bm=-5)
# ---- kamera ----
G.shot(0, (4.62, 6.75, 1.12), (3.86, 9.25, .92), (4.55, 7.15, 1.10), (3.85, 9.25, .95), 41, 5)
G.shot(s - .62, (3.92, 5.65, 1.15), (3.92, 9.1, .84), (3.88, 5.80, 1.12), (3.88, 9.1, .86), 42, 3)
G.shot(m3 - .08, (4.42, 7.45, 1.18), (3.46, 8.98, 1.02), (4.36, 7.55, 1.18), (3.46, 8.98, 1.03), 40, 3)
G.shot(m4 - .05, (3.62, 7.45, 1.20), (4.30, 8.95, 1.06), (3.66, 7.62, 1.20), (4.30, 8.95, 1.07), 40, 4)
G.shot(m5 - .25, (4.07, 9.40, 1.18), (4.07, 7.4, .98), (4.07, 9.32, 1.18), (4.07, 7.4, 1.0), 52, 3)
G.shot(m6 - .05, (4.05, 9.41, 1.28), (4.58, 8.5, 1.12), (4.09, 9.38, 1.28), (4.58, 8.5, 1.14), 50, 3)
G.shot(m7 - .35, (.95, 7.45, 1.18), (1.60, 9.8, .84), (1.02, 7.65, 1.16), (1.60, 9.8, .88), 38, 3)
G.shot(hb, (4.03, 4.75, 1.10), (4.03, 8.7, .84), (4.03, 4.95, 1.10), (4.03, 8.7, .86), 43, 2)
G.shot(z + .42, (4.05, 6.35, 1.80), (4.05, 9.5, 1.20), (4.05, 7.0, 1.76), (4.05, 9.5, 1.28), 43, 1.6)
G.render(out, range(int(a), int(b), int(c)), int(N), int(w), int(h))
