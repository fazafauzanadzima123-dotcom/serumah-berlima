"""Dua belas warga Kampung Rukun Jaya gaya balok. buat(id) mengembalikan tokoh; barang() dipanggil setelah pose diatur."""
import bpy, numpy as np, math
from mathutils import Matrix, Vector
from tokoh import jaring, ke_bl, bahan, smin, smax, ss, ell, kap, lin, isi
from balok import Balok, UKURAN, kotak, kotak2, elips, motif, kain, KULIT

def m_bunga(bg, fg, tengah='#e0a040'):
    def f(u, v):
        c = np.zeros(u.shape + (3,)) + lin(bg)
        for cx, cy, r0 in ((.25, .25, .3), (.75, .75, 1.1)):
            L = np.hypot(u - cx, v - cy); t = np.arctan2(v - cy, u - cx) + r0; p = .125 * (.55 + .45 * np.abs(np.cos(t * 2.5)) ** .7)
            for w, q, e in ((fg, p, .006), (tengah, .034, .005)): c = c + (lin(w) - c) * (1 - ss(q - e, q + e, L))[..., None]
        return c
    return f
def m_batik(bg, fg):
    def f(u, v):
        c = np.zeros(u.shape + (3,)) + lin(bg)
        for cx, cy, s in ((.25, .25, 1), (.75, .75, -1)):
            a, b = (u - cx) * .8 + s * (v - cy) * .6, -s * (u - cx) * .6 + (v - cy) * .8; L = np.hypot(a / .10, b / .19)
            c = c + (lin(fg) - c) * (ss(.72, .78, L) * (1 - ss(.97, 1.03, L)) + 1 - ss(.26, .32, L))[..., None]
        for cx, cy in ((.75, .25), (.25, .75)): c = c + (lin(fg) - c) * (1 - ss(.028, .036, np.hypot(u - cx, v - cy)))[..., None]
        return c
    return f
def m_kotak(bg, fg):
    return lambda u, v: lin(bg) + (lin(fg) - lin(bg)) * ((ss(-.05, .05, np.sin(u * 6.2832)) + ss(-.05, .05, np.sin(v * 6.2832))) * .5)[..., None]
def m_garis(bg, fg):
    return lambda u, v: lin(bg) + (lin(fg) - lin(bg)) * ss(.25, .35, np.sin(v * 6.2832))[..., None]

