"""Keluarga Serumah Berlima gaya balok halus (desain sendiri, bukan aset gim mana pun).

Ukuran dalam meter: x = kiri tokoh, y = atas, z = depan; diubah ke sumbu Blender saat jaring dibuat.
Tiap bagian menempel ke sebuah poros (empty), jadi gerak = memutar poros.
"""
import bpy, numpy as np, math
from tokoh import isi, jaring, ke_bl, bahan, gambar, smin, smax, ss, ell, kap, lin, _bunga, _sarung, _garis, _denim

KULIT = '#efaa75'
# P pinggul, B bahu, w/d setengah lebar/tebal badan, K setengah ukuran kepala, a setengah lebar lengan, L panjang lengan
UKURAN = {
 'darto': dict(P=.44, B=.98, w=.235, d=.165, K=(.225, .215, .19), a=.072, L=.47, mata=.080, alis=.0155),
 'yati': dict(P=.40, B=.88, w=.190, d=.140, K=(.195, .190, .172), a=.062, L=.42, mata=.074, alis=.0100),
 'rini': dict(P=.47, B=.96, w=.165, d=.120, K=(.185, .185, .165), a=.054, L=.43, mata=.071, alis=.0090),
 'bimo': dict(P=.44, B=.92, w=.182, d=.128, K=(.195, .195, .172), a=.060, L=.43, mata=.076, alis=.0125),
 'cici': dict(P=.25, B=.57, w=.135, d=.102, K=(.175, .172, .155), a=.045, L=.28, mata=.068, alis=.0090)}

