"""Keluarga Serumah Berlima, dibuat di Blender 5.3.

Bentuk dihitung sebagai permukaan halus (SDF) dalam meter: x = kiri tokoh, y = atas, z = depan,
lalu diubah ke sumbu Blender (tokoh menghadap -Y). Semua bagian terikat ke satu rangka per tokoh.
"""
import bpy, numpy as np, math
from mathutils import Vector, Matrix, Quaternion
import openvdb

# ---------- fungsi bentuk ----------
def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
def ell(x, y, z, c, r):
    u, v, w = (x - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]
    k = np.sqrt(u * u + v * v + w * w) + 1e-9
    return k * (k - 1) / (np.sqrt((u / r[0]) ** 2 + (v / r[1]) ** 2 + (w / r[2]) ** 2) + 1e-9)
def ell2(x, z, cx, cz, rx, rz):
    u, w = (x - cx) / rx, (z - cz) / rz
    k = np.sqrt(u * u + w * w) + 1e-9
    return k * (k - 1) / (np.sqrt((u / rx) ** 2 + (w / rz) ** 2) + 1e-9)
def kap(x, y, z, A, B, ra, rb=None):
    rb = ra if rb is None else rb
    b = np.subtract(B, A)
    t = np.clip(((x - A[0]) * b[0] + (y - A[1]) * b[1] + (z - A[2]) * b[2]) / (b @ b), 0, 1)
    return np.sqrt((x - A[0] - b[0] * t) ** 2 + (y - A[1] - b[1] * t) ** 2 + (z - A[2] - b[2] * t) ** 2) - ra - (rb - ra) * t
def halus(rows, n=400):
    """Kurva mulus melewati baris [y, a, b, ...]."""
    r = np.array(rows, float); Y = np.linspace(r[0, 0], r[-1, 0], n); out = []
    d = np.gradient(r[:, 1:], r[:, 0], axis=0); i = np.clip(np.searchsorted(r[:, 0], Y) - 1, 0, len(r) - 2)
    h = r[i + 1, 0] - r[i, 0]; t = (Y - r[i, 0]) / h
    for j in range(r.shape[1] - 1):
        a, b, m, q = r[i, j + 1], r[i + 1, j + 1], d[i, j] * h, d[i + 1, j] * h
        out.append((2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * m + (3 * t**2 - 2 * t**3) * b + (t**3 - t**2) * q)
    return Y, out
def profil(rows):
    Y, c = halus(rows)
    return lambda x, y, z: ell2(x, z, 0, np.interp(y, Y, c[2]), np.interp(y, Y, c[0]), np.interp(y, Y, c[1]))
def ke_bl(P): P = np.asarray(P, float); return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)

# ---------- jaring ----------
def isi(f, lo, hi, h):
    ax = [np.arange(lo[i], hi[i] + h, h, dtype=np.float32) for i in range(3)]
    a = f(*np.meshgrid(*ax, indexing='ij')).astype(np.float32)
    g = openvdb.FloatGrid(h * 3); g.copyFromArray(np.clip(a, -3 * h, 3 * h)); g.transform = openvdb.createLinearTransform(h)
    P, Q = g.convertToQuads(0.0); P = P.astype(np.float64) + np.array(lo)
    for _ in range(3):
        x, y, z = P.T; e = h * .3
        G = np.stack([f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], 1) / (2 * e)
        l2 = (G * G).sum(1); P -= G * np.clip(f(x, y, z) / np.maximum(l2, .2), -h * .4, h * .4)[:, None]
    v = P[Q]; vol = np.einsum('ij,ij->i', v[:, 0], np.cross(v[:, 1], v[:, 2]) + np.cross(v[:, 2], v[:, 3])).sum()
    return P, (Q[:, ::-1] if vol < 0 else Q)

def jaring(nama, P, F, bahan, warna=None, uv=None, bl=False):
    me = bpy.data.meshes.new(nama); me.from_pydata((np.asarray(P, float) if bl else ke_bl(P)).tolist(), [], np.asarray(F).tolist() if not isinstance(F, list) else F)
    me.shade_smooth()
    for b in (bahan if isinstance(bahan, list) else [bahan]): me.materials.append(b)
    if warna is not None:
        c = me.color_attributes.new('warna', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[warna, np.ones(len(P))].astype(np.float32).ravel())
    if uv is not None:
        li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); U = uv(np.asarray(P))[li].reshape(-1, 4, 2) if len(F[0]) == 4 else uv(np.asarray(P))[li].reshape(-1, 3, 2)
        w = getattr(uv, 'keliling', 0)
        if w: d = U[:, :, 0] - U[:, :1, 0]; U[:, :, 0] -= np.round(d / w) * w
        me.uv_layers.new(name='UV').data.foreach_set('uv', U.astype(np.float32).ravel())
    o = bpy.data.objects.new(nama, me); return o

# ---------- bahan ----------
def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
_b = {}
def bahan(nama, warna='#ffffff', kasar=.8, kilau=0., sss=0., titik=False, gambar=None, serat=0., lipat=0., pancar=0., spek=.35):
    if nama in _b: return _b[nama]
    m = bpy.data.materials.new(nama); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = (*lin(warna), 1); p.inputs['Roughness'].default_value = kasar; p.inputs['Specular IOR Level'].default_value = spek
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (1, .35, .2); p.inputs['Subsurface Scale'].default_value = .02
    if kilau: p.inputs['Sheen Weight'].default_value = kilau; p.inputs['Sheen Roughness'].default_value = .45; p.inputs['Sheen Tint'].default_value = (*(lin(warna) * .4 + .6), 1)
    if pancar: p.inputs['Emission Color'].default_value = (*lin(warna), 1); p.inputs['Emission Strength'].default_value = pancar
    if titik: a = n.new('ShaderNodeAttribute'); a.attribute_name = 'warna'; l.new(a.outputs['Color'], p.inputs['Base Color'])
    if gambar: t = n.new('ShaderNodeTexImage'); t.image = gambar; l.new(t.outputs['Color'], p.inputs['Base Color'])
    if serat or lipat:
        at = n.new('ShaderNodeAttribute'); at.attribute_name = 'diam'; prev = None
        for skala, kuat, jarak in ((620, serat, .0006), (13, lipat, .012)):
            if not kuat: continue
            q = n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = skala; q.inputs['Detail'].default_value = 2; l.new(at.outputs['Vector'], q.inputs['Vector'])
            b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = kuat; b.inputs['Distance'].default_value = jarak; l.new(q.outputs['Fac'], b.inputs['Height'])
            if prev: l.new(prev.outputs['Normal'], b.inputs['Normal'])
            prev = b
        l.new(prev.outputs['Normal'], p.inputs['Normal'])
    _b[nama] = m; return m
def gambar(nama, f, w=512, h=512):
    v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing='ij'); c = np.clip(f(u, v), 0, 1)
    i = bpy.data.images.new(nama, w, h, float_buffer=False); i.colorspace_settings.name = 'sRGB'
    s = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    i.pixels.foreach_set(np.concatenate([s, np.ones((h, w, 1))], 2).astype(np.float32).ravel()); i.pack(); return i
def _bunga(u, v):
    c = np.zeros(u.shape + (3,)) + lin('#87506f')
    for cx, cy, r0 in ((.25, .25, .3), (.75, .75, 1.1)):
        a, b = (u - cx), (v - cy); L = np.hypot(a, b); t = np.arctan2(b, a) + r0; p = .118 * (.55 + .45 * np.abs(np.cos(t * 2.5)) ** .7)
        c = c + (lin('#f3dfc0') - c) * (1 - ss(p - .006, p + .006, L))[..., None]; c = c + (lin('#d98a35') - c) * (1 - ss(.030, .040, L))[..., None]
    return c
def _sarung(u, v):
    A, B = lin('#2c6a45'), lin('#7c2236'); a = ss(-.05, .05, np.sin(u * 6.2832)); b = ss(-.05, .05, np.sin(v * 6.2832))
    c = ((B + (A - B) * a[..., None]) + (B + (A - B) * b[..., None])) / 2
    return c * (1 - .28 * (np.abs(((u * 4) % 1) - .5) > .47) - .28 * (np.abs(((v * 4) % 1) - .5) > .47))[..., None]
def _garis(u, v): return lin('#f0bd45') + (lin('#fff4dd') - lin('#f0bd45')) * ss(-.08, .08, np.sin(v * 6.2832))[..., None]
def _denim(u, v):
    r = np.random.default_rng(4); g = r.random((512, 512)); g = (g + np.roll(g, 1, 0) + np.roll(g, 2, 0) + np.roll(g, 3, 0) + np.roll(g, 4, 0)) / 5
    return lin('#3d6a99')[None, None] * (.62 + .76 * g)[..., None]
