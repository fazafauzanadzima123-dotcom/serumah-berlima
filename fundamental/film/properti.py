"""Benda pegangan dan tempat untuk cerita "Kacamata Ayah Ketinggalan". Muka benda menghadap -Y, kecuali disebut lain."""
import math, numpy as np, random, os
from adegan import *
import warga
from balok import kotak as K3, kotak2, elips
from tokoh import isi, ke_bl, jaring as jar, smin, smax, ss, kap
HURUF = os.path.join(SINI, '..', 'sumber-3d', 'b8.ttf')
def teks(isi, besar, b, p=(0, 0, 0), putar=(0, 0, 0), induk=None, huruf=None, rata='CENTER'):
    o = tulisan(isi, besar, b, .00005 if besar < .07 else .0004); o.data.align_x = rata
    if huruf and os.path.exists(huruf): o.data.font = bpy.data.fonts.load(huruf, check_existing=True)
    return baru(o, p, putar, induk)
def tinta(w='#22201f'): return bahan('tinta ' + w, w, .7)
def kertas(w='#f3efe4'): return bahan('kertas ' + w, w, .85)

def surat():
    r = kosong('surat'); baru(kotak((0, 0, 0), (.082, .0006, .112), kertas(), .0003, 1), induk=r); h = tinta(); m = tinta('#b3201c'); b = tinta('#24407c')
    teks('SEKOLAH DASAR HARAPAN', .0112, b, (0, -.0007, .092), induk=r); teks('Surat untuk Orang Tua', .0085, h, (0, -.0007, .078), induk=r); baru(kotak((0, -.0008, .070), (.070, .0002, .0006), h, 0), induk=r)
    teks('Nilai Matematika', .0150, h, (0, -.0007, .050), induk=r); teks('4', .062, m, (0, -.0007, .010), induk=r); baru(kawat([[(.036 * math.cos(a) + .001, -.0008, .010 + .031 * math.sin(a) + .002 * math.sin(3 * a)) for a in np.linspace(.4, 6.9, 60)]], .0009, m), induk=r)
    teks('Orang tua diharap datang\nke sekolah.', .0118, h, (0, -.0007, -.044), induk=r); teks('Tanda tangan orang tua:', .0078, h, (-.068, -.0007, -.076), induk=r, rata='LEFT'); baru(kotak((.030, -.0008, -.098), (.040, .0002, .0004), h, 0), induk=r); return r
def coretan():
    """Tanda tangan Ayah: coretan melingkar."""
    x = np.linspace(0, 1, 90); return baru(kawat([lengkung([(.000 + .058 * i, -.0009, -.094 + .009 * math.sin(i * 21) * (1 - i * .6)) for i in np.linspace(0, 1, 26)], 4)], .0007, tinta('#1d2f7a')))
def undangan():
    r = kosong('undangan'); em = bahan('emas undangan', '#c99a35', .28, .85, bintik=.1); baru(kotak((0, 0, 0), (.066, .0012, .092), em, .0008, 2), induk=r); baru(kotak((0, -.0014, 0), (.057, .0003, .083), kertas('#fbf3df'), 0), induk=r); h = tinta('#7a4a12')
    teks('Undangan Pernikahan', .0100, h, (0, -.00178, .060), induk=r); teks('SARI', .024, h, (0, -.00178, .030), induk=r, huruf=HURUF); teks('&', .014, h, (0, -.00178, .010), induk=r); teks('JOKO', .024, h, (0, -.00178, -.010), induk=r, huruf=HURUF); teks('Gang Melati No. 7', .0100, h, (0, -.00178, -.044), induk=r); teks('Minggu, pukul 11.00', .0082, h, (0, -.00178, -.060), induk=r); return r
def pulpen():
    r = kosong('pulpen'); baru(kawat([[(0, 0, .012), (0, 0, .125)]], .0040, bahan('pulpen', '#1c3f95', .25)), induk=r); baru(bubut([(0, 0), (.0035, .013)], bahan('ujung pulpen', '#c9ccd0', .2, 1.), 16), induk=r); return r