_u = lambda P, B, w, d, K, a, L, mata=.075, alis=.0115: dict(P=P, B=B, w=w, d=d, K=K, a=a, L=L, mata=mata, alis=alis)
WARGA = {
 'sum': dict(nama='Bu Sum', ket='50 th, pemilik warung', sifat='Tahu semua kabar, sebelum kejadian', u=_u(.41, .90, .200, .150, (.195, .190, .172), .063, .42, .074, .010), baju=('bunga', '#d9776a', '#ffe3cf'), rok='#7a5a86', hijab=('#4f8f8b', '#2f625f'), celemek='#f3e3bd', sandal='#c25b4a'),
 'rt': dict(nama='Pak RT Gunawan', ket='55 th, ketua RT', sifat='Semua masalah dijadikan rapat', u=_u(.46, .98, .210, .155, (.200, .200, .175), .066, .45, .077, .013), baju=('batik', '#7a4a2b', '#e7bf7d'), pendekL=True, celana='#3d3a3c', peci='#1f1c1e', rambut='#4a4442', gaya='pendek', kumis=.8, sepatu='#33241c'),
 'hasan': dict(nama='Pak Hasan', ket='62 th, tukang jam', sifat='Irit bicara, pandai menyimpan rahasia', u=_u(.46, .95, .170, .125, (.190, .195, .170), .055, .43, .073, .011), baju='#f0e6d2', rompi='#6f7f5c', celana='#6b5a48', rambut='#d8d4cc', gaya='belakang', jenggot=True, kacamata='#b98a35', keriput=True, sepatu='#5a3b28'),
 'dimas': dict(nama='Dimas', ket='17 th, sahabat Bimo', sifat='Idenya banyak, yang berguna sedikit', u=_u(.45, .93, .172, .125, (.190, .195, .170), .057, .43, .074, .012), baju='#3f7fb0', pendekL=True, nomor=True, celana='#2f3b52', pendek=True, rambut='#2b2320', gaya='keriting', kulit='#dc9a69', sepatu='#f2efe8'),
 'ijah': dict(nama='Nenek Ijah', ket='74 th, tetangga sebelah', sifat='Kurang dengar, sering salah paham', u=_u(.36, .80, .170, .130, (.185, .180, .165), .054, .38, .071, .0095), baju=('bunga', '#b9d3b0', '#fdfbf2'), rok=('batik', '#6b4a35', '#d9b27a'), rambut='#dedad2', alis='#aaa397', gaya='sanggul', keriput=True, sandal='#6b4630'),
 'asep': dict(nama='Mang Asep', ket='38 th, tukang bakso', sifat='Selalu lewat di saat paling tegang', u=_u(.45, .94, .188, .140, (.195, .195, .172), .061, .44, .075, .012), baju='#e9b44c', pendekL=True, celana='#5a6b7d', topi='#b8493a', rambut='#2b2320', gaya='pendek', kumis=.85, handuk='#f6f1e6', kulit='#dc9a69', sandal='#3e6b52'),
 'ucup': dict(nama='Ucup', ket='7 th, teman Cici', sifat='Percaya semua omongan Cici', u=_u(.27, .60, .138, .105, (.175, .172, .155), .046, .29, .069, .010), baju=('garis', '#fff3d9', '#6fae96'), pendekL=True, celana='#b8493a', pendek=True, rambut='#2b2320', gaya='mangkuk', sepatu='#4b7fa0'),
 'eti': dict(nama='Mak Eti', ket='52 th, penjual sayur', sifat='Tidak pernah kalah menawar', u=_u(.40, .88, .205, .155, (.195, .190, .172), .064, .42, .074, .011), baju='#e6a13c', rok=('batik', '#4f6a5a', '#cfe0b0'), hijab=('#b8493a', '#7d2c22'), sandal='#5a3b28'),
 'ratna': dict(nama='Bu Ratna', ket='40 th, guru Bimo', sifat='Hafal semua alasan murid', u=_u(.46, .94, .168, .122, (.185, .185, .165), .054, .43, .071, .0095), baju='#7f93b8', rok='#4a5570', hijab=('#f0e2cf', '#c9b394'), kacamata='#5a3b28', sepatu='#33241c'),
 'jali': dict(nama='Bang Jali', ket='35 th, montir', sifat='Selesai diservis, bunyinya bertambah', u=_u(.47, .98, .200, .145, (.200, .200, .175), .066, .45, .077, .014), baju='#5f7fa8', pendekL=True, celana='#3f5470', topi='#33302f', rambut='#2b2320', gaya='pendek', jenggot=True, kulit='#dc9a69', sepatu='#33241c'),
 'yudha': dict(nama='Mas Yudha', ket='21 th, anak kos', sifat='Uang habis sejak tanggal lima', u=_u(.49, .99, .165, .118, (.185, .195, .165), .053, .45, .071, .011), baju=('kotak', '#6f5f8a', '#a99bc4'), celana='#8a7f6a', rambut='#2b2320', gaya='keriting', kacamata='#33302f', sandal='#3e6b52'),
 'raka': dict(nama='Raka', ket='17 th, saingan Bimo', sifat='Selalu selangkah di depan Bimo', u=_u(.48, .97, .172, .122, (.190, .195, .168), .056, .44, .074, .012), baju='#fffaf0', pendekL=True, rompi='#b8493a', celana='#33302f', rambut='#5a3a26', gaya='jambul', sepatu='#fffaf0')}
UKURAN.update({k: v['u'] for k, v in WARGA.items()})