def kotak(c, h, r, lancip=0.):
    """Balok bersudut tumpul; lancip > 0 berarti atas lebih lebar."""
    def f(x, y, z):
        k = 1 + lancip * (y - c[1]) / h[1]
        q = [np.abs(x - c[0]) / k - h[0] + r, np.abs(y - c[1]) - h[1] + r, np.abs(z - c[2]) / k - h[2] + r]
        return np.sqrt(sum(np.maximum(i, 0) ** 2 for i in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
    return f
def kotak2(u, v, a, b, r):
    p, q = np.abs(u) - a + r, np.abs(v) - b + r
    return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r
def elips(u, v, a, b): return (np.hypot(u / a, v / b) - 1) * min(a, b)

def motif(nama, f, ukuran, w=512, h=512):
    """Kain bermotif yang diproyeksikan ke sisi balok, jadi motif lurus di semua sisi."""
    m = bahan(nama, gambar=gambar(nama, f, w, h), kasar=.85, spek=.15); n, l = m.node_tree.nodes, m.node_tree.links
    t = next(i for i in n if i.type == 'TEX_IMAGE')
    if t.projection != 'BOX':
        t.projection = 'BOX'; t.projection_blend = .08; c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (1 / ukuran,) * 3
        l.new(c.outputs['Object'], g.inputs['Vector']); l.new(g.outputs['Vector'], t.inputs['Vector'])
    return m
def kain(nama, warna): return bahan(nama, warna, .85, spek=.15)

class Balok:
    kulit, warna_rambut, warna_alis = KULIT, '#231a17', '#231a17'
    def __init__(s, id):
        s.id = id; s.kumisan = getattr(s, 'kumisan', id == 'darto'); s.telinga = getattr(s, 'telinga', id in ('darto', 'bimo')); s.u = UKURAN[id]; s.p = {}; s.pos = {}; u = s.u
        s.Hc = u['B'] + u['K'][1] - .004 + u.get('leher', 0); s.zm = u['K'][2]
        s.R = s.poros('akar', (0, 0, 0)); s.poros('badan', (0, u['P'], 0), 'akar'); s.poros('kepala', (0, u['B'], 0), 'badan')
        for S, q in (('L', 1), ('R', -1)):
            x = q * (u['w'] + u['a'] + .004); s.poros('lengan.' + S, (x, u['B'] - .06, 0), 'badan'); s.poros('siku.' + S, (x, u['B'] - u['L'] * .47, 0), 'lengan.' + S)
            s.poros('tangan.' + S, (x, u['B'] - u['L'] * .88, 0), 'siku.' + S); s.poros('paha.' + S, (q * u['w'] * .5, u['P'], 0), 'akar')
        s.muka(); s.susun()
    def susun(s): getattr(s, s.id)()
    # ---- alat ----
    def poros(s, n, p, induk=None):
        o = bpy.data.objects.new(f'{s.id}.{n}', None); o.empty_display_size = .04; bpy.context.scene.collection.objects.link(o); s.p[n], s.pos[n] = o, np.array(p, float)
        if induk: o.parent = s.p[induk]; o.location = ke_bl(s.pos[n] - s.pos[induk])
        return o
    def tempel(s, o, n): o.parent = s.p[n]; bpy.context.scene.collection.objects.link(o); return o
    def bagian(s, nama, n, f, c, h, b, res=.0075, warna=None):
        c, h = np.array(c, float), np.array(h, float) + res * 4; P, F = isi(f, c - h, c + h, res)
        return s.tempel(jaring(f'{s.id}.{nama}', P - s.pos[n], F, b, warna=None if warna is None else warna(*P.T)), n)
    def blok(s, nama, n, c, h, r, b, lancip=0., res=.0075): return s.bagian(nama, n, kotak(c, h, r, lancip), c, np.array(h) * (1 + abs(lancip)), b, res)
    def bola(s, nama, n, c, r, b, N=28, M=14):
        a, t = np.meshgrid(np.linspace(0, 2 * np.pi, N, endpoint=False), np.linspace(.02, np.pi - .02, M)); P = np.stack([np.sin(t) * np.cos(a) * r[0], np.sin(t) * np.sin(a) * r[1], np.cos(t) * r[2]], -1).reshape(-1, 3)
        F = [[j * N + i, (j + 1) * N + i, (j + 1) * N + (i + 1) % N, j * N + (i + 1) % N] for j in range(M - 1) for i in range(N)] + [list(range(N)), list(range((M - 1) * N, M * N))[::-1]]
        return s.tempel(jaring(f'{s.id}.{nama}', P + np.array(c) - s.pos[n], F, b), n)
    # ---- wajah ----
    def muka(s):
        K, y0, z = s.u['K'], s.Hc, s.zm; kl = bahan('kulit balok ' + s.kulit, s.kulit, .6, sss=.12, titik=True, spek=.25)
        def rona(x, y, w):
            m = np.exp(-(((np.abs(x) - K[0] * .62) / .042) ** 2 + ((y - y0 + .062) / .032) ** 2)) * (w > 0) * .5
            return lin(s.kulit) + (lin('#e8795a') - lin(s.kulit)) * m[:, None]
        s.bagian('kepala', 'kepala', kotak((0, y0, 0), K, .095), (0, y0, 0), K, kl, warna=rona); s.kl = bahan('kulit rata ' + s.kulit, s.kulit, .6, sss=.12, spek=.25)
        s.blok('leher', 'badan', (0, s.u['B'] - .01, 0), (.07, .05, .065), .03, s.kl)
        hit, put = bahan('mata hitam', '#120d0b', .12, spek=.6), bahan('mata putih', '#fbf8f2', .3); s.ram = bahan('rambut ' + s.warna_rambut, s.warna_rambut, .62, spek=.25); ram = bahan('rambut ' + s.warna_alis, s.warna_alis, .62, spek=.25)
        for S, q in (('L', 1), ('R', -1)):
            x, y = q * s.u['mata'], y0 + .004; k = K[1] / .19 * 1.13; m = s.poros('mata.' + S, (x, y, z), 'kepala'); s.poros('bola.' + S, (x, y, z), 'mata.' + S)
            s.bola('putih', 'mata.' + S, (x, y, z), (.0290 * k, .0385 * k, .006), put); s.bola('hitam', 'bola.' + S, (x - q * .004, y, z + .003), (.0225 * k, .0335 * k, .006), hit)
            s.bola('kilau', 'bola.' + S, (x - q * .004 + .007, y + .014, z + .0085), (.0070, .0085, .002), bahan('kilau', '#ffffff', .3, pancar=.6))
            t = s.poros('pejam.' + S, (x, y - .006, z), 'kepala'); s.bagian('pejam', 'pejam.' + S, lambda a, b, c: smin(kap(a, b, c, (x - .026, y, z), (x, y - .014, z), .0042), kap(a, b, c, (x, y - .014, z), (x + .026, y, z), .0042), .012), (x, y - .006, z), (.036, .02, .008), bahan('bulu mata', '#1a120f', .9, spek=.0), .0022); t.scale = (0, 0, 0)
            r, ya = s.u['alis'] * .88, y0 + .072 * k; s.poros('alis.' + S, (x, ya, z), 'kepala')
            T = [(x + q * .036 * i, ya + .008 - .013 * (i + .25)**2, z) for i in np.linspace(-1, 1, 7)]; tb = [r * (1 - .35 * max(0, i)) for i in np.linspace(-1, 1, 7)]
            s.bagian('alis', 'alis.' + S, lambda a, b, c: np.minimum.reduce([kap(a, b, c, T[i], T[i + 1], tb[i], tb[i + 1]) for i in range(6)]), (x, ya, z), (.055, .035, .02), ram, .003)
        s.bola('hidung', 'kepala', (0, y0 - .038, z + .006), (.030, .024, .024) if s.kumisan else (.019, .016, .016), s.kl); s.mulut(y0 - (.108 if s.kumisan else .082) * K[1] / .19)
        if s.telinga:
            for q in (1, -1): s.blok('telinga', 'kepala', (q * (K[0] + .012), y0 - .015, -.01), (.026, .046, .030), .022, s.kl, res=.005)
    def mulut(s, y0):
        # (setengah lebar, lengkung, bukaan)
        B = dict(Basis=(.040, .012, 0), A=(.040, .008, .050), E=(.046, .010, .026), O=(.022, .000, .042), datar=(.034, 0, 0), sedih=(.036, -.013, 0), senyum=(.050, .020, 0), teriak=(.054, .014, .074))
        t = np.linspace(-1, 1, 33); n = 9; e = np.linspace(0, 1, n)[:, None]; F = [[j * 33 + i, (j + 1) * 33 + i, (j + 1) * 33 + i + 1, j * 33 + i + 1] for j in range(n - 1) for i in range(32)]
        def bentuk(jenis, w, c, b):
            tp = np.sqrt(np.maximum(1 - t**2, 0)); atas = c * (t**2 - .5); X = w * t * getattr(s, 'lebar_mulut', 1)
            if jenis == 'luar': a, d = atas + .0022 * (.35 + tp), atas - b * tp**.8 - .0022 * (.35 + tp); z = .0010
            elif jenis == 'gigi': a = atas; d = atas - np.minimum(.30 * b, b * tp**.8); X = X * .93; z = .0024 if b else -.004
            else: X = X * .62; d = atas * .4 - b * tp**.5 * .93 - (c * .1); a = d + b * .36 * tp; z = .0018 if b else -.004
            return np.stack([np.tile(X, (n, 1)), y0 + a + (d - a) * e, np.full((n, 33), s.zm + z)], -1).reshape(-1, 3) - s.pos['kepala']
        s.bibir = []
        for jenis, b in (('luar', bahan('mulut', getattr(s, 'warna_mulut', '#6a1f1c'), .7, spek=.1)), ('gigi', bahan('gigi', '#fffaf0', .4)), ('lidah', bahan('lidah', '#e0705f', .6))):
            o = s.tempel(jaring(f'{s.id}.mulut {jenis}', bentuk(jenis, *B['Basis']), F, b), 'kepala')
            for nm, v in B.items():
                k = o.shape_key_add(name=nm)
                if nm != 'Basis': k.data.foreach_set('co', ke_bl(bentuk(jenis, *v)).astype(np.float32).ravel()); k.value = 0
            s.bibir.append(o)
    # ---- badan ----
    def lengan(s, atas, bawah, batas=None):
        """batas: tinggi ujung lengan baju (0..1 dari panjang lengan); kulit di bawahnya."""
        a, L, B = s.u['a'], s.u['L'], s.u['B']; ys, yt = B - L * .47, B - L * .88
        for S, q in (('L', 1), ('R', -1)):
            x = s.pos['lengan.' + S][0]
            s.blok('lengan atas', 'lengan.' + S, (x, (B - .002 + ys - .035) / 2, 0), (a, (B - .002 - ys + .035) / 2, a * 1.06), a * .5, atas)
            s.blok('lengan bawah', 'siku.' + S, (x, (ys + .035 + yt) / 2, 0), (a * .965, (ys + .035 - yt) / 2, a * 1.02), a * .42, bawah)
            r = a * .84; s.bagian('tangan', 'tangan.' + S, lambda p, v, w: smin(kotak((x, yt - .022, 0), (r, .042, r), .026)(p, v, w), kap(p, v, w, (x - q * r * .3, yt - .012, r * .8), (x - q * r * .5, yt - .034, r * 1.25), .015), .014), (x, yt - .022, .01), (r, .046, r * 1.5), s.kl, .005)
    def kaki(s, b, y0, lipat=None):
        w, d, P = s.u['w'], s.u['d'], s.u['P']
        for S, q in (('L', 1), ('R', -1)):
            x = q * w * .5; s.blok('kaki', 'paha.' + S, (x, (y0 + P + .03) / 2, 0), (w * .5 - .003, (P + .03 - y0) / 2, d * .92), .032, b)
            if lipat: s.blok('lipatan', 'paha.' + S, (x, y0 + .018, 0), (w * .5 + .003, .020, d * .92 + .007), .012, lipat, res=.005)
    def alas(s, jenis, b, sol, y0):
        w, d = s.u['w'], s.u['d']
        for S, q in (('L', 1), ('R', -1)):
            x, n = q * w * .5, 'paha.' + S; f, g = w * .37, d * .80
            if y0 > .05: s.blok('betis', n, (x, y0 * .75, -.01), (w * .27, y0 * .5, d * .5), .03, s.kl)
            if jenis == 'sandal':
                s.blok('sol', n, (x, .013, .03), (f + .006, .013, g + .02), .012, sol, res=.005); s.blok('telapak', n, (x, .042, .028), (f - .004, .026, g + .006), .024, s.kl, res=.005); s.blok('tali', n, (x, .050, .055), (f + .005, .028, .032 if s.id == 'bimo' else .017), .014, b, res=.005)
            else:
                s.blok('sepatu', n, (x, .045, .028), (f, .043, g + .012), .034, b, res=.005); s.blok('sol', n, (x, .012, .030), (f + .006, .013, g + .020), .011, sol, res=.005)
                if s.id == 'cici': s.blok('ujung', n, (x, .034, .030 + g * .72), (f + .003, .026, g * .32), .024, sol, res=.005); [s.blok('tali', n, (x, .083 - i * .012, .035 + i * .022), (f * .5, .0055, .006), .005, sol, res=.003) for i in range(2)]
    def jilbab(s, b, dalam):
        K, y0, w, d, B = s.u['K'], s.Hc, s.u['w'], s.u['d'], s.u['B']; t = .024
        luar = kotak((0, y0 + .006, -.012), (K[0] + t, K[1] + t, K[2] + t), .125); buka = lambda x, y, k: kotak2(x, y - y0 + .012 * k, (K[0] - .022) * k, (K[1] - .024) * k, .125 * k)
        s.bagian('jilbab', 'kepala', lambda x, y, z: smax(luar(x, y, z), -np.maximum(buka(x, y, 1), .02 - z), .022), (0, y0, 0), np.array(K) + t + .02, b, .0065)
        s.bagian('ciput', 'kepala', lambda x, y, z: np.maximum(np.maximum(kotak((0, y0, 0), np.array(K) + .007, .1)(x, y, z), -buka(x, y + .012, .93)), y0 + K[1] * .35 - y), (0, y0, 0), np.array(K) + .01, dalam, .0065)
        k = kotak((0, B - .055, .002), (w + .030, .105, d + .034), .065, -.10)
        s.bagian('kain bahu', 'badan', lambda x, y, z: smax(k(x, y, z), (B - .165 + .42 * np.abs(x) - y) * .9, .03), (0, B - .055, 0), (w + .06, .12, d + .06), b, .0065)
        s.bagian('lipatan jilbab', 'badan', lambda x, y, z: smax(kotak((0, B + .004, .004), (K[0] * .86, .040, d + .044), .038)(x, y, z), -.3 - z, .01), (0, B, 0), (K[0], .05, d + .06), b, .0065)
    def rambut(s, tebal, garis, helai=(), alur=.0045, jarak=.040, miring=.45):
        """Topi rambut dengan garis tepi rapi dan alur sisiran. garis(x, z) = batas bawah rambut dari tengah kepala."""
        K, y0 = np.array(s.u['K']), s.Hc; c = kotak((0, y0 + .004, -.004), K + tebal, .10)
        def f(x, y, z):
            v = smax(c(x, y, z), (garis(x, z) - (y - y0)) * .8, .016)
            for A, B, r, q in helai: v = smin(v, kap(x, y - y0, z, A, B, r, q), .018)
            return v + alur * ss(K[1] + .060, K[1] + .035, y - y0) * (1 - np.abs(np.sin(np.pi * (x + miring * (y - y0) + .55 * z) / jarak))) ** 2
        s.bagian('rambut', 'kepala', f, (0, y0 + .03, 0), K + .10, s.ram, .0055)
    def potongan(s, depan, samping=.03, belakang=-.13):
        return lambda x, z: belakang + (samping - belakang) * ss(-.10, -.02, z) + (depan(x) - samping) * ss(.03, .15, z)
    def kumis(s, tebal=1.):
        y, z = s.Hc - .070 * s.u['K'][1] / .215, s.zm
        s.bagian('kumis', 'kepala', lambda x, v, w: smin(kap(np.abs(x), v, w, (.014, y, z + .010), (.052, y - .008, z + .006), .0200 * tebal, .0165 * tebal), kap(np.abs(x), v, w, (.052, y - .008, z + .006), (.078, y, z + .002), .0165 * tebal, .008), .012), (0, y - .005, z), (.095, .032, .035), s.ram, .004)
    # ---- tokoh ----
    def darto(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; sr = motif('sarung balok', _sarung, .15); cok = kain('sandal cokelat', '#4a2f22'); c, h = (0, (P + B) / 2, 0), (w, (B - P) / 2 + .01, d)
        dasar = lambda x, y, z: smin(kotak(c, h, .065)(x, y, z), ell(x, y, z, (0, P + .15, .05), (.20, .17, .165)), .05); s.bagian('badan', 'badan', lambda x, y, z: dasar(x, y, z) + .008, c, (w, h[1], d + .06), s.kl)
        s.bagian('singlet', 'badan', lambda x, y, z: smax(smax(dasar(x, y, z), -elips(x, y - B - .015, .105, .125), .012), -elips(np.abs(x) - w - .005, y - B + .06, .075, .15), .012), c, (w, h[1], d + .06), kain('singlet balok', '#f1ece2'))
        s.lengan(s.kl, s.kl); s.poros('rok', (0, P, 0), 'badan'); s.blok('sarung', 'rok', (0, (.10 + P + .07) / 2, .006), (w + .014, (P - .03) / 2, d + .022), .045, sr, -.02); s.blok('gulungan', 'rok', (0, P + .055, .008), (w + .024, .026, d + .032), .024, sr)
        s.alas('sandal', cok, cok, .13); s.kumis()
        s.rambut(.015, lambda x, z: -.08 + .10 * ss(-.12, -.05, z) + (.176 - .080 * ss(.08, .215, np.abs(x))) * ss(-.02, .14, z), alur=.0032, jarak=.034, miring=.2)
    def yati(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; g = motif('gamis balok', _bunga, .19); s.blok('badan', 'badan', (0, (P + B) / 2 - .02, 0), (w, (B - P) / 2 + .03, d), .055, g)
        s.poros('rok', (0, P, 0), 'badan'); s.blok('gamis', 'rok', (0, (.075 + P + .06) / 2, 0), (w + .020, (P - .015) / 2, d + .020), .04, g, -.09); s.lengan(g, g); cok = kain('sandal cokelat', '#4a2f22'); s.alas('sandal', cok, cok, .12); s.jilbab(kain('jilbab kuning', '#e6b13c'), kain('ciput kuning', '#b98524'))
    def rini(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; k = kain('kardigan balok', '#82a274'); c, h = (0, (P + B) / 2 - .015, 0), (w + .012, (B - P) / 2 + .030, d + .012); s.blok('kaus', 'badan', (0, (P + B) / 2, 0), (w, (B - P) / 2, d), .045, kain('kaus putih balok', '#f1ece2'))
        s.bagian('kardigan', 'badan', lambda x, y, z: smax(kotak(c, h, .05)(x, y, z), -np.maximum(np.abs(x) - .048 - .02 * ss(B - .25, B, y), -z), .012), c, h, k)
        for i in range(4): s.bola('kancing', 'badan', (.066, P + .05 + i * .085, d + .013), (.0095, .0095, .005), kain('kancing', '#6b4a33'))
        s.lengan(k, k); s.kaki(kain('celana krem', '#dccbaf'), .075); s.alas('sepatu', kain('sepatu putih', '#f4efe6'), kain('sol cokelat', '#a07c5a'), .06); s.jilbab(kain('jilbab hijau', '#77a083'), kain('ciput hijau', '#4e7159')); s.kacamata()
    def kacamata(s, warna='#2a201c'):
        b = bahan('bingkai ' + warna, warna, .35, spek=.5); y, z, m = s.Hc + .002, s.zm + .020, s.u['mata']
        f = lambda x, v, w: np.minimum(np.hypot(np.hypot(np.abs(x) - m, v - y) - .052, w - z) - .0036, kap(np.abs(x), v, w, (0, y + .010, z + .002), (m - .050, y + .006, z), .0034))
        s.bagian('kacamata', 'kepala', f, (0, y, z), (m + .06, .06, .006), b, .0025)
        for q in (1, -1): s.bagian('gagang', 'kepala', lambda x, v, w: kap(x, v, w, (q * (m + .052), y + .006, z), (q * (s.u['K'][0] + .008), y + .008, z - .03), .0034), (q * (m + .09), y, z - .015), (.05, .02, .03), b, .003)
    def bimo(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; o = kain('hoodie balok', '#ee7d22'); s.blok('hoodie', 'badan', (0, (P + B) / 2 - .012, 0), (w + .004, (B - P) / 2 + .022, d + .004), .055, o); s.blok('karet', 'badan', (0, P - .012, 0), (w + .009, .024, d + .009), .016, o, res=.005)
        s.bagian('saku', 'badan', lambda x, y, z: smax(kotak((0, P + .10, d + .004), (.105, .062, .012), .010)(x, y, z), (np.abs(x) + .55 * (y - P - .10) - .092), .008), (0, P + .10, d), (.11, .07, .018), o, .0045)
        s.bagian('tudung', 'badan', lambda x, y, z: smax(kotak((0, B - .002, -.012), (w * .84, .048, d + .040), .042)(x, y, z), -kotak((0, B + .05, .035), (.082, .085, d + .012), .05)(x, y, z), .02), (0, B, -.01), (w, .06, d + .06), o, .006)
        for q in (1, -1): s.bagian('tali', 'badan', lambda x, y, z: np.minimum(kap(x, y, z, (q * .042, B - .03, d + .014), (q * .044, B - .15, d + .010), .0055), kap(x, y, z, (q * .044, B - .15, d + .010), (q * .044, B - .168, d + .010), .009)), (q * .043, B - .1, d + .012), (.016, .085, .014), kain('tali hoodie', '#f7a35a'), .0035)
        s.lengan(o, o); s.kaki(kain('celana navy', '#2f3a55'), .085); hj = kain('sandal hijau', '#3f6b45'); s.alas('sandal', hj, hj, .08); zf, top = u['K'][2], u['K'][1]
        poni = lambda x: .150 - .078 * ss(-.01, .27, .075 - x) - .066 * ss(0, .115, x - .075) + .009 * np.abs(np.sin(np.pi * (x - .075) / .066))
        s.rambut(.022, s.potongan(poni), [((.060, .176, zf - .008), (-.060, .150, zf - .004), .042, .044), ((-.060, .150, zf - .004), (-.165, .112, zf - .026), .044, .032), ((.095, .176, zf - .012), (.172, .118, zf - .030), .036, .030),
            ((-.105, top - .012, -.01), (.09, top - .004, -.01), .050, .056), ((.050, top + .010, .015), (.088, top + .066, .020), .038, .023), ((.088, top + .066, .020), (.074, top + .104, .026), .023, .014), ((.074, top + .104, .026), (.040, top + .122, .034), .014, .005)], alur=.0050, jarak=.050, miring=.9)
    def cici(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; g = motif('kaus garis balok', _garis, .062, 8, 256); m = motif('denim balok', _denim, .25); bn = kain('benang', '#d9a45c'); s.blok('kaus', 'badan', (0, (P + B) / 2, 0), (w, (B - P) / 2, d), .042, g)
        s.blok('pinggang', 'badan', (0, P + .045, 0), (w + .008, .070, d + .008), .03, m); s.blok('dada', 'badan', (0, P + .135, d * .5), (w * .66, .085, d * .5 + .010), .018, m, res=.005); s.blok('saku', 'badan', (0, P + .125, d + .010), (.045, .036, .005), .005, m, res=.0035)
        s.blok('jahitan', 'badan', (0, P + .156, d + .0155), (.040, .0016, .0016), .0015, bn, res=.0012)
        for q in (1, -1): s.blok('tali', 'badan', (q * w * .54, B - .05, 0), (.017, .062, d + .009), .010, m, res=.005); s.bola('kancing', 'badan', (q * w * .54, P + .200, d + .012), (.013, .013, .006), kain('kancing emas', '#c98a4b'))
        s.lengan(g, g); s.kaki(m, .070, m); s.alas('sepatu', kain('sepatu merah', '#c93a36'), kain('sol putih', '#f6f1e8'), .05); s.jilbab(kain('jilbab merah muda', '#e6879a'), kain('ciput merah muda', '#b9566b'))
    # ---- gerak (derajat) ----
    def gerak(s, n, maju=0, samping=0, putar=0): s.p[n].rotation_euler = [math.radians(i) for i in (-maju, samping, putar)]
    def ayun(s, S, maju=0, buka=0, siku=0, putar=0): q = -1 if S == 'L' else 1; s.gerak('lengan.' + S, maju, q * buka, q * putar); s.gerak('siku.' + S, siku)
    def ekspresi(s, **m):
        for o in s.bibir:
            for k in o.data.shape_keys.key_blocks[1:]: k.value = m.get(k.name, 0)
    def kedip(s, v):
        for S in 'LR': s.p['mata.' + S].scale = (1, 1, max(.02, 1 - v)) if v < .85 else (0, 0, 0); s.p['pejam.' + S].scale = (1, 1, 1) if v >= .85 else (0, 0, 0)
    def tatap(s, x=0, y=0):
        for S in 'LR': s.p['bola.' + S].location = (x * .006, 0, y * .006)
    def alis(s, naik=0, miring=0):
        for S, q in (('L', 1), ('R', -1)): o = s.p['alis.' + S]; o.location = ke_bl(s.pos['alis.' + S] - s.pos['kepala'] + np.array([0, naik * .014, 0])); o.rotation_euler = (0, q * miring * .35, 0)