def uv_keliling(R, su, sv, arm=None):
    n = max(1, round(2 * math.pi * R / su))
    def f(P):
        x, y, z = P.T
        if arm: x, y, z = arm(x, y, z)
        return np.stack([np.arctan2(x, z) / (2 * math.pi) * n, y / sv], 1)
    f.keliling = n; return f

KULIT = '#f0ac78'
KELUARGA = {
 'darto': dict(nama='Pak Darto', K=dict(y=1.452, w=.172, t=.205, d=.178, rahang=1.0, ry=-.072), mata=(.0715, .004, .0245, .0325), alis=(.076, .041, .0135, .012), mulut=(-.122, .040), hidung=(-.046, .034), telinga=1.12,
   bahu=(.226, 1.112), lengan=(.225, .200, .077, .056), tangan=1.12, pinggul=.74, kaki=.105),
 'yati': dict(nama='Bu Yati', K=dict(y=1.318, w=.150, t=.170, d=.155, rahang=.98, ry=-.05), mata=(.066, .010, .0260, .0335), alis=(.076, .036, .0088, .011), mulut=(-.092, .048), hidung=(-.045, .023),
   bahu=(.160, 1.045), lengan=(.185, .175, .064, .062), tangan=.98, pinggul=.70, kaki=.068),
 'rini': dict(nama='Mbak Rini', K=dict(y=1.385, w=.134, t=.152, d=.142, rahang=.94, ry=-.045), mata=(.060, .008, .0235, .0290), alis=(.068, .031, .0074, .009), mulut=(-.078, .041), hidung=(-.040, .019),
   bahu=(.138, 1.100), lengan=(.200, .185, .054, .047), tangan=.92, pinggul=.74, kaki=.070),
 'bimo': dict(nama='Bimo', K=dict(y=1.365, w=.146, t=.172, d=.152, rahang=.94, ry=-.05), mata=(.066, .000, .0250, .0325), alis=(.076, .037, .0108, .010), mulut=(-.094, .047), hidung=(-.048, .022), telinga=1.0,
   bahu=(.152, 1.060), lengan=(.205, .190, .066, .055), tangan=1.0, pinggul=.70, kaki=.080),
 'cici': dict(nama='Cici', K=dict(y=.955, w=.134, t=.148, d=.138, rahang=.98, ry=-.045), mata=(.0610, .004, .0250, .0300), alis=(.066, .031, .0078, .009), mulut=(-.082, .041), hidung=(-.042, .0195),
   bahu=(.106, .700), lengan=(.125, .115, .047, .042), tangan=.82, pinggul=.47, kaki=.069)}
ANG = .20

