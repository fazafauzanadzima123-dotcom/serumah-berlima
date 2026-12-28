"""Benda tambahan untuk Part 3: surat Rini, payung, pagar, buku dongeng, selimut, air mata, tetesan genting. Muka benda menghadap -Y."""
from properti2 import *

def surat_rini():
    """Surat anak kelas dua di kertas bergaris."""
    r = kosong('surat rini'); baru(kotak((0, 0, 0), (.088, .0006, .105), kertas('#f7f1de'), .0003, 1), induk=r); g = bahan('garis buku', '#9fc3dc', .9); f = bpy.data.fonts.load(HURUF, check_existing=True) if os.path.exists(HURUF) else None; rng = random.Random(9)
    for i in range(7): baru(kotak((0, -.0007, .066 - .0262 * i), (.082, .0001, .0003), g, 0), induk=r)
    for isi_, z, w in (('Aku tahu Ayah', .076, '#2f5fa8'), ('nggak bisa baca.', .050, '#2f5fa8'), ('Nggak apa-apa.', .024, '#c8372d'), ('Nanti aku', -.002, '#2e8147'), ('yang bacain.', -.028, '#2e8147'), ('Rini', -.062, '#8a4fa8')):
        o = tulisan(isi_, .0215 if isi_ != 'Rini' else .024, bahan('krayon ' + w, w, .8), .00008); o.data.align_x = 'LEFT'
        if f: o.data.font = f
        baru(o, (-.076 if isi_ != 'Rini' else .020, -.0009, z + rng.uniform(-.001, .001)), (0, rng.uniform(-1.5, 1.5), 0), r)
    # gambar ayah dan anak bergandengan
    gb = lambda L, w: baru(kawat([[(a, -.0010, c) for a, c in L]], .00060, bahan('krayon ' + w, w, .8)), induk=r); lk = lambda x, z, u: [(x + u * math.cos(a), z + u * math.sin(a)) for a in np.linspace(0, 6.4, 30)]
    for x, k, w in ((-.052, 1., '#2f5fa8'), (-.020, .68, '#c8372d')): z0 = -.094; gb(lk(x, z0 + .040 * k, .0075 * k + .001), w); gb([(x, z0 + .031 * k), (x, z0 + .012 * k)], w); gb([(x - .006 * k, z0), (x, z0 + .012 * k), (x + .006 * k, z0)], w)
    gb([(-.062, -.074), (-.052, -.070), (-.036, -.077), (-.020, -.076), (-.012, -.081)], '#2e8147'); return r

def payung(w='#d8433a', w2='#f2b632'):
    """Payung terbuka. Titik asal di genggaman; kain di atas (+Z)."""
    r = kosong('payung'); kr = bahan('krom', '#d6d7d8', .12, 1.); baru(kawat([[(0, 0, .02), (0, 0, .90)]], .0055, kr), induk=r); baru(kawat([lengkung([(0, 0, .05), (0, 0, -.06), (0, -.025, -.095), (0, -.05, -.07)])], .011, bahan('gagang payung', '#4a2a16', .35, lapis=.4)), induk=r)
    n = 8; kain_ = [G.kain('kain payung ' + c, c, 'cotton_jersey', 4, .2, kilau=.4) for c in (w, w2)]
    for i in range(n):
        P = []; m = 7
        for j in range(m + 1):
            for k in range(7):
                u = j / m; a = (i + k / 6) * 2 * math.pi / n; s = .50 * u * (1 - .07 * math.sin(math.pi * k / 6) * u); P.append((s * math.cos(a), s * math.sin(a), .86 - .21 * u ** 1.8 + .012 * u * math.sin(math.pi * k / 6)))
        baru(jaring(P, [(7 * j + k, 7 * j + k + 1, 7 * j + k + 8, 7 * j + k + 7) for j in range(m) for k in range(6)], kain_[i % 2 if i % 4 == 0 else 0], True, 60), induk=r)
        a = i * 2 * math.pi / n; baru(kawat([lengkung([(.50 * u * math.cos(a), .50 * u * math.sin(a), .855 - .21 * u ** 1.8) for u in (.02, .3, .6, .85, 1.)])], .0022, kr), induk=r)
    baru(kawat([[(0, 0, .85), (0, 0, .91)]], .006, kr), induk=r); return r

def pagar(x0, x1, y, b, tinggi=.85):
    """Pagar kayu: bilah tegak berujung runcing dan dua palang."""
    for z in (.25, .62): baru(kotak(((x0 + x1) / 2, y + .02, z), ((x1 - x0) / 2, .015, .030), b, .004))
    n = max(1, int((x1 - x0) / .13))
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; baru(kotak((x, y, tinggi / 2), (.040, .012, tinggi / 2), b, .004)); baru(jaring([(x - .04, y - .012, tinggi), (x + .04, y - .012, tinggi), (x, y - .012, tinggi + .055), (x - .04, y + .012, tinggi), (x + .04, y + .012, tinggi), (x, y + .012, tinggi + .055)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], b, False))