class Warga(Balok):
    def __init__(s, id):
        d = s.d = WARGA[id]; s.kulit = d.get('kulit', KULIT); s.warna_rambut = d.get('rambut', '#231a17'); s.warna_alis = d.get('alis', s.warna_rambut if id != 'hasan' else '#aaa397')
        s.kumisan = 'kumis' in d; s.telinga = 'hijab' not in d; super().__init__(id)
    def bhn(s, w, u=.17):
        if isinstance(w, str): return kain('kain ' + w, w)
        return motif(' '.join(w), dict(bunga=m_bunga, batik=m_batik, kotak=m_kotak, garis=m_garis)[w[0]](*w[1:]), .11 if w[0] == 'garis' else u)
    def susun(s):
        d, u = s.d, s.u; w, t, P, B = u['w'], u['d'], u['P'], u['B']; b = s.bhn(d['baju']); c = (0, (P + B) / 2 - .010, 0)
        s.blok('baju', 'badan', c, (w, (B - P) / 2 + .022, t), .055, b); s.lengan(b, s.kl if d.get('pendekL') else b)
        if 'hijab' not in d: s.blok('kerah', 'badan', (0, B - .004, .004), (.088, .020, .084), .018, b, res=.005)
        if 'rok' in d: s.poros('rok', (0, P, 0), 'badan'); s.blok('rok', 'rok', (0, (.075 + P + .02) / 2, 0), (w + .006, (P - .055) / 2, t + .006), .035, s.bhn(d['rok']), -.05); kaki = .12
        else: kaki = .25 * P / .45 if d.get('pendek') else .085; s.kaki(s.bhn(d['celana']), kaki)
        sol = s.bhn('#f1ebe0' if s.id in ('ucup', 'dimas', 'raka') else '#6d5140')
        if 'sandal' in d: k = s.bhn(d['sandal']); s.alas('sandal', k, k, kaki)
        else: s.alas('sepatu', s.bhn(d['sepatu']), sol, kaki)
        if 'rompi' in d:
            h = (w + .012, (B - P) / 2 + .020, t + .012); s.bagian('rompi', 'badan', lambda x, y, z: smax(smax(kotak(c, h, .05)(x, y, z), -np.maximum(np.abs(x) - .040 - .035 * ss(B - .25, B, y), -z), .012), -elips(np.abs(x) - w - .02, y - B + .07, .05, .13), .01), c, h, s.bhn(d['rompi']))
        if 'celemek' in d: q = s.bhn(d['celemek']); s.blok('celemek', 'badan', (0, P + .02, t * .5 + .004), (w * .80, .215, t * .5 + .012), .02, q, res=.006); s.blok('ikat', 'badan', (0, P + .13, 0), (w + .008, .014, t + .012), .010, q, res=.005)
        if 'nomor' in d:
            z = t + .001; s.bagian('nomor', 'badan', lambda x, y, v: np.minimum(kap(x, y, v, (-.040, B - .13, z), (.040, B - .13, z), .011), kap(x, y, v, (.040, B - .13, z), (-.010, B - .25, z), .011)), (0, B - .19, z), (.06, .08, .014), kain('nomor', '#f4efe4'), .004)
        if 'handuk' in d:
            q = s.bhn(d['handuk']); s.blok('handuk', 'badan', (0, B - .002, .0), (.118, .026, .112), .024, q, res=.005)
            for g in (1, -1): s.blok('handuk', 'badan', (g * .075, B - .085, t + .006), (.030, .095, .012), .011, q, res=.005)
        if 'hijab' in d: s.jilbab(*[s.bhn(i) for i in d['hijab']])
        if 'gaya' in d: getattr(s, 'r_' + d['gaya'])()
        if 'kumis' in d: s.kumis(d['kumis'])
        y0, z, K = s.Hc, s.zm, u['K']
        if 'jenggot' in d: s.bagian('jenggot', 'kepala', lambda x, y, v: smax(kotak((0, y0 - K[1] + .028, z - .022), (.050, .040, .034), .026)(x, y, v), y - (y0 - K[1] + .054), .008), (0, y0 - K[1] + .03, z - .02), (.055, .045, .04), s.ram, .005)
        if 'peci' in d: s.blok('peci', 'kepala', (0, y0 + K[1] * .92, -.006), (K[0] + .012, .075, K[2] + .012), .035, s.bhn(d['peci']), -.03)
        if 'topi' in d:
            q = s.bhn(d['topi']); k = kotak((0, y0 + .012, -.004), np.array(K) + .024, .105); s.bagian('topi', 'kepala', lambda x, y, v: smax(k(x, y, v), y0 + .098 - y, .012), (0, y0 + .1, 0), (K[0] + .03, .13, K[2] + .03), q)
            s.blok('lidah topi', 'kepala', (0, y0 + .108, z + .062), (K[0] * .70, .011, .070), .010, q, res=.005); s.blok('kancing topi', 'kepala', (0, y0 + K[1] + .038, 0), (.016, .008, .016), .007, q, res=.004)
        if 'keriput' in d:
            q = kain('keriput', '#c98a5c')
            for g in (1, -1): s.bagian('keriput', 'kepala', lambda x, y, v: np.minimum(kap(x, y, v, (g * .070, y0 - .062, z), (g * .080, y0 - .096, z), .0024), kap(x, y, v, (g * (u['mata'] + .030), y0 - .046, z), (g * (u['mata'] + .046), y0 - .040, z), .0022)), (g * .09, y0 - .07, z), (.05, .04, .004), q, .0022)
        if 'kacamata' in d: s.kacamata(d['kacamata'])
    # ---- potongan rambut ----
    def r_pendek(s): s.rambut(.012, s.potongan(lambda x: .125 + 0 * x, .025), alur=.0025, jarak=.03)
    def r_mangkuk(s): s.rambut(.024, s.potongan(lambda x: .092 + .010 * np.abs(np.sin(np.pi * x / .05)), .035, -.11), alur=.0040, jarak=.05, miring=.0)
    def r_belakang(s): z, k = s.zm, s.u['K'][1]; s.rambut(.018, s.potongan(lambda x: .150 - .040 * ss(.09, .18, np.abs(x)), .02), [((-.10, k - .02, z - .05), (.10, k - .02, z - .05), .040, .040)], alur=.0040, jarak=.036, miring=.1)
    def r_jambul(s):
        z, k = s.zm, s.u['K'][1]; s.rambut(.018, s.potongan(lambda x: .135 - .035 * ss(.08, .18, np.abs(x)), .03), [((-.115, k - .025, z - .030), (.02, k + .018, z - .012), .044, .052), ((.02, k + .018, z - .012), (.125, k - .010, z - .035), .052, .036)], alur=.0050, jarak=.042, miring=.7)
    def r_keriting(s):
        K = s.u['K']; g = np.random.default_rng(3); h = [((x, K[1] + .012 - .25 * abs(x) + g.uniform(-.006, .006), z), (x + .004, K[1] + .016 - .25 * abs(x), z + .004), .043, .043) for x in (-.14, -.07, 0, .07, .14) for z in (-.10, -.03, .04, .11)] + [((x, K[1] - .045, K[2] - .004), (x + .003, K[1] - .043, K[2] - .002), .038, .038) for x in (-.135, -.068, 0, .068, .135)]
        s.rambut(.014, s.potongan(lambda x: .128 + 0 * x, .03), h, alur=0)
    def r_sanggul(s):
        K = s.u['K']; z = K[2]; s.rambut(.020, s.potongan(lambda x: .140 - .072 * ss(.0, .17, np.abs(x)), -.01), [((q * .02, K[1] - .025, z - .030), (q * .150, .085, z - .035), .034, .030) for q in (1, -1)], alur=.0035, jarak=.034, miring=0)
        s.bagian('sanggul', 'kepala', lambda x, y, v: ell(x, y, v, (0, s.Hc + K[1] + .045, -.04), (.075, .058, .070)) + .003 * (1 - np.abs(np.sin((x * .8 + y) * 90))) ** 2, (0, s.Hc + K[1] + .045, -.04), (.08, .065, .075), s.ram, .0055)
    # ---- barang di tangan; bentuk dalam meter dari telapak tangan ----
    def pegang(s, S, bagian, geser=(0, 0, 0), putar=0):
        bpy.context.view_layer.update(); T = s.p['tangan.' + S]; o = bpy.data.objects.new(f'{s.id}.barang', None); bpy.context.scene.collection.objects.link(o)
        p = T.matrix_world @ Vector(ke_bl(np.array([0, -.03, 0]))); o.parent = T; o.matrix_world = Matrix.Translation(p + Vector(ke_bl(np.array(geser, float)))) @ Matrix.Rotation(math.radians(putar), 4, 'Y')
        for f, c, h, b in bagian:
            c, h = np.array(c, float), np.array(h, float) + .016; P, F = isi(f, c - h, c + h, .004); m = jaring('barang', P, F, b); m.parent = o; bpy.context.scene.collection.objects.link(m)
        return o
    def barang(s):
        kay, put = kain('kayu', '#8a5633'), kain('putih barang', '#fbf6ec'); kt = lambda c, h, r, w: (kotak(c, h, r), c, h, kain('barang ' + w, w)); km = lambda A, B, r, b, q=None: (lambda x, y, z: kap(x, y, z, A, B, r, q), (np.array(A) + B) / 2, np.abs(np.subtract(B, A)) / 2 + max(r, q or 0), b)
        el = lambda c, r, b: (lambda x, y, z: ell(x, y, z, c, r), c, r, b)
        if s.id == 'sum': s.pegang('R', [km((0, -.16, 0), (0, .16, 0), .012, kay)] + [km((0, .16, 0), (i * .026, .34, 0), .009, kain('lidi', '#e0b257'), .006) for i in range(-3, 4)], (0, 0, .03), -14)
        if s.id == 'rt': s.pegang('L', [kt((0, .09, 0), (.095, .125, .009), .008, '#4f7fa8'), kt((0, .083, .011), (.080, .105, .004), .003, '#fbf6ec'), kt((0, .205, .012), (.030, .012, .008), .006, '#b9bdc0')] + [km((-.055, .15 - i * .035, .016), (.055 - .03 * (i % 2), .15 - i * .035, .016), .0035, kain('tulisan', '#9a8f86')) for i in range(4)], (-.02, 0, .055), -6)
        if s.id == 'hasan': s.pegang('L', [(lambda x, y, z: np.maximum(np.hypot(x, y - .085) - .050, np.abs(z) - .012) - .004, (0, .085, 0), (.056, .056, .018), bahan('emas', '#d8a93f', .35, spek=.6)), (lambda x, y, z: np.maximum(np.hypot(x, y - .085) - .038, np.abs(z - .015) - .004) - .002, (0, .085, .015), (.042, .042, .008), put), km((0, .085, .023), (0, .112, .023), .0035, kay), km((0, .085, .023), (.018, .085, .023), .0035, kay)], (0, 0, .045))
        if s.id == 'dimas':
            h = bahan('hitam bola', '#33302f', .5); s.pegang('L', [el((0, 0, 0), (.105, .105, .105), bahan('putih bola', '#f7f3ea', .45))] + [el(tuple(np.array(v) / np.linalg.norm(v) * .092), (.030, .030, .030), h) for v in ((0, .1, 1), (.9, .5, .4), (-.9, .5, .4), (.6, -.8, .5), (-.6, -.8, .5), (0, 1, -.1))], (.0, .10, .055))
        if s.id == 'ijah': s.pegang('R', [km((0, -.462, 0), (0, .045, 0), .013, kay), km((0, .045, 0), (0, .055, -.05), .014, kay)], (0, .0, .045))
        if s.id == 'asep': s.pegang('L', [(lambda x, y, z: smax(kotak((0, .075, 0), (.085, .050, .085), .03, .28)(x, y, z), -ell(x, y, z, (0, .135, 0), (.088, .050, .088)), .006), (0, .075, 0), (.11, .055, .11), put)] + [el((a, .112, b), (.030, .028, .030), kain('bakso', '#a9795a')) for a, b in ((-.034, .02), (.034, .025), (0, -.03))], (-.05, .01, .04))
        if s.id == 'eti': s.pegang('L', [(lambda x, y, z: smax(kotak((0, .07, 0), (.115, .060, .090), .025, .15)(x, y, z), -kotak((0, .14, 0), (.105, .045, .080), .02)(x, y, z), .006), (0, .07, 0), (.14, .065, .11), kain('anyaman', '#cf9a58'))] + [el((a, .135, b), r, kain('sayur ' + w, w)) for a, b, r, w in ((-.065, .02, (.045, .05, .045), '#7ea35b'), (.030, .035, (.038, .036, .038), '#e8553f'), (.075, .0, (.034, .06, .034), '#7ea35b'), (-.005, -.03, (.038, .055, .036), '#f2b33d'))], (-.09, .0, .05))
        if s.id == 'ratna': s.pegang('L', [kt((i * .006, .035 + i * .043, 0), (.105, .020, .078), .006, w) for i, w in enumerate(('#c2473a', '#e9b44c', '#4f8f8b'))], (-.07, .0, .05))
        if s.id == 'jali':
            a = bahan('besi', '#aab2b6', .35, spek=.6); s.pegang('L', [km((0, -.06, 0), (0, .15, 0), .015, a), (lambda x, y, z: smax(np.hypot(np.hypot(x, y - .185) - .034, z) - .016, -kotak((0, .225, 0), (.017, .035, .05), .004)(x, y, z), .004), (0, .185, 0), (.055, .055, .02), a)], (0, 0, .045), 10)
        if s.id == 'yudha': s.pegang('L', [kt((0, .075, 0), (.050, .070, .050), .018, '#f2b33d'), kt((0, .145, 0), (.054, .007, .054), .006, '#fbf6ec'), km((.005, .14, 0), (.032, .225, 0), .006, kain('sedotan', '#e0674f'))], (0, 0, .055))
def buat(id): return Warga(id) if id in WARGA else Balok(id)