class Tokoh:
    def __init__(s, id, halusnya=1.0):
        s.id, s.o, s.q = id, KELUARGA[id], halusnya; o = s.o; s.K = o['K']; s.Hc = s.K['y']; s.bx, s.by = o['bahu']; s.la, s.lb, s.ra, s.rb = o['lengan']; s.hip = o['pinggul']; s.dagu = s.Hc - s.K['t'] * .94
        s.kol = bpy.data.collections.new(o['nama']); bpy.context.scene.collection.children.link(s.kol); s.bagian = {}; s.jilbabkah = id in ('yati', 'rini', 'cici')
        s.dx, s.dy = math.sin(ANG), -math.cos(ANG); s.rangka(); s.kulit = bahan('kulit', KULIT, .48, sss=.22, kilau=.12); s.kulitw = bahan('kulit wajah', KULIT, .48, sss=.22, kilau=.12, titik=True)
        s.wajah(); s.badan()
    # ---------- rangka ----------
    def rangka(s):
        a = bpy.data.armatures.new(s.o['nama']); s.R = bpy.data.objects.new('Rangka ' + s.o['nama'], a); s.kol.objects.link(s.R); bpy.context.view_layer.objects.active = s.R; s.R.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
        def t(n, p, A, B):
            b = a.edit_bones.new(n); b.head, b.tail = ke_bl(A), ke_bl(B); b.parent = a.edit_bones.get(p) if p else None; b.align_roll(Vector((0, -1, 0)) if abs((b.tail - b.head).normalized().y) < .9 else Vector((0, 0, 1)))
        h, by, bx, k = s.hip, s.by, s.bx, s.o['kaki']; y1, y2 = h + (by - h) * .35, h + (by - h) * .7
        t('pinggul', None, (0, h, 0), (0, y1, 0)); t('perut', 'pinggul', (0, y1, 0), (0, y2, 0)); t('dada', 'perut', (0, y2, 0), (0, by + .02, 0)); t('leher', 'dada', (0, by + .02, 0), (0, max(s.dagu + .035, by + .05), 0)); t('kepala', 'leher', (0, s.dagu + .035, 0), (0, s.Hc + s.K['t'], 0))
        for S, q in (('L', 1), ('R', -1)):
            E = (q * (bx + s.dx * s.la), by + s.dy * s.la, 0); W = (q * (bx + s.dx * (s.la + s.lb)), by + s.dy * (s.la + s.lb), 0)
            t('lengan.' + S, 'dada', (q * bx, by, 0), E); t('siku.' + S, 'lengan.' + S, E, W); t('tangan.' + S, 'siku.' + S, W, (W[0] + q * s.dx * .1, W[1] + s.dy * .1, 0))
            t('paha.' + S, 'pinggul', (q * k, h - .02, 0), (q * k, h * .52, .004)); t('lutut.' + S, 'paha.' + S, (q * k, h * .52, .004), (q * k, .075, 0)); t('kaki.' + S, 'lutut.' + S, (q * k, .075, 0), (q * k, .03, .1))
            ex, ey = q * s.o['mata'][0], s.Hc + s.o['mata'][1]; t('mata.' + S, 'kepala', (ex, ey, .1), (ex, ey, .16)); t('alis.' + S, 'kepala', (ex, ey + s.o['alis'][0], .1), (ex, ey + s.o['alis'][0], .16))
        bpy.ops.object.mode_set(mode='OBJECT'); s.R.show_in_front = True
        for pb in s.R.pose.bones: pb.rotation_mode = 'QUATERNION'
    def pasang(s, o, w):
        """w: nama tulang, atau fungsi (x,y,z) -> {tulang: bobot}."""
        s.kol.objects.link(o); me = o.data; n = len(me.vertices); c = np.empty(n * 3); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
        at = me.attributes.new('diam', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', c.astype(np.float32).ravel())
        W = {w: np.ones(n)} if isinstance(w, str) else w(c[:, 0], c[:, 2], -c[:, 1]); T = sum(W.values())
        for k, v in W.items():
            g = o.vertex_groups.new(name=k); v = np.broadcast_to(v, n) / T; q = np.round(v * 100).astype(int)
            for b in np.unique(q[q > 0]): g.add(np.nonzero(q == b)[0].tolist(), b / 100, 'REPLACE')
        m = o.modifiers.new('Rangka', 'ARMATURE'); m.object = s.R; o.parent = s.R; s.bagian[o.name.split('.')[0]] = o; return o
    def sdf(s, nama, f, lo, hi, h, b, w, uv=None, warna=None):
        P, F = isi(f, lo, hi, h * s.q); return s.pasang(jaring(f"{s.id} {nama}", P, F, b, warna(P) if warna else None, uv), w)
    # ---------- bobot ----------
    def wBadan(s, x, y, z=None):
        d = s.by - s.hip; a = ss(s.hip, s.hip + d * .45, y); b = ss(s.hip + d * .45, s.hip + d * .85, y); return {'pinggul': 1 - a, 'perut': a * (1 - b), 'dada': a * b}
    def wRok(s, x, y, z):
        t = ss(s.hip, s.hip * .4, y) * .8; q = ss(-.12, .12, x); W = s.wBadan(x, y); W['pinggul'] = W['pinggul'] * (1 - t); W['paha.L'] = t * q; W['paha.R'] = t * (1 - q); return W
    def wCelana(s, x, y, z):
        a = ss(s.hip + .03, s.hip - .09, y); q = ss(-.022, .022, x); b = ss(s.hip * .52 + .05, s.hip * .52 - .05, y); return {'pinggul': 1 - a, 'paha.L': a * q * (1 - b), 'paha.R': a * (1 - q) * (1 - b), 'lutut.L': a * q * b, 'lutut.R': a * (1 - q) * b}
    def wLeher(s, x, y, z): a = ss(s.dagu - .045, s.dagu + .045, y); return {'kepala': a, 'dada': 1 - a}
    def lok(s, q):
        def f(x, y, z): X, Y = x * q - s.bx, y - s.by; return X * -s.dy + Y * s.dx, X * s.dx + Y * s.dy, z
        return f
    def wLengan(s, q):
        S = 'L' if q > 0 else 'R'
        def w(x, y, z):
            _, t, _ = s.lok(q)(x, y, z); a = ss(-.05, .035, t); b = ss(s.la - .045, s.la + .045, t); c = ss(s.la + s.lb - .02, s.la + s.lb + .012, t)
            return {'dada': 1 - a, 'lengan.' + S: a * (1 - b), 'siku.' + S: a * b * (1 - c), 'tangan.' + S: a * b * c}
        return w
    # ---------- wajah ----------
    def tengkorak(s, x, y, z):
        K = s.K; d = ell(x, y, z, (0, .012, -.008), (K['w'] * .985, K['t'] * .965, K['d'])); d = smin(d, ell(x, y, z, (0, K['ry'], .012), (K['w'] * K['rahang'], K['t'] * .66, K['d'] * .88)), .07)
        X = np.sqrt(x * x + .0009); return smin(d, ell(X, y, z, (K['w'] * (.40 if s.jilbabkah else .48), K['ry'] * 1.05, K['d'] * .56), (.060, .052, .05)), .06)
    def muka(s, x, y, z):
        o = s.o; hy, hr = o['hidung']; d = s.tengkorak(x, y, z); d = smin(d, ell(x, y, z, (0, hy, s.zh + hr * .15), (hr, hr * .82, hr * .86)), .018); X = np.abs(x)
        if s.id == 'darto': d = smin(d, ell(X, y, z, (hr * .86, hy - .006, s.zh), (.014, .012, .013)), .014)
        t = o.get('telinga')
        if t:
            ex = s.K['w'] + .024 * t; e = ell(X, y, z, (ex, -.018, -.016), (.037 * t, .052 * t, .022)); e = smax(e, -ell(X, y, z, (ex + .004, -.015, .010), (.022 * t, .035 * t, .0135)), .010); e = smin(e, ell(X, y, z, (ex - .012, -.022, .004), (.010, .018, .008)), .012); d = smin(d, e, .016)
        return d
    def zdi(s, f, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); lo, hi = np.zeros(x.shape), np.full(x.shape, .32)
        for _ in range(26): m = (lo + hi) / 2; i = f(x, y, m) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
        return lo
    def Z(s, x, y): return s.zdi(s.muka, x, y)
    def wajah(s):
        o, K, Hc = s.o, s.K, s.Hc; hy, hr = o['hidung']; s.zh = float(s.zdi(s.tengkorak, 0, hy)); mx, my, ex, ey = o['mata']; naik = np.array([0, Hc, 0])
        def cat(P):
            x, y, z = np.abs(P[:, 0]), P[:, 1] - Hc, P[:, 2]; c = np.tile(lin(KULIT), (len(P), 1)); f = (z > 0)
            g = lambda a, b, r: np.exp(-((x - a) ** 2 + (y - b) ** 2) / r ** 2) * f
            for w, k in ((lin('#e8694a'), .30 * g(mx * 1.35, hy - .010, .036)), (lin('#e8694a'), .20 * g(0, hy, hr)), (lin('#c97a48'), .16 * g(mx, my + .004, .036)), (lin('#e8694a'), .20 * ss(K['w'], K['w'] + .03, x) * bool(o.get('telinga')))): c = c + (w - c) * k[:, None]
            return c
        s.sdf('kepala', lambda x, y, z: s.muka(x, y - Hc, z), (-.25, Hc - .235, -.21), (.25, Hc + .235, .26), .0045, s.kulitw, 'kepala', warna=cat)
        putih, hitam, kil = bahan('putih mata', '#fffdf8', .3), bahan('pupil', '#0b0706', .25, spek=.2), bahan('kilau mata', '#ffffff', .3, pancar=1.1); lid = bahan('kelopak', '#e8a06c', .5, sss=.2, titik=True)
        s.ex, s.ey = ex, ey
        for q, S in ((1, 'L'), (-1, 'R')):
            x0, z0 = q * mx, float(s.Z(q * mx, my)); e = .012; nx = float(s.Z(x0 + e, my) - s.Z(x0 - e, my)) / (2 * e); ny = float(s.Z(x0, my + e) - s.Z(x0, my - e)) / (2 * e)
            N = np.array([-nx * .8, -ny * .7, 1]); N /= np.linalg.norm(N); U = np.cross([0, 1, 0], N); U /= np.linalg.norm(U); V = np.cross(N, U); O = np.array([x0, my + Hc, z0]) - N * .0035
            ke = lambda L: O + L[:, :1] * U + L[:, 1:2] * V + L[:, 2:3] * N
            def bola(c, r, n=28, m=18):
                th, ph = np.meshgrid(np.linspace(0, math.pi, m), np.linspace(0, 2 * math.pi, n, endpoint=False), indexing='ij'); L = np.stack([np.sin(th) * np.cos(ph) * r[0] + c[0], np.cos(th) * r[1] + c[1], np.sin(th) * np.sin(ph) * r[2] + c[2]], -1).reshape(-1, 3)
                return ke(L), [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]
            s.pasang(jaring(f'{s.id} mata {S}', *bola((0, 0, 0), (ex, ey, .0098)), putih), 'kepala'); gx = -q * ex * .10
            s.pasang(jaring(f'{s.id} pupil {S}', *bola((gx, 0, .0020), (ex * .86, ey * .94, .0092)), hitam), 'mata.' + S)
            s.pasang(jaring(f'{s.id} kilau {S}', *bola((gx + ex * .24, ey * .42, .0100), (ex * .20, ey * .20, .0016)), kil), 'mata.' + S)
            # kelopak: menutup dari atas ke bawah
            nu, nv = 25, 14; uu = np.linspace(-1, 1, nu); vv = np.r_[np.linspace(0, .945, nv - 4), .95, 1.0, 1.0, 1.0]
            def lp(a):
                E = (ex * 1.09, ey * 1.07, .0150); L = []
                for j, v in enumerate(vv):
                    top = np.sqrt(np.maximum(0, 1 - uu**2)); y = top * (1 - v) + top * (1 - 1.86 * a) * v; zz = E[2] * np.sqrt(np.maximum(0, 1 - uu**2 - y**2))
                    if j >= nv - 2: zz = zz - (.0012 if j == nv - 2 else .008)
                    L.append(np.stack([uu * E[0], y * E[1], zz - (.004 if a == 0 else 0)], 1))
                return ke(np.concatenate(L))
            cw = np.tile(lin('#e9a26e'), (nu * nv, 1)); cw[-nu * 4:] = lin('#2a1712'); F = [[j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i + 1, j * nu + i + 1] for j in range(nv - 1) for i in range(nu - 1)]
            L0, L1, Lm = lp(0), lp(1), lp(.5); k = s.pasang(jaring(f'{s.id} kelopak {S}', L0, F, lid, cw), 'kepala'); s.kunci(k, {'kedip': L1, 'tengah': Lm - (L1 - L0) * .5}, L0)
            d = k.data.shape_keys.key_blocks['tengah'].driver_add('value').driver; vr = d.variables.new(); vr.name = 'a'; vr.targets[0].id_type = 'KEY'; vr.targets[0].id = k.data.shape_keys; vr.targets[0].data_path = 'key_blocks["kedip"].value'; d.expression = '4*a*(1-a)'
            s.alis(q, S)
        s.mulut()
    def kunci(s, o, bentuk, dasar):
        o.shape_key_add(name='Dasar')
        for n, P in bentuk.items(): k = o.shape_key_add(name=n); k.data.foreach_set('co', ke_bl(P).astype(np.float32).ravel()); k.value = 0
    def alis(s, q, S):
        dy, p, r, m = s.o['alis']; cx, cy = q * s.o['mata'][0] * 1.03, s.o['mata'][1] + dy; n, a = 30, 10; u = np.linspace(-1, 1, n); X = cx + u * p; Y = cy + m * (1 - u * u) - .005 * np.where(u * q > 0, u * u, u * u * .3); C = np.stack([X, Y, s.Z(X, Y) + .001], 1); k = r * np.sqrt(np.maximum(.004, 1 - np.abs(u) ** 3))
        th = np.arange(a) / a * 2 * math.pi; P = (C[:, None] + np.stack([np.zeros((n, a)), np.sin(th)[None] * k[:, None], np.cos(th)[None] * k[:, None] * .5], -1)).reshape(-1, 3) + [0, s.Hc, 0]
        F = [[i * a + j, i * a + (j + 1) % a, (i + 1) * a + (j + 1) % a, (i + 1) * a + j] for i in range(n - 1) for j in range(a)]; s.pasang(jaring(f'{s.id} alis {S}', P, F, bahan('rambut dasar', '#1b1210', .85, spek=.05)), 'alis.' + S)
        R = np.random.default_rng(5); N = 420; w = R.uniform(-.97, .97, N); v = R.uniform(-1, 1, N); k2 = r * np.sqrt(1 - np.abs(w) ** 3); x = cx + w * p; y = cy + m * (1 - w * w) - .005 * np.where(w * q > 0, w * w, w * w * .3) + v * k2 * .92; A = np.stack([x, y, s.Z(x, y) + np.sqrt(1 - v * v) * k2 * .5], 1)
        D = np.stack([q * R.uniform(.008, .013, N), .003 + v * .002 - .004 * (w * q > .3), np.full(N, .001)], 1); T = np.linspace(0, 1, 4)[None, :, None]; s.helai(f'{s.id} helai alis {S}', A[:, None] + D[:, None] * T + [0, s.Hc, 0], .00075, 'alis.' + S)
    def helai(s, nama, P, r, tulang):
        """P: (helai, titik, 3)."""
        n, m, _ = P.shape; c = bpy.data.hair_curves.new(nama); c.add_curves([m] * n); c.attributes['position'].data.foreach_set('vector', ke_bl(P).astype(np.float32).ravel())
        t = np.linspace(0, 1, m); rad = np.tile(r * (1 - t**2 * .85), n); (c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', rad.astype(np.float32))
        if 'rambut' not in _b:
            b = bahan('rambut', '#1a110f', .62, spek=.12); nt = b.node_tree; h = nt.nodes.new('ShaderNodeHairInfo'); g = nt.nodes.new('ShaderNodeValToRGB'); g.color_ramp.elements[0].color = (*lin('#120b0a'), 1); g.color_ramp.elements[1].color = (*lin('#33241f'), 1); nt.links.new(h.outputs['Random'], g.inputs['Fac']); nt.links.new(g.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
        c.materials.append(_b['rambut']); o = bpy.data.objects.new(nama, c); s.kol.objects.link(o); o.parent = s.R; o.parent_type = 'BONE'; o.parent_bone = tulang; b = s.R.data.bones[tulang]; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); s.bagian[nama] = o; return o
    def mulut(s):
        my, mw = s.o['mulut']; nu = 31; u = np.linspace(-1, 1, nu); tj = np.array([0, .04, .24, .27, .45, .60, .64, .92, 1.0]); nv = len(tj)
        def btk(buka=0, lebar=1, senyum=1, bulat=0):
            w = mw * lebar * (1 - bulat * .48); e = np.maximum(0, 1 - u * u) ** (.5 if bulat > .4 else .72); b = my + senyum * mw * .30 * (u * u - .35) * (1 - bulat * .6); up = b + buka * .010 * e * (1 + bulat); lo = b - buka * mw * .92 * e; x = u * w
            Yg = up[None] * (1 - tj[:, None]) + lo[None] * tj[:, None]; Xg = np.tile(x, (nv, 1)); A = np.stack([Xg, Yg, s.Z(Xg, Yg) + (-.0006 if buka == 0 else .0010 + .0050 * np.sin(np.pi * tj)[:, None] * e[None] + .0012 * e[None])], -1).reshape(-1, 3)
            Lx = np.r_[x, x[::-1]]; Ly = np.r_[up, lo[::-1]]; uk = np.r_[u, u[::-1]]; r = .0022 + .0007 * (1 - uk**2); th = np.arange(10) / 10 * 2 * math.pi; zl = s.Z(Lx, Ly)
            B = np.stack([np.tile(Lx[:, None], 10), Ly[:, None] + np.cos(th) * r[:, None], zl[:, None] + .0004 + (.0030 * (1 - uk**2)[:, None] if buka else 0) + np.sin(th) * r[:, None] * .8], -1).reshape(-1, 3); up3 = np.array([0, s.Hc, 0]); return A + up3, B + up3
        bt = dict(A=btk(1.0, 1.0, .8), E=btk(.42, 1.16, .9), O=btk(.72, 1, .3, 1), datar=btk(0, .95, 0), sedih=btk(0, .9, -.9), senyum=btk(0, 1.15, 1.7), teriak=btk(1.25, 1.12, -.2)); A0, B0 = btk()
        kol = [lin(c) for c in ('#8d3a30', '#f7f0e6', '#fffaf2', '#5a1b18', '#3f1210', '#4c1614', '#c4544b', '#cf655a', '#9a4438')]; F = [[j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i + 1, j * nu + i + 1] for j in range(nv - 1) for i in range(nu - 1)]
        a = s.pasang(jaring(f'{s.id} mulut', A0, F, bahan('mulut', titik=True, kasar=.45), np.repeat(np.array(kol), nu, 0)), 'kepala'); s.kunci(a, {k: v[0] for k, v in bt.items()}, A0); M = nu * 2; F = [[i * 10 + j, ((i + 1) % M) * 10 + j, ((i + 1) % M) * 10 + (j + 1) % 10, i * 10 + (j + 1) % 10] for i in range(M) for j in range(10)]
        b = s.pasang(jaring(f'{s.id} bibir', B0, F, bahan('bibir', '#9c4a36', .5)), 'kepala'); s.kunci(b, {k: v[1] for k, v in bt.items()}, B0)
    # ---------- anggota badan ----------
    def tangan(s):
        g = s.o['tangan']; c = s.la + s.lb; jl = (.041, .046, .043, .034); jx = (.034, .012, -.011, -.032)
        pose = dict(santai=((.35, .35), (.42, .45), (.5, .5), (.6, .55)), genggam=((1.5, 1.55),) * 4, tunjuk=((.05, .08), (1.5, 1.6), (1.55, 1.6), (1.6, 1.6)), buka=((.05, .1),) * 4)
        for q, S in ((1, 'L'), (-1, 'R')):
            for nm, jr in pose.items():
                seg = []
                for i, (b1, b2) in enumerate(jr):
                    L, x = jl[i], jx[i]; sp = x * (4.2 if nm == 'buka' else .9); A = (x, -.060, 0); B = (x + math.sin(sp) * L * .55, -.060 - math.cos(b1) * L * .62, math.sin(b1) * L * .62); D = (B[0] + math.sin(sp) * L * .4, B[1] - math.cos(b1 + b2) * L * .55, B[2] + math.sin(b1 + b2) * L * .55); r = .0112 if i == 3 else .0128; seg += [(A, B, r, r), (B, D, r, r * .93)]
                tb = {'santai': ((.030, -.020, .006), (.047, -.044, .016), (.045, -.068, .024)), 'buka': ((.030, -.02, .004), (.057, -.038, .008), (.072, -.058, .008))}.get(nm, ((.030, -.022, .010), (.041, -.046, .030), (.012, -.060, .046))); seg += [(tb[0], tb[1], .0160, .0145), (tb[1], tb[2], .0145, .0130)]
                def f(x, y, z):
                    a, t, w = s.lok(q)(x, y, z); X, Y, Zz = w / g, -(t - c) / g, -a / g; d = ell(X, Y, Zz, (.001, -.036, 0), (.045, .043, .023)); d = smin(d, kap(X, Y, Zz, (0, .05, 0), (0, -.01, 0), s.rb / g * .64, .028), .03)
                    for A, B, r0, r1 in seg: d = smin(d, kap(X, Y, Zz, A, B, r0, r1), .008)
                    return d * g
                W = (q * (s.bx + s.dx * c), s.by + s.dy * c); R = .14 * g; o = s.sdf(f'tangan {nm} {S}', f, (W[0] - R, W[1] - R * 1.05, -R * .8), (W[0] + R, W[1] + R * .5, R * .8), .0036, s.kulit, s.wLengan(q)); o.hide_render = o.hide_viewport = nm != 'santai'
    def atur_tangan(s, S, nm):
        for k in ('santai', 'genggam', 'tunjuk', 'buka'): o = s.bagian[f'{s.id} tangan {k} {S}']; o.hide_render = o.hide_viewport = k != nm
    def lengan_baju(s, b, r1, r2, uj, manset=0, uv=None):
        for q in (1, -1):
            c = s.la + s.lb - uj
            def f(x, y, z):
                X, t, Zz = s.lok(q)(x, y, z); d = kap(X, t, Zz, (0, 0, 0), (0, s.la, 0), r1, (r1 + r2) / 2); d = smin(d, kap(X, t, Zz, (0, s.la, 0), (0, c, 0), (r1 + r2) / 2, r2), .03)
                d = d + .0038 * np.sin(t * 92 + X * 34 + Zz * 12) * np.exp(-((t - s.la) / .055) ** 2) + .0030 * np.sin(t * 118 + Zz * 25) * np.exp(-((t - c + .032) / .032) ** 2); d = smax(d, t - c, .008)
                if manset: d = smin(d, smax(np.hypot(X, Zz) - r2 * .88 + .0010 * np.sin(np.arctan2(X, Zz) * 30), np.abs(t - c - .004) - .020, .008), .006)
                return d
            xs = sorted((q * s.bx, q * (s.bx + s.dx * c))); R = r1 + .035; s.sdf(f'lengan {"L" if q > 0 else "R"}', f, (xs[0] - R, s.by + s.dy * c - .05, -R), (xs[1] + R, s.by + R, R), .0062, b, s.wLengan(q), uv=uv(s.lok(q)) if uv else None)
    def torso(s, nama, rows, lo, hi, b, w=None, ext=None, h=.0068, uv=None):
        p = profil(rows); r = np.array(rows); mx, mz = r[:, 1].max() + .04, (r[:, 2] + np.abs(r[:, 3])).max() + .05
        def f(x, y, z): d = smax(p(x, y, z), smax(lo - y, y - hi, .02), .03); return ext(d, x, y, z) if ext else d
        return s.sdf(nama, f, (-mx, lo - .03, -mz), (mx, hi + .03, mz), h, b, w or s.wBadan, uv=uv)
    def celana(s, b, rt, rb, yb, lipat=0, wz=1., uv=None):
        k, hip = s.o['kaki'], s.hip
        def f(x, y, z):
            X = np.abs(x); r = rt + (rb - rt) * np.clip((hip - y) / (hip - yb), 0, 1); d = ell2(X, z, k, 0, r, r * wz) + .0030 * np.sin(y * 64 + x * 40 + z * 20) * np.exp(-((y - yb - .06) / .055) ** 2) + .0022 * np.sin(y * 58 + z * 30) * np.exp(-((y - hip * .52) / .06) ** 2)
            d = smin(smax(d, y - hip - .02, .02), ell(x, y, z, (0, hip, 0), (k + rt * .96, .13, rt * 1.12 * wz)), .035); d = smax(d, yb - y, .008)
            return smin(d, smax(ell2(X, z, k, 0, rb + .006, rb * wz + .006), np.abs(y - yb - .022) - .021, .007), .002) if lipat else d
        L = k + rt + .04; return s.sdf('celana', f, (-L, yb - .02, -rt * 1.3 - .04), (L, hip + .17, rt * 1.3 + .04), .0070, b, s.wCelana, uv=uv)
    def kaki_kaki(s, alas, tipe, warna_tali):
        u = 1.0 if s.Hc > 1.1 else .76; sol, tali = bahan('sol ' + alas, alas, .65, serat=.1), bahan('tali ' + warna_tali, warna_tali, .55)
        for q, S in ((1, 'L'), (-1, 'R')):
            x0 = q * s.o['kaki']; L = lambda x, y, z: ((x - x0) * q / u, y / u, z / u); w = 'kaki.' + S; lo, hi = (x0 - .08 * u, -.006, -.125 * u), (x0 + .08 * u, .27 * u, .17 * u)
            def telapak(x, y, z):
                X, Y, Z = L(x, y, z); d = smin(ell(X, Y, Z, (0, .047, .022), (.042, .035, .082)), kap(X, Y, Z, (0, .06, -.02), (0, .24, -.012), .037, .045), .04); d = smax(d, .022 - Y, .006)
                for a, b, r in ((-.027, .105, .0175), (-.006, .114, .0130), (.011, .110, .0122), (.025, .102, .0114), (.037, .091, .0106)): d = smin(d, ell(X, Y, Z, (a, .034, b), (r, r * .95, r * 1.5)), .007)
                return d * u
            s.sdf(f'kaki {S}', telapak, lo, hi, .0040, s.kulit, w)
            s.sdf(f'sol {S}', lambda x, y, z: smax(ell2(L(x, y, z)[0], L(x, y, z)[2], .004, .024, .051 + .007 * ss(-.02, .07, L(x, y, z)[2]), .122), np.abs(L(x, y, z)[1] - .0125) - .0115, .006) * u, lo, (hi[0], .04, hi[2]), .0040, sol, w)
            if tipe == 'slop': s.sdf(f'tali {S}', lambda x, y, z: smax(smax(ell(*L(x, y, z), (.003, .012, .045), (.059, .070, .30)), np.abs(L(x, y, z)[2] - .046 + L(x, y, z)[1] * .30) - .036, .006), .012 - L(x, y, z)[1], .004) * u, lo, (hi[0], .1 * u, hi[2]), .0036, tali, w)
            else:
                def jepit(x, y, z):
                    X, Y, Z = L(x, y, z); d = 9.
                    for e in (-1, 1):
                        pt = [(-.016, .050, .092), (-.012 + e * .020, .073, .064), (.002 + e * .043, .062, .030), (.004 + e * .050, .024, .000)]
                        for a, b in zip(pt, pt[1:]): d = smin(d, kap(X, Y, Z, a, b, .0085), .012) if not isinstance(d, float) else kap(X, Y, Z, a, b, .0085)
                    return d * u
                s.sdf(f'tali {S}', jepit, lo, (hi[0], .1, hi[2]), .0036, tali, w)
    def sepatu(s, tipe):
        u = .98 if s.Hc > 1.1 else .80
        for q, S in ((1, 'L'), (-1, 'R')):
            x0 = q * s.o['kaki']; w = 'kaki.' + S; lo, hi = (x0 - .08 * u, -.006, -.125 * u), (x0 + .08 * u, .17 * u, .17 * u); L = lambda x, y, z: ((x - x0) * q / u, y / u, z / u); sp = lambda X, Y, Z: smin(ell(X, Y, Z, (0, .034, .058), (.051, .041, .077)), ell(X, Y, Z, (0, .045, -.030), (.044, .053, .061)), .05)
            if tipe == 'loafer':
                def f(x, y, z): X, Y, Z = L(x, y, z); d = smax(smax(sp(X, Y, Z), .012 - Y, .006), -ell(X, Y, Z, (0, .094, -.012), (.032, .036, .052)), .006); return np.minimum(d, smax(smax(sp(X, Y, Z) - .003, np.abs(Z - .045) - .016, .004), .045 - Y, .004)) * u
                s.sdf(f'sepatu {S}', f, lo, hi, .0040, bahan('loafer', '#f4ede1', .5), w); s.sdf(f'sol {S}', lambda x, y, z: smax(sp(L(x, y, z)[0], .034, L(x, y, z)[2]) - .004, np.abs(L(x, y, z)[1] - .009) - .008, .004) * u, lo, (hi[0], .04, hi[2]), .0040, bahan('sol loafer', '#a3825f'), w)
                s.sdf(f'betis {S}', lambda x, y, z: kap(x, y, z, (x0, .05, -.018), (x0, .2, -.012), .034), (x0 - .06, .0, -.07), (x0 + .06, .25, .05), .0060, s.kulit, w)
            else:
                s.sdf(f'sepatu {S}', lambda x, y, z: smin(smax(sp(*L(x, y, z)), .02 - L(x, y, z)[1], .004), smax(ell2(L(x, y, z)[0], L(x, y, z)[2], 0, -.030, .042, .055), np.abs(L(x, y, z)[1] - .075) - .03, .01), .01) * u, lo, hi, .0038, bahan('kanvas merah', '#c8342f', .85, .2, serat=.4), w)
                def kr(x, y, z): X, Y, Z = L(x, y, z); return np.minimum(smax(sp(X, .036, Z) - .005, np.abs(Y - .0135) - .013, .005), smax(sp(X, Y, Z) - .0035, .088 - Z + Y * .35, .006)) * u
                s.sdf(f'sol {S}', kr, lo, hi, .0038, bahan('karet putih', '#fbf6ec', .5), w)
                def tl(x, y, z):
                    X, Y, Z = L(x, y, z); d = None
                    for i in range(3):
                        zz, yy = .068 - i * .022, .071 + i * .010
                        for a, b in (((-.026, yy - .008, zz), (0, yy + .004, zz)), ((0, yy + .004, zz), (.026, yy - .008, zz))): e = kap(X, Y, Z, a, b, .0045); d = e if d is None else np.minimum(d, e)
                    return d * u
                s.sdf(f'tali {S}', tl, lo, hi, .0030, bahan('tali putih', '#fffaf0'), w)
    def jilbab(s, b, fw, fh, fc, tebal, lebar, lipat, bawah, naik, belakang, kerah):
        K, Hc, dg = s.K, s.Hc, s.dagu; col = profil(kerah); fw, fh, fc = K['w'] * fw, K['t'] * fh, Hc + fc
        def f(x, y, z):
            hy = y - Hc; d = ell(x, hy, z, (0, .016, -.020), (K['w'] + tebal, K['t'] * .965 + tebal, K['d'] + tebal + .002)); k = smax(col(x, y, z), y - (dg + .055), .05); k = smax(k, bawah + naik * (np.abs(x) / .2) ** 1.5 + belakang * ss(0, -.1, z) - y, .012)
            pl = np.hypot(x * .82, y - (dg + .085)); ms = ss(dg + .05, dg - .02, y) * ss(-.03, .05, z); d = smin(d, k, .055) + (np.sin(pl * lipat + x * 9) * .0062 + np.sin(pl * lipat * .53 + 1.3 - x * 14) * .0050) * ms + .0024 * np.sin(np.arctan2(x, hy + .02) * 7 + z * 26) * ss(.02, -.06, z)
            lb = (np.hypot(x / fw, (y - fc) / fh) - 1) * min(fw, fh); d = d - .0085 * np.exp(-((lb - .011) / .013) ** 2) * ss(0, .03, z); return smax(d, -smax(lb, -.012 - z, .02), .012)
        s.sdf('jilbab', f, (-lebar, bawah - .03, -.25), (lebar, Hc + K['t'] + .08, .28), .0058, b, s.wLeher)
        # ciput: lapisan dalam di dahi
    def tabung(s, nama, pts, r, b, w):
        P = np.array(pts, float); t = np.linspace(0, 1, len(P)); n = max(12, len(P) * 5); T = np.linspace(0, 1, n); Y, c = halus(np.c_[t, P], n); C = np.stack(c, 1); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; A = np.cross(D, [.31, .2, .93]); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(D, A); th = np.arange(10) / 10 * 2 * math.pi
        V = (C[:, None] + r * (A[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None])).reshape(-1, 3); F = [[i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j] for i in range(n - 1) for j in range(10)]; s.pasang(jaring(f'{s.id} {nama}', V, F, b), w)
    def kancing(s, nama, x, y, z, r, b, w):
        s.sdf(nama, lambda X, Y, Zz: ell(X, Y, Zz, (x, y, z), (r, r, r * .5)), (x - r * 1.4, y - r * 1.4, z - r), (x + r * 1.4, y + r * 1.4, z + r), r / 5, b, w)

    def badan(s):
        id, hip, by = s.id, s.hip, s.by; s.tangan(); nr = {'darto': .080, 'cici': .05}.get(id, .056)
        s.sdf('leher', lambda x, y, z: kap(x, y, z, (0, by - .04, -.012), (0, s.Hc - s.K['t'] * .5, -.004), nr * 1.12, nr * .95), (-.13, by - .15, -.13), (.13, s.Hc, .12), .0070, s.kulit, s.wLeher)
        kain = dict(kasar=.88, kilau=.35, serat=.45, lipat=.55, spek=.2)
        if id == 'darto':
            T0 = [[.66, .215, .17, .010], [.755, .240, .205, .024], [.86, .258, .228, .034], [.96, .246, .208, .024], [1.06, .228, .166, .004], [1.13, .218, .138, -.004], [1.185, .186, .112, -.008], [1.225, .130, .096, -.008], [1.27, .092, .084, -.008]]; p = profil(T0)
            s.sdf('dada', lambda x, y, z: smax(p(x, y, z), smax(.92 - y, y - 1.27, .02), .02), (-.28, .88, -.22), (.28, 1.30, .24), .0070, s.kulit, s.wBadan); la, lb, ra, rb = s.la, s.lb, s.ra, s.rb
            for q in (1, -1):
                def f(x, y, z): X, t, Zz = s.lok(q)(x, y, z); d = ell(X, t, Zz, (-.014, .010, 0), (.072, .080, .070)); d = smin(d, kap(X, t, Zz, (0, 0, 0), (0, la, 0), ra, ra * .86), .03); d = smin(d, kap(X, t, Zz, (0, la, 0), (0, la + .07, 0), ra * .88, ra * .84), .03); return smin(d, kap(X, t, Zz, (0, la + .05, 0), (0, la + lb - .004, 0), ra * .84, rb * .76), .03)
                xs = sorted((q * s.bx, q * (s.bx + s.dx * (la + lb)))); s.sdf(f'lengan {"L" if q > 0 else "R"}', f, (xs[0] - .12, by - la - lb - .06, -.11), (xs[1] + .12, by + .11, .11), .0062, s.kulit, s.wLengan(q))
            def ext(d, x, y, z): X = np.abs(x); d = d - .0065 + .0026 * np.sin(y * 42 + x * 16 + z * 9) * ss(.98, .80, y); d = smax(d, -ell(x, y, z, (0, 1.258, .11), (.092, .120, .17)), .006); d = smax(d, -ell(x, y, z, (0, 1.275, -.12), (.10, .12, .15)), .006); return smax(d, -(np.hypot((X - .275) / .092, (y - 1.115) / .150) - 1) * .09, .006)
            s.torso('singlet', T0, .70, 1.262, bahan('singlet', '#e9e3d6', **kain), ext=ext)
            def ex2(d, x, y, z): a = np.arctan2(x, z); d = d + .0020 * np.sin(a * 9) * ss(.6, .12, y) - .0085 * ss(.712, .722, y); return d - .006 * ss(-.34, -.28, a) * ss(0, -.28, a) * (z > 0)
            s.torso('sarung', [[.10, .240, .194, .010], [.30, .243, .200, .012], [.55, .248, .208, .018], [.70, .252, .214, .022], [.80, .256, .222, .028]], .115, .790, bahan('sarung', '#5b4a3e', gambar=gambar('sarung', _sarung), **kain), s.wRok, ex2, uv=uv_keliling(.25, .098, .098)); s.kaki_kaki('#5f3c28', 'jepit', '#3f261b')
            s.rambut_ayah()
        if id == 'yati':
            bg = bahan('gamis', '#87506f', gambar=gambar('bunga', _bunga), **kain); s.torso('gamis', [[.08, .252, .205, 0], [.25, .238, .192, 0], [.50, .218, .174, .004], [.75, .206, .165, .008], [.92, .200, .159, .006], [1.03, .188, .140, 0], [1.12, .125, .098, -.005]], .095, 1.12, bg, s.wRok, lambda d, x, y, z: d + .0060 * np.sin(np.arctan2(x, z) * 10 + .6) * ss(.62, .1, y), uv=uv_keliling(.22, .138, .138))
            s.lengan_baju(bg, .070, .064, .030, uv=lambda a: uv_keliling(.0659, .138, .138, a)); s.kaki_kaki('#5f3c28', 'slop', '#4a2c1e')
            s.jilbab(bahan('jilbab kuning', '#dcab3c', **kain), .935, .90, -.018, .031, .28, 88, .965, .12, .03, [[.90, .205, .200, .012], [1.00, .216, .194, .010], [1.08, .212, .167, .004], [1.15, .168, .137, 0], [1.22, .140, .135, 0], [1.32, .150, .140, 0]])
        if id == 'rini':
            s.torso('kaus', [[.66, .140, .105, 0], [.85, .136, .104, .004], [1.0, .140, .106, .002], [1.10, .136, .092, -.002], [1.18, .085, .070, -.006]], .70, 1.18, bahan('kaus putih', '#ebe5d8', **kain)); mc = bahan('kardigan', '#87a27a', **{**kain, 'serat': .9})
            def ext(d, x, y, z): d = d - .0045 * ss(.738, .732, y) + .0026 * np.sin(y * 50 + x * 20) + .0009 * np.sin(np.arctan2(x, z) * 90); e = np.abs(x) - .040 - .012 * ss(.95, .72, y); return np.where(z > 0, smax(d - .0045 * np.exp(-((e - .013) / .011) ** 2), -e, .007), d)
            s.torso('kardigan', [[.66, .172, .130, 0], [.80, .164, .126, .002], [.95, .160, .124, .004], [1.08, .158, .112, 0], [1.15, .115, .090, -.004], [1.20, .07, .07, -.006]], .690, 1.17, mc, ext=ext, h=.0058); s.lengan_baju(mc, .060, .052, .022, 1)
            for i in range(4): s.kancing(f'kancing{i}', .066, .735 + i * .085, .128 - (.004 if i > 2 else 0), .0095, bahan('kancing', '#6d5138', .4), s.wBadan)
            s.celana(bahan('celana krem', '#dac8ab', **kain), .090, .085, .115, 0, .98); s.sepatu('loafer')
            s.jilbab(bahan('jilbab sage', '#6d9377', **kain), .935, .90, -.016, .024, .24, 96, 1.085, .05, -.01, [[1.02, .168, .152, .008], [1.10, .170, .150, .006], [1.16, .156, .134, .002], [1.22, .122, .115, 0], [1.28, .120, .118, 0], [1.38, .13, .12, 0]]); s.kacamata()
        if id == 'bimo':
            mh = bahan('hoodie', '#e6731c', **{**kain, 'serat': .55})
            def ext(d, x, y, z):
                d = d + .0034 * np.sin(y * 46 + x * 22 + z * 8) * ss(1.0, .66, y); yy = y - .705; wd = .112 - np.maximum(0, yy - .035) * .62; k = np.maximum(np.abs(x) - wd, np.maximum(-yy - .02, yy - .105)); d = d - np.where(z > 0, .0075 * ss(.0035, -.0035, k), 0)
                return smin(d, smax(ell2(x, z, 0, .001, .1555, .122) + .0010 * np.sin(np.arctan2(x, z) * 48), np.abs(y - .645) - .021, .008), .006)
            s.torso('hoodie', [[.60, .160, .124, 0], [.66, .176, .137, .002], [.80, .178, .141, .006], [.95, .176, .137, .004], [1.06, .168, .118, 0], [1.13, .120, .094, -.004], [1.18, .080, .075, -.006]], .628, 1.165, mh, ext=ext, h=.0058); s.lengan_baju(mh, .070, .060, .026, 1)
            def tudung(x, y, z):
                c = 1.158 - .30 * np.maximum(0, z) + .10 * np.maximum(0, -z); r = (np.hypot(x / .104, (z + .006) / .092) - 1) * .097; th = .031 + .028 * ss(.02, -.10, z); d = np.hypot(r * .95, (y - c) * .80) - th + .0028 * np.sin(np.arctan2(x, z) * 8 + y * 40)
                d = np.where(z > 0, smax(d, -(np.abs(x) - .004 - np.maximum(0, y - 1.105) * .55), .012), d); return smin(d, smax(ell(x, y, z, (0, 1.12, -.118), (.115, .075, .050)), y - 1.2, .02), .03) * .95
            s.sdf('tudung', tudung, (-.19, 1.03, -.21), (.19, 1.27, .17), .0058, mh, s.wBadan)
            for q in (-1, 1): s.tabung(f'serut {q}', [(q * .030, 1.105, .125), (q * .034, 1.06, .139), (q * .035, 1.0, .1470), (q * .036, .955, .1490)], .0044, bahan('serut', '#ee8a3c', .8), s.wBadan); s.sdf(f'ujung serut {q}', lambda x, y, z: ell(x, y, z, (q * .036, .948, .149), (.0082, .0125, .0082)), (q * .036 - .012, .93, .135), (q * .036 + .012, .967, .163), .002, bahan('serut', ''), s.wBadan)
            s.celana(bahan('celana biru', '#343e59', **kain), .092, .084, .115, 1); s.kaki_kaki('#335a3a', 'slop', '#3f6b45'); s.rambut_bimo()
        if id == 'cici':
            mg = bahan('kaus garis', '#f0bd45', gambar=gambar('garis', _garis, 8, 256), **kain); s.torso('kaus', [[.44, .122, .100, 0], [.56, .120, .102, .004], [.66, .116, .096, .002], [.73, .098, .078, 0], [.79, .05, .05, 0]], .46, .775, mg, uv=uv_keliling(.12, .1, .046)); s.lengan_baju(mg, .050, .045, .018, uv=lambda a: uv_keliling(.05, .1, .046, a))
            md = bahan('denim', '#3d6a99', gambar=gambar('denim', _denim), **{**kain, 'kilau': .15}); uvd = uv_keliling(.13, .27, .27); bn = bahan('benang', '#d9a45c', .7)
            def ext(d, x, y, z): X = np.abs(x); bib = np.where(z > 0, .668, .60); top = smax(d, smax(y - bib, X - .080 - .16 * ss(.60, .50, y), .012), .006); tali = smax(d - .001, smax(np.abs(X - .064) - .0135, .6 - y, .004), .004); return smin(np.minimum(top, tali), smax(d - .0045, np.abs(y - .502) - .013, .004), .004)
            s.torso('overall', [[.42, .140, .118, .002], [.50, .133, .113, .004], [.60, .127, .109, .006], [.68, .122, .102, .004], [.75, .10, .085, 0]], .44, .74, md, ext=ext, h=.0048, uv=uvd); s.celana(md, .081, .077, .092, 1, uv=uvd)
            for q in (-1, 1): s.kancing(f'kancing{q}', q * .064, .645, .110, .0125, bahan('kancing kuningan', '#c98a4a', .35), s.wBadan)
            s.sepatu('kets'); s.jilbab(bahan('jilbab pink', '#e08396', **kain), .935, .90, -.018, .027, .24, 100, .690, .07, 0, [[.63, .148, .140, .010], [.70, .152, .140, .008], [.75, .146, .126, .004], [.80, .122, .118, 0], [.86, .125, .120, 0], [.95, .13, .12, 0]])
    def kacamata(s):
        my = s.o['mata'][1] - .002; mx = s.o['mata'][0]; r = .0475; b = bahan('kacamata', '#33231c', .3); z = float(s.Z(.03, my)) + .010
        for q in (-1, 1): t = np.linspace(0, 2 * math.pi, 40); s.tabung(f'bingkai {q}', [(q * mx + math.cos(a) * r, my + s.Hc + math.sin(a) * r, z - .006 - abs(q * mx + math.cos(a) * r) * .16 + .010) for a in t], .0019, b, 'kepala'); s.tabung(f'gagang {q}', [(q * (mx + r), my + s.Hc + .006, z - .014), (q * .132, my + s.Hc + .010, z - .045), (q * .150, my + s.Hc + .010, z - .10)], .0018, b, 'kepala')
        s.tabung('jembatan', [(-mx + r, my + s.Hc + .005, z + .001), (0, my + s.Hc + .013, z + .005), (mx - r, my + s.Hc + .005, z + .001)], .0018, b, 'kepala')
    # ---------- rambut helai ----------
    def normal(s, P):
        e = .002; x, y, z = P.T; f = s.tengkorak; N = np.stack([f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], 1); return N / np.linalg.norm(N, axis=1)[:, None]
    def kulit_kepala(s, n, boleh, R):
        D = R.normal(size=(n * 6, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; lo, hi = np.zeros(len(D)), np.full(len(D), .3)
        for _ in range(22): m = (lo + hi) / 2; i = s.tengkorak(*(D * m[:, None]).T) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
        P = D * lo[:, None]; return P[boleh(*P.T)][:n]
    def tumbuh(s, A, arah, L, ang, m=9, turun=.0, acak=None):
        """Helai mengikuti kepala; ang(u) = jarak dari kulit sepanjang helai."""
        P = [A.copy()]; p = A.copy(); d = arah / np.linalg.norm(arah, axis=1)[:, None]
        for i in range(1, m):
            u = i / (m - 1); n = s.normal(p); d = d - n * (d * n).sum(1)[:, None] * .85; d[:, 1] -= turun / m
            if acak is not None: d = d + acak / m
            d /= np.linalg.norm(d, axis=1)[:, None]; p = p + d * (L / (m - 1))[:, None]; n = s.normal(p); p = p + n * ((ang(u) - s.tengkorak(*p.T)) * .9)[:, None]; P.append(p.copy())
        return np.stack(P, 1)
    def tutup(s, nama, f, lo, hi): s.sdf(nama, lambda x, y, z: f(x, y - s.Hc, z), (lo[0], lo[1] + s.Hc, lo[2]), (hi[0], hi[1] + s.Hc, hi[2]), .0055, bahan('rambut dasar', '#1b1210', .85, spek=.05), 'kepala')
    def rambut_ayah(s):
        w = s.K['w']; R = np.random.default_rng(2)
        def garis(x, y, z): X = np.abs(x); g = z - (.036 + .60 * (y - .075) - .42 * np.maximum(0, X - .095)); return np.maximum(g, -(y + .070 - .25 * np.maximum(0, -z - .02)))
        def f(x, y, z): d = s.tengkorak(x, y, z) - .010 - .008 * ss(.10, -.03, y); return smax(d, garis(x, y, z), .012)
        s.tutup('rambut dasar', f, (-.21, -.16, -.22), (.21, .25, .16)); A = s.kulit_kepala(9000, lambda x, y, z: (garis(x, y, z) < .002) & ~((np.abs(x) > w * .8) & (np.hypot((z + .012) / .036, (y + .018) / .056) < 1)), R); samping = ss(.12, .03, A[:, 1])[:, None]
        arah = np.stack([A[:, 0] * 3 + .35 * np.sin(A[:, 1] * 60 + A[:, 2] * 25), np.full(len(A), .15), np.full(len(A), -1.)], 1) * (1 - samping) + samping * np.stack([A[:, 0] * .5, np.full(len(A), -.55), np.full(len(A), -1.)], 1); L = R.uniform(.026, .046, len(A)); tb = .010 + .011 * samping[:, 0]
        P = s.tumbuh(A, arah, L, lambda u: tb + .007 * u + .004 * np.sin(A[:, 0] * 90 + A[:, 2] * 40), 7, .2, R.normal(size=(len(A), 3)) * .8); s.helai('darto rambut', P + [0, s.Hc, 0], .00085, 'kepala')
        # kumis
        y0 = s.o['hidung'][0] - .036; N = 3600; u = R.uniform(0, 1, N) ** .85; q = np.where(R.random(N) < .5, -1, 1); cx = lambda t: .089 * t - .003; cy = lambda t: y0 + .006 * np.sin(t * 3.0) - .017 * t**1.6 + .010 * np.maximum(0, t - .82) * 5; k = .0225 * (1 - u**2.6) ** .7 + .001; v = R.uniform(-1, 1, N); x = q * cx(u); y = cy(u) + v * k; A = np.stack([x, y, s.Z(x, y) + .002 + np.sqrt(1 - v * v) * k * .62], 1); D = np.stack([q * R.uniform(.012, .022, N), -.007 - .010 * (1 - u) - v * .003, R.uniform(-.001, .001, N)], 1); T = np.linspace(0, 1, 5)[None, :, None]; P = A[:, None] + D[:, None] * T + np.array([0, 0, .004]) * np.sin(T * 3.14); Pz = s.Z(P[..., 0], P[..., 1]); P[..., 2] = np.maximum(P[..., 2], Pz + .003); s.helai('darto kumis', P + [0, s.Hc, 0], .0010, 'kepala')
        t = np.linspace(0, 1, 26); th = np.arange(12) / 12 * 2 * math.pi
        for e in (-1, 1): kk = .0185 * (1 - t**2.4) ** .7 + .0008; X = e * cx(t) - e * .002; Yc = cy(t); C = np.stack([X, Yc, s.Z(X, Yc) + .002], 1); V = (C[:, None] + np.stack([np.zeros((26, 12)), np.cos(th) * kk[:, None], np.sin(th) * kk[:, None] * .6], -1)).reshape(-1, 3) + [0, s.Hc, 0]; s.pasang(jaring(f'darto kumis dasar {e}', V, [[i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j] for i in range(25) for j in range(12)], bahan('rambut dasar', '')), 'kepala')
    def rambut_bimo(s):
        R = np.random.default_rng(11); w = s.K['w']
        def garis(x, y, z): X = np.abs(x); g = z - (.082 + .75 * (y - .110) - .55 * np.maximum(0, X - .095)); return np.maximum(g, -(y + .080 + .35 * np.maximum(0, -z)))
        s.tutup('rambut dasar', lambda x, y, z: smax(s.tengkorak(x, y, z) - .018 - .012 * ss(0, .14, y), garis(x, y, z), .014), (-.20, -.17, -.21), (.20, .24, .19)); telinga = lambda x, y, z: (np.abs(x) > w * .8) & (np.hypot((z + .012) / .036, (y + .016) / .052) < 1)
        # helai pemandu (gumpalan), lalu helai halus di sekelilingnya
        G = s.kulit_kepala(300, lambda x, y, z: (garis(x, y, z) < 0) & ~telinga(x, y, z), R); hx = np.linspace(-.112, .112, 46) + R.uniform(-.002, .002, 46)
        for ty in (0, .016): hy = .134 + ty - .9 * np.maximum(0, np.abs(hx) - .07); G = np.concatenate([G, np.stack([hx, hy, s.zdi(s.tengkorak, hx, hy)], 1)])
        M = np.array([.035, .17, -.045]); o = G - M; o /= np.linalg.norm(o, axis=1)[:, None]; dp = (ss(.01, .08, G[:, 2]) * ss(.135, .085, G[:, 0]))[:, None]
        arah = o * (1 - dp) + dp * np.array([-.58, -.80, .3]) + np.array([-.08, -.12, 0]) + R.normal(size=G.shape) * .10; ln = R.uniform(.085, .122, len(G)) * (1 - .25 * ss(.02, -.08, G[:, 1])) * (1 - .30 * dp[:, 0] * ss(.17, .13, G[:, 1])); acak = R.normal(size=G.shape) * .35; angk = R.uniform(.004, .034, len(G)) * (1 - .6 * dp[:, 0]); tb = .024 + .024 * ss(-.05, .12, G[:, 1])
        PG = s.tumbuh(G, arah, ln, lambda u: tb * min(1, u * 2 + .7) + angk * u**1.4, 10, .45, acak); nn = 64; N = len(G) * nn; gi = np.repeat(np.arange(len(G)), nn); of = R.normal(size=(N, 3)) * .0092; pan = R.uniform(.78, 1.06, N); T = np.linspace(0, 1, 10); H = PG[gi]; idx = np.clip(T[None] * pan[:, None], 0, 1) * 9; a = np.floor(idx).astype(int).clip(0, 8); fr = (idx - a)[..., None]; r = np.arange(N)[:, None]; B = H[r, a] * (1 - fr) + H[r, a + 1] * fr; P = B + of[:, None] * (1.10 - .92 * T[None, :, None] ** 1.5); d = s.tengkorak(*P.reshape(-1, 3).T).reshape(N, 10); nrm = s.normal(P.reshape(-1, 3)).reshape(N, 10, 3); P += nrm * np.maximum(0, .006 - d)[..., None]
        # jambul di ubun-ubun
        for (x, z, D, L, k) in ((.045, -.02, (.10, 1, .02), .085, 110), (.030, -.01, (-.55, .8, .15), .065, 90), (.062, -.02, (.6, .75, .05), .060, 90)):
            A = np.array([x, .180, z]) + R.normal(size=(k, 3)) * [.007, .003, .007]; t = T[None, :, None]; D = np.array(D) / np.linalg.norm(D); P = np.concatenate([P, A[:, None] * (1 - t * .0) + D * L * t * R.uniform(.8, 1.05, (k, 1, 1)) + np.array([-.030, -.010, 0]) * t**2 - (A - A.mean(0))[:, None] * t**1.2 * .85])
        s.helai('bimo rambut', P + [0, s.Hc, 0], .00095, 'kepala')

    # ---------- gerak ----------
    def lengan_ke(s, S, target, siku=None):
        """Letakkan pergelangan di target (koordinat bentuk: x kiri, y atas, z depan)."""
        q = 1 if S == 'L' else -1; bpy.context.view_layer.update(); A, E, D = (s.R.pose.bones[n] for n in ('lengan.' + S, 'siku.' + S, 'dada')); H = D.matrix @ D.bone.matrix_local.inverted(); o = H @ A.bone.head_local; tg = Vector(ke_bl(target)) - o; pl = Vector(ke_bl(siku or (q * .6, -.5, -.6))); d = min(max(tg.length, .06), (s.la + s.lb) * .998); n = tg.normalized(); ca = max(-1, min(1, (s.la**2 + d * d - s.lb**2) / (2 * s.la * d))); v = (pl - n * pl.dot(n)).normalized(); el = n * ca * s.la + v * math.sqrt(1 - ca * ca) * s.la; hd = n * d
        def bas(y, z): y = y.normalized(); z = (z - y * z.dot(y)).normalized(); return Matrix((y.cross(z), y, z)).transposed()
        r0 = (A.bone.tail_local - A.bone.head_local).normalized(); Q = bas(el, -v) @ bas(r0, Vector((0, -1, 0))).transposed(); A.matrix = Matrix.Translation(o) @ (Q @ A.bone.matrix_local.to_3x3()).to_4x4(); bpy.context.view_layer.update(); f = (hd - el).normalized(); Q2 = el.normalized().rotation_difference(f).to_matrix() @ Q; E.matrix = Matrix.Translation(o + el) @ (Q2 @ E.bone.matrix_local.to_3x3()).to_4x4(); bpy.context.view_layer.update()
    def putar(s, tulang, x=0, y=0, z=0):
        """Putar tulang pada sumbu dunia: x mengangguk, y memiringkan, z menoleh (radian)."""
        b = s.R.pose.bones[tulang]; m = b.bone.matrix_local.to_3x3(); from mathutils import Euler; b.rotation_quaternion = (m.inverted() @ Euler((x, y, z)).to_matrix() @ m).to_quaternion()
    def ekspresi(s, kedip=None, **mulut):
        for o in (s.bagian[f'{s.id} mulut'], s.bagian[f'{s.id} bibir']):
            for k in o.data.shape_keys.key_blocks[1:]: k.value = mulut.get(k.name, 0)
        if kedip is not None:
            for S in 'LR': s.bagian[f'{s.id} kelopak {S}'].data.shape_keys.key_blocks['kedip'].value = kedip
    def tatap(s, x=0, y=0):
        for S in 'LR': b = s.R.pose.bones['mata.' + S]; b.location = b.bone.matrix_local.to_3x3().inverted() @ Vector((x * s.ex * .13, 0, y * s.ey * .06))
    def alis_atur(s, naik=0, miring=0):
        for S, q in (('L', 1), ('R', -1)): b = s.R.pose.bones['alis.' + S]; m = b.bone.matrix_local.to_3x3(); b.location = m.inverted() @ Vector((0, 0, naik * .016)); s.putar('alis.' + S, y=q * miring * .45)
    def santai(s):
        for S, q in (('L', 1), ('R', -1)): s.putar('lengan.' + S, y=q * .06, x=-.04); s.putar('siku.' + S, x=-.20)