def kacamata_ayah(s=1.):
    """Bingkai cokelat tua dengan lensa bening. Titik asal di tengah jembatan; gagang ke belakang (+Y)."""
    r = kosong('kacamata'); b = bahan('bingkai ayah', '#3a2013', .22, lapis=.6); k = .046 * s; m = .061 * s; kaca = bahan('lensa bening', '#ffffff', .02, tembus=1., alfa=.18) if os.environ.get('CEPAT') != '1' else bahan('lensa bening', '#ffffff', .02, alfa=.05)
    for q in (1, -1):
        baru(kawat([[(q * m + k * 1.06 * math.cos(a), 0, k * .90 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]], .0038 * s, b, True), induk=r); baru(bubut([(0, .0006), (k * .95, .0006), (k * .95, -.0006), (0, -.0006)], kaca, 40, 'y'), induk=r, skala=(1.04, 1, .9))
        baru(kawat([[(q * (m + k), 0, .010 * s), (q * (m + k + .012 * s), .012 * s, .012 * s), (q * (m + k + .013 * s), .15 * s, .010 * s), (q * (m + k + .012 * s), .185 * s, -.016 * s)]], .0032 * s, b), induk=r)
    baru(kawat([lengkung([(-m + k * .98, 0, .008), (0, -.004, .016), (m - k * .98, 0, .008)])], .0034 * s, b), induk=r); return r
def pakai_kacamata(p):
    """Kacamata Ayah di wajah tokoh."""
    t = p.t; r = kacamata_ayah(t.u['K'][0] / .150); r.parent = t.p['kepala']; r.location = (0, -t.zm - .021, t.Hc - t.u['B'] - .002); return r
def piring(isian=True, benih=1):
    r = kosong('piring'); pr = bahan('piring putih', '#f1eee6', .12, lapis=.5); baru(bubut([(0, 0), (.045, 0), (.088, .014), (.090, .016), (.087, .017), (.045, .004), (0, .004)], pr, 64), induk=r); baru(kawat([lingkaran(.0885, .0162)], .0011, bahan('garis piring', '#2d6fa8', .2), True), induk=r)
    if isian:
        g = random.Random(benih); P = []; ns = bahan('nasi', '#f6f1e4', .6, bintik=1.)
        a = bubut([(.050 * math.cos(i) ** .8, .004 + .040 * math.sin(i)) for i in np.linspace(0, math.pi / 2, 10)][::-1], ns, 40)
        baru(a, (-.022, .012, 0), induk=r); bt = [(-.022 + .050 * math.sqrt(1 - z * z) * math.cos(f), .012 + .050 * math.sqrt(1 - z * z) * math.sin(f), .004 + .040 * z, f, g.uniform(0, 3)) for z, f in [(g.random(), g.uniform(0, 6.28)) for _ in range(260)]]
        V, F = [], []
        for x, y, z, f, h in bt:
            n = len(V); d = Vector((math.cos(h), math.sin(h), .2)) * .0040; e = Vector((-math.sin(h), math.cos(h), 0)) * .0016; c = Vector((x, y, z))
            V += [c - d, c + e, c + d, c - e, c + Vector((0, 0, .0022))]; F += [(n, n + 1, n + 4), (n + 1, n + 2, n + 4), (n + 2, n + 3, n + 4), (n + 3, n, n + 4)]
        baru(jaring(V, F, ns), induk=r)
        for i, (x, y) in enumerate([(.034, .030), (.052, .004), (.030, -.012)]): baru(B.tempe(.85), (x, y, .010 + .006 * i), (g.uniform(-12, 12), g.uniform(-12, 12), g.uniform(0, 360)), r)
        sb = bahan('sambal', '#a81f10', .3, bintik=.8); baru(bubut([(.018, .006), (.014, .013), (.006, .017), (0, .018)], sb, 24), (.010, -.050, 0), induk=r); hj = bahan('timun', '#a9c56b', .4)
        for i in range(3): baru(bubut([(0, 0), (.015, 0), (.0155, .0035), (0, .0035)], hj, 24), (-.030 + .016 * i, -.048 - .004 * i, .008 + .003 * i), (0, -14, 0), r)
        kr = bahan('kerupuk', '#f0c98d', .5, bintik=.6); baru(bubut([(0, .004), (.030, .008), (.042, .000), (.043, .003), (.030, .011), (0, .007)], kr, 30), (.030, .058, .034), (62, 0, 24), r)
    return r
def lingkaran(r, z, N=64): return [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, N, endpoint=False)]
def sendok():
    r = kosong('sendok'); b = bahan('besi sendok', '#d5d7d8', .16, 1.); baru(kawat([lengkung([(0, 0, .055), (0, .003, .0), (0, .001, -.050), (0, -.003, -.070)])], .0026, b), induk=r); o = bubut([(0, .006), (.010, .004), (.0165, 0), (.0170, .001), (.010, .006), (0, .008)], b, 32); baru(o, (0, -.004, -.090), (90, 0, 0), r, (1, 1, 1.45)); return r