def buku_dongeng():
    """Buku dongeng Kancil. Sampul ke -Y, halaman ke +Y. Mengembalikan (buku, atur(sudut)): 0 = rebah terbuka, 88 = tertutup."""
    r = kosong('dongeng'); s = bahan('sampul dongeng', '#2f8a57', .45, lapis=.3); k = kertas('#f6f0df'); E = []; ck, kn, hj, pt = (bahan('cetak ' + w, w, .6) for w in ('#a8642c', '#f3d9a8', '#7fbf4a', '#fff6dc'))
    baru(kotak((0, -.004, 0), (.006, .003, .115), bahan('punggung buku', '#c23a2e', .5), .001), induk=r)
    for q in (1, -1):
        e = kosong('sisi', induk=r); baru(kotak((q * .088, 0, 0), (.088, .0018, .115), s, .001), induk=e); baru(kotak((q * .084, .0065, 0), (.082, .0045, .110), k, .001), induk=e); E.append(e)
        for i in range(6): baru(kotak((q * .084, .0113, .070 - .024 * i), (.060, .0001, .0016), tinta('#55504a'), 0), induk=e)
    d = E[0]; kw = lambda c, h, b, t=.0: baru(kotak(c, h, b, t), induk=d)     # sampul depan: sisi +X, terbaca dari -Y
    baru(kotak((.088, -.0022, -.022), (.074, .0004, .062), pt, 0), induk=d); teks('KANCIL', .036, bahan('huruf dongeng', '#ffd84a', .4), (.088, -.0024, .082), induk=d, huruf=HURUF); teks('Mencuri Timun', .0175, pt, (.088, -.0024, .055), induk=d, huruf=HURUF)
    for c, h in (((.080, -.0032, -.020), (.030, .0008, .017)), ((.112, -.0034, .006), (.012, .0008, .012)), ((.104, -.0033, -.006), (.008, .0008, .014)), ((.108, -.0032, .023), (.003, .0008, .009)), ((.116, -.0032, .023), (.003, .0008, .009)), ((.124, -.0034, .002), (.006, .0008, .005))): kw(c, h, ck, .0007)
    for x in (.058, .068, .094, .102): kw((x, -.0031, -.048), (.0033, .0006, .014), ck)
    kw((.080, -.0041, -.030), (.022, .0003, .006), kn); kw((.114, -.0044, .009), (.0018, .0002, .0025), tinta())
    for x, z, a in ((.036, -.064, 20), (.052, -.070, -12), (.130, -.066, 14)): o = kotak((0, 0, 0), (.013, .0008, .0045), hj, .0007); baru(o, (x, -.0032, z), (0, a, 0), d)
    def atur(a): E[0].rotation_euler.z, E[1].rotation_euler.z = R(a), R(-a)
    return r, atur

def selimut(orang, z0, x0, x1, y0, y1, b):
    """Selimut di atas pangkuan. orang: [(x, y panggul, setengah lebar, tinggi pangkuan)]; y0 = tepi depan kasur."""
    nx, ny = 110, 64; P = []; hl = lambda p: halus(max(0., min(1., p)))
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * max(0, (v - .30) / .70); h = 0
            for a, c, w, t in orang: fx = hl((w + .10 - abs(x - a)) / .13); fy = hl((y - (c - .95)) / .60) if y < c else 1.; h = (h ** 4 + (t * fx * fy) ** 4) ** .25
            z = z0 + .035 + h + .006 * math.sin(x * 23 + 3 * math.sin(y * 7)) * math.sin(y * 17 + x * 4)
            if v < .30: k = 1 - v / .30; z -= (z0 * .72) * k; y -= .035 * math.sin(min(1, k * 3) * math.pi / 2) + .014 * math.sin(x * 26) * k
            P.append((x, y, z))
    return baru(jaring(P, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], b, True, 80))

def air_mata(p, waktu_):
    """Air mata di kedua pipi. waktu_: [(mulai, lama turun, hilang)]. Mengembalikan f(t)."""
    t = p.t; s = t.u['K'][0] / .150; b = bahan('air mata', '#e9f4ff', .02, lapis=1., alfa=.55); O = [baru(bubut([(0, -.011), (.0055, -.008), (.0070, -.003), (.0045, .004), (.0012, .012), (0, .014)], b, 20), induk=t.p['kepala'], skala=(1, .55, 1)) for _ in (1, -1)]
    def f(w):
        a = next(((m, d, h) for m, d, h in waktu_ if m <= w < h), None)
        for o, q in zip(O, (1, -1)):
            o.hide_render = a is None
            if a: u = halus((w - a[0] - (.35 if q < 0 else 0)) / a[1]); o.location = (q * (t.u['mata'] + .004) , -t.zm - .001 + .004 * u, t.Hc - t.u['B'] - .036 * s - .042 * s * u); o.scale = (min(1, .3 + 3 * u), .55 * min(1, .3 + 3 * u), min(1, .3 + 3 * u))
    return f

def tetesan(x0, x1, y, z0, z1, n=9):
    """Air hujan sisa yang menetes dari tepi genting. Mengembalikan f(t)."""
    b = bahan('air hujan', '#dfeeff', .03, lapis=1., alfa=.6); g = random.Random(2); D = [(baru(bubut([(0, -.010), (.006, -.006), (.0065, 0), (.0025, .011), (0, .020)], b, 16)), x0 + (x1 - x0) * (i + g.uniform(.2, .8)) / n, g.uniform(1.5, 3.4), g.uniform(0, 3)) for i in range(n)]; T = math.sqrt((z0 - z1) / 4.9)
    def f(t):
        for o, x, P, a in D: u = (t + a) % P; o.hide_render = u > T; o.location = (x, y, z0 - 4.9 * u * u); o.scale = (.6,) * 3
    return f