def kotak_nasi():
    """Kotak nasi; anak objek 'tutup' berputar di tepi belakang (rotasi X: 0 = tertutup, -110 = terbuka)."""
    r = kosong('kotak nasi'); b = bahan('karton', '#e9dcc3', .8, bintik=.3); h = tinta('#8f1f1b'); s = .085; t = .055
    for c, k in [((0, 0, .001), (s, s, .001)), ((-s, 0, t / 2), (.001, s, t / 2)), ((s, 0, t / 2), (.001, s, t / 2)), ((0, -s, t / 2), (s, .001, t / 2)), ((0, s, t / 2), (s, .001, t / 2))]: baru(kotak(c, k, b, 0), induk=r)
    d = kosong('tutup', (0, s, t), induk=r); baru(kotak((0, -s, .0012), (s + .002, s + .002, .0012), b, 0), induk=d); baru(kotak((0, -2 * s - .002, -.010), (s + .002, .0010, .011), b, 0), induk=d); o = tulisan('Selamat Menikmati', .017, h); o.rotation_euler = (0, 0, 0); baru(o, (0, -s, .003), induk=d)
    p = piring(True, 4); p.parent = r; p.location = (0, 0, .004); p.scale = (.84, .84, .95); return r, d
def gelas_kopi():
    r = kosong('kopi'); k = bahan('kaca gelas', '#ffffff', .03, tembus=1.); baru(bubut([(0, 0), (.026, 0), (.032, .078), (.030, .078), (.0245, .006), (0, .006)], k, 48), induk=r); baru(bubut([(0, .0062), (.0243, .0062), (.0290, .062), (0, .062)], bahan('kopi', '#1a0d07', .08), 48), induk=r)
    baru(bubut([(0, -.004), (.030, -.004), (.050, .004), (.050, .006), (.028, -.001), (0, -.001)], bahan('piring putih', '#f1eee6', .12, lapis=.5), 48), induk=r); return r
def buku():
    """Buku pelajaran terbuka di meja; tulisan terbaca dari sisi +Y (dari kursi Ayah)."""
    r = kosong('buku'); k = kertas('#f6f0df'); s = bahan('sampul buku', '#c23a2e', .5); baru(kotak((0, 0, .002), (.152, .108, .002), s, .001), induk=r)
    for q in (1, -1):
        P, F = [], []
        for i in range(13):
            x = i / 12 * .146; z = .004 + .014 * math.sin(min(1, i / 5) * math.pi * .5) * (1 - .45 * i / 12)
            for y in (-.103, .103): P.append((q * x, y, z))
        F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(12)]; baru(jaring(P, F, k), induk=r)
    def t(i, u, w, x, y): o = tulisan(i, u, tinta(w)); o.rotation_euler = (0, 0, math.pi); o.data.font = bpy.data.fonts.load(HURUF, check_existing=True) if os.path.exists(HURUF) else o.data.font; return baru(o, (x, y, .0172), induk=r)
    t('Ini ibu.', .042, '#1d1b1a', -.076, -.040); t('Ini bapak.', .026, '#1d1b1a', -.076, .012); t('Belajar Membaca', .013, '#b03a2c', -.076, .082)
    # gambar ibu di halaman kiri (terbaca dari +Y)
    for c, u, w in [((.076, -.028), .026, '#e0a23a'), ((.076, -.026), .017, '#c98a5c'), ((.076, .026), .032, '#4d8f7a')]: baru(bubut([(0, 0), (u, 0), (u, .0004), (0, .0004)], bahan('cetak ' + w, w, .8), 40), (c[0], c[1], .0165 + .0004 * u / .02), induk=r, skala=(1, 1.25 if u > .03 else 1, 1))
    return r

# ---------- baju batik Ayah dan peci ----------
def batik(): return G.kain('kemeja batik', motif=warga.m_batik('#4a2413', '#d8a75c'), ukuran=.095, tekstur='rough_linen', skala=4, kuat=.3)
def berkemeja(p):
    """Kemeja batik lengan pendek dan peci di atas badan Pak Darto; kaus singlet dan handuk disembunyikan."""
    t = p.t; u = t.u; w, d, P, Bh, K = u['w'], u['d'], u['P'], u['B'], np.array(u['K']); b = batik(); c, h = (0, (P + Bh) / 2, 0), np.array((w, (Bh - P) / 2 + .012, d))
    for o in t.p['badan'].children:
        if any(i in o.name for i in ('singlet', 'handuk')): o.hide_render = True
    perut = lambda x, y, z: smin(K3(c, h, .085)(x, y, z), G.ell(x, y, z, (0, P + .15, .040), (w * .98, .185, d + .035)), .06)
    def f(x, y, z): return smax(perut(x, y, z) - .012 - .010 * ss(P + .2, P - .05, y), -elips(x, (y - Bh - .012) * 1.0, .070, .070) - .4 * np.maximum(0, -z), .008) + .004 * ss(.0035, .0015, np.abs(x)) * (z > 0)
    t.bagian('kemeja', 'badan', f, c, (w + .02, h[1] + .02, d + .08), b, .0055); a, L = u['a'], u['L']
    for S in 'LR': x = t.pos['lengan.' + S][0]; t.blok('lengan baju', 'lengan.' + S, (x, Bh - .010 - L * .20, 0), (a * 1.17, L * .20, a * 1.22), a * .62, b, res=.006)
    for i in range(4): t.bola('kancing baju', 'badan', (.012, P + .10 + i * .085, d + .036 - .009 * i), (.0075, .0075, .004), bahan('kancing batik', '#d9b36a', .3))
    t.bagian('peci', 'kepala', lambda x, y, z: smax(kotak2(x, z, K[0] + .017, K[2] + .017, .13), np.abs(y - t.Hc - K[1] + .012) - .062, .018), (0, t.Hc + K[1] - .012, 0), (K[0] + .03, .07, K[2] + .03), G.kain('beludru hitam', '#141216', 'knitted_fleece', 6, .5, kilau=.6), .006)
def baju_gantung():
    """Kemeja batik di gantungan kawat. Titik asal di kait."""
    r = kosong('baju'); b = batik()
    def f(x, y, z):
        v = K3((0, -.30, 0), (.205, .23, .034), .03)(x, y, z) + .006 * np.sin(x * 38) * ss(-.15, -.5, y)
        for q in (1, -1): v = smin(v, kap(x, y, z, (q * .16, -.12, 0), (q * .30, -.30, 0), .060, .066) * .9 + .012 * (np.abs(z) > .04), .03)
        return smax(v, -elips(x, y + .065, .055, .06), .008)
    P, F = isi(f, np.array((-.40, -.56, -.09)), np.array((.40, -.03, .09)), .0062); baru(jar('baju gantung', P, F, b), induk=r); baru(kotak((.095, -.040, -.235), (.052, .005, .056), b, .003), induk=r)
    kw = bahan('kawat', '#a9acae', .25, 1.); baru(kawat([lengkung([(.012, 0, .0), (.0, 0, .016), (-.014, 0, .004), (-.004, 0, -.014), (0, 0, -.045)])], .0022, kw), induk=r); baru(kawat([[(0, 0, -.045), (.17, 0, -.115), (-.17, 0, -.115), (0, 0, -.045)]], .0022, kw), induk=r); return r

# ---------- bagian rumah ----------
def dinding(x0, x1, y, z1, b, lubang=(), tebal=.12, z0=0.):
    """Dinding menghadap -Y dengan lubang [(xa, xb, za, zb)]."""
    X = sorted({x0, x1, *[i for l in lubang for i in l[:2]]}); Z = sorted({z0, z1, *[i for l in lubang for i in l[2:]]})
    for a, c in zip(X, X[1:]):
        for e, g in zip(Z, Z[1:]):
            if not any(l[0] <= (a + c) / 2 <= l[1] and l[2] <= (e + g) / 2 <= l[3] for l in lubang): baru(kotak(((a + c) / 2, y + tebal / 2, (e + g) / 2), ((c - a) / 2, tebal / 2, (g - e) / 2), b, 0))
def lantai(x0, x1, y0, y1, b, z=0., tebal=.02): return baru(kotak(((x0 + x1) / 2, (y0 + y1) / 2, z - tebal / 2), ((x1 - x0) / 2, (y1 - y0) / 2, tebal / 2), b, 0))
def bingkai(x0, x1, z0, z1, y, b, l=.045, bawah=True):
    for c, h in [(((x0 + x1) / 2, y, z1 + l / 2), ((x1 - x0) / 2 + l, .075, l / 2)), ((x0 - l / 2, y, (z0 + z1) / 2), (l / 2, .075, (z1 - z0) / 2)), ((x1 + l / 2, y, (z0 + z1) / 2), (l / 2, .075, (z1 - z0) / 2))] + ([(((x0 + x1) / 2, y - .02, z0 - l / 2), ((x1 - x0) / 2 + l, .10, l / 2))] if bawah else []): baru(kotak(c, h, b, .004))
def meja(p, u, tinggi, b, kaki=.03):
    r = kosong('meja', p); baru(kotak((0, 0, tinggi - .014), (u[0], u[1], .014), b, .006), induk=r); baru(kotak((0, 0, tinggi - .055), (u[0] - .05, u[1] - .05, .028), b, .003), induk=r)
    for x in (-1, 1):
        for y in (-1, 1): baru(kotak((x * (u[0] - .06), y * (u[1] - .06), tinggi / 2 - .015), (kaki, kaki, tinggi / 2 - .015), b, .005), induk=r)
    return r
def bola_bunga(P, r, b, benih=1):
    """Rangkaian bunga: banyak kelopak kecil di titik P."""
    g = random.Random(benih); V, F = [], []
    for c in P:
        c = Vector(c); n = 9; m = r * g.uniform(.75, 1.2); a0 = g.uniform(0, 6)
        for l, (jr, tg) in enumerate([(1, 0), (.72, .35), (.42, .6)]):
            for i in range(n - 2 * l):
                a = a0 + l + 2 * math.pi * i / (n - 2 * l); d = Vector((math.cos(a), 0, math.sin(a))); e = Vector((-math.sin(a), 0, math.cos(a))); k = len(V); y = Vector((0, -m * tg, 0))
                V += [c + y, c + y + d * m * jr * .6 + e * m * .30 * jr - Vector((0, m * .12, 0)), c + y + d * m * jr - Vector((0, m * .26, 0)), c + y + d * m * jr * .6 - e * m * .30 * jr - Vector((0, m * .12, 0))]; F.append((k, k + 1, k + 2, k + 3))
    return baru(jaring(V, F, b, True, 80))
class Gerak:
    """Benda yang berpindah: k(t, d, p=(x, y, z), putar=(x, y, z))."""
    def __init__(s, o, p=(0, 0, 0), putar=(0, 0, 0)): s.o, s.p, s.q = o, Jalur(tuple(map(float, p))), Jalur(tuple(map(float, putar)))
    def k(s, t, d, p=None, putar=None):
        if p: s.p.k(t, d, tuple(map(float, p)))
        if putar: s.q.k(t, d, tuple(map(float, putar)))
        return s
    def atur(s, t): s.o.location = s.p(t); s.o.rotation_euler = [R(i) for i in s.q(t)]
