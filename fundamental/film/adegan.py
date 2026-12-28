"""Alat adegan film: pemain (gerak, tangan meraih titik, tatapan, mulut), kamera, lampu, dan aset.

Sumbu Blender: x kanan, y ke belakang, z atas; tokoh menghadap -Y. Sudut dalam derajat, waktu dalam detik.
"""
import bpy, math, os, sys, random
from mathutils import Vector, Matrix, Quaternion, Euler
SINI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SINI)
import keluarga as G, benda as B
from benda import kotak, kawat, bubut, jaring, bahan, kayu, lengkung, tulisan
R = math.radians
def halus(p): p = min(1., max(0., p)); return p * p * p * (p * (6 * p - 15) + 10)
def campur(a, b, p): return tuple(x + (y - x) * p for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * p

class Jalur:
    """Nilai yang berpindah halus: k(t, d, v) mulai berpindah ke v pada t selama d detik."""
    def __init__(s, v): s.v0, s.K = v, []
    def k(s, t, d, v): s.K.append((t, max(d, 1e-4), v)); s.K.sort(key=lambda i: i[0])
    def __call__(s, t):
        v = s.v0
        for a, d, z in s.K:
            if t <= a: break
            v = campur(v, z, halus((t - a) / d))
        return v

def baru(o, p=(0, 0, 0), putar=(0, 0, 0), induk=None, skala=None):
    """Pasang objek ke adegan."""
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    e = Euler([R(i) for i in putar]); o.rotation_euler = (e.to_matrix() @ o.rotation_euler.to_matrix()).to_euler() if any(putar) else o.rotation_euler; o.location = p
    if induk: o.parent = induk
    if skala: o.scale = (skala,) * 3 if not isinstance(skala, tuple) else skala
    return o
def kosong(nama, p=(0, 0, 0), putar=(0, 0, 0), induk=None): return baru(bpy.data.objects.new(nama, None), p, putar, induk)
def bidang(P, b): return baru(jaring(P, [tuple(range(len(P)))], b, False))
def aset(n, p=(0, 0, 0), z=0, s=1):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(SINI, 'aset', n, n + '.gltf')); r = kosong(n)
    for o in set(bpy.data.objects) - a - {r}:
        if o.parent is None: o.parent = r
    r.location, r.rotation_euler.z, r.scale = p, R(z), (s,) * 3 if not isinstance(s, tuple) else s; return r
def lampu(p, ke, e, u, w, jenis='AREA'):
    l = bpy.data.lights.new('l', jenis); l.energy, l.color = e, w
    if jenis == 'AREA': l.size = u
    elif jenis == 'SUN': l.angle = R(u)
    else: l.shadow_soft_size = u
    o = baru(bpy.data.objects.new('l', l), p); o.rotation_euler = (Vector(ke) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
def langit(warna=None, kuat=.2, hdr=None, putar=0):
    sc = bpy.context.scene; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; n, l = sc.world.node_tree.nodes, sc.world.node_tree.links; b = n['Background']; b.inputs[1].default_value = kuat
    if hdr:
        i = n.new('ShaderNodeTexEnvironment'); i.image = bpy.data.images.load(os.path.join(SINI, 'aset', 'langit', hdr + '.hdr')); c = n.new('ShaderNodeTexCoord'); m = n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = R(putar)
        l.new(c.outputs['Generated'], m.inputs['Vector']); l.new(m.outputs['Vector'], i.inputs['Vector']); h = n.new('ShaderNodeMix'); h.data_type = 'RGBA'; h.blend_type = 'MULTIPLY'; h.inputs[0].default_value = 1; h.inputs[7].default_value = (*(warna or (1, 1, 1)), 1); l.new(i.outputs['Color'], h.inputs[6]); l.new(h.outputs[2], b.inputs[0])
    else: b.inputs[0].default_value = (*(warna or (.75, .82, 1)), 1)

class Pemain:
    """Tokoh yang digerakkan dengan jalur. Tangan: titik pergelangan di ruang tokoh (x kiri tokoh +, y depan -, z tinggi), atau None = tergantung.

    k(t, d, kunci=nilai): x y z hadap; condong miring; lihat=(titik dunia); kepala=(tunduk, miring, toleh) tambahan;
    kiri kanan=(x, y, z); siku_kiri siku_kanan = putaran siku; g_kiri g_kanan = genggam; t_kiri t_kanan=(x, y, z) sudut telapak; senyum sedih datar O alis kerut; pejam.
    """
    AWAL = dict(x=0., y=0., z=0., hadap=0., condong=0., miring=0., lihat=(0., -5., 1.2), kepala=(0., 0., 0.), kiri=None, kanan=None, siku_kiri=0., siku_kanan=0., g_kiri=.25, g_kanan=.25, t_kiri=(0., 0., 0.), t_kanan=(0., 0., 0.), senyum=.25, sedih=0., datar=0., O=0., alis=0., kerut=0., pejam=0., napas=1.)
    def __init__(s, id, **awal):
        s.id = id; s.t = G.buat(id); s.R = s.t.R; u = s.t.u; s.bahu = {q: s.t.p['lengan.' + q].location.copy() for q in 'LR'}; s.l1, s.l2 = u['L'] * .47 - .06, u['L'] * .41
        x = u['w'] + u['a'] + .02; s.gantung = {'kiri': (x, -.03, u['B'] - u['L'] * .87), 'kanan': (-x, -.03, u['B'] - u['L'] * .87)}; a = {**s.AWAL, **awal}
        for q in s.gantung: a[q] = a[q] or s.gantung[q]
        s.J = {k: Jalur(v) for k, v in a.items()}; s.ucap = []; s.langkah = []; g = random.Random(id); s.kedip = []; t = g.uniform(.6, 2.5)
        while t < 400: s.kedip.append(t); t += g.uniform(2.2, 5.0)
        s.fasa = g.uniform(0, 6); s.dudukkah = False
    def k(s, t, d=.5, **m):
        for n, v in m.items(): s.J[n].k(t, d, s.gantung[n] if n in s.gantung and v is None else v)
        return s
    def raih(s, t, d, **m):
        """Seperti k() untuk kiri/kanan, tetapi titiknya di ruang dunia (memakai tempat dan arah tokoh pada t + d)."""
        x, y, z, h = (s.J[i](t + d) for i in ('x', 'y', 'z', 'hadap'))
        for n, w in m.items(): s.k(t, d, **{n: tuple(Matrix.Rotation(-R(h), 3, 'Z') @ (Vector(w) - Vector((x, y, z))))})
        return s
    def bicara(s, t, kata): s.ucap.append((t, kata))
    def jalan(s, t, d, x, y, langkah=.42):
        """Berjalan lurus ke (x, y); hadap diatur ke arah jalan."""
        x0, y0 = s.J['x'](1e9), s.J['y'](1e9); L = math.hypot(x - x0, y - y0); s.k(t, .35, hadap=math.degrees(math.atan2(x - x0, -(y - y0)))); s.k(t, d, x=x, y=y); s.langkah.append((t, d, L / langkah * math.pi))
    def duduk(s, tinggi):
        """Duduk di kursi setinggi `tinggi`: paha mendatar, betis tegak. Kain bawah (sarung, gamis) dibentuk ulang menjadi pangkuan."""
        t = s.t; u = t.u; s.dudukkah = True; tebal = u['d'] * .86
        for q in 'LR': t.gerak('paha.' + q, 86); t.gerak('lutut.' + q, -86)
        if 'rok' in t.p:
            o = max(t.p['rok'].children, key=lambda o: len(o.data.vertices)); b = o.data.materials[0]; o.hide_render = True; paha = u['P'] * .47; w = u['w'] + .012; tebal += .02
            for c, h, r in [((0, -paha * .5 - .02, 0), (w, paha * .5 + tebal * .62, tebal * .92), .07), ((0, -paha - .005, -u['P'] * .22), (w - .004, tebal * .80, u['P'] * .22 + tebal * .6), .06)]: baru(kotak(c, h, b, r, 6), (0, 0, 0), induk=t.p['rok'])
        s.k(-1, .01, z=tinggi + tebal - u['P'])
    def mulut(s, t):
        """Bentuk mulut dari huruf hidup kata yang sedang diucapkan."""
        for m, K in s.ucap:
            for w, a, z in K:
                a, z = m + a, m + z
                if not a - .04 <= t <= z + .04: continue
                V = [c for c in w.lower() if c in 'aiueo'] or ['a']; n = len(V); p = min(.999, max(0, (t - a) / max(.05, z - a))); i = int(p * n); e = abs(math.sin(math.pi * p * n)) ** .7; r = {'a': ('A', .95), 'i': ('E', .75), 'e': ('E', .95), 'o': ('O', 1.), 'u': ('O', .75)}[V[i]]; return r[0], r[1] * (.25 + .75 * e)
        return None
    def lengan(s, q, sasaran, putar):
        t = s.t; S = s.bahu[q] + t.p['badan'].location; M = t.p['badan'].rotation_euler.to_matrix(); d = M.inverted() @ (Vector(sasaran) - t.p['badan'].location) - s.bahu[q]; L = min(max(d.length, .05), (s.l1 + s.l2) * .999)
        e = math.pi - math.acos(max(-1, min(1, (s.l1 ** 2 + s.l2 ** 2 - L * L) / (2 * s.l1 * s.l2)))); v = Vector((0, 0, -s.l1)) + Matrix.Rotation(-e, 3, 'X') @ Vector((0, 0, -s.l2)); Q = v.rotation_difference(d) if d.length > 1e-5 else Quaternion()
        # siku mengarah ke bawah, sedikit ke belakang dan keluar
        n = d.normalized(); h = Vector((.45 if q == 'L' else -.45, .55, -1)); a, b = Q @ Vector((0, 0, -s.l1)), h - n * h.dot(n); a -= n * a.dot(n)
        if a.length > 1e-4 and b.length > 1e-4: Q = Quaternion(n, math.atan2(a.cross(b).dot(n), a.dot(b))) @ Q
        Q = Quaternion(n, R(putar)) @ Q; o = t.p['lengan.' + q]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Q; t.p['siku.' + q].rotation_euler = (-e, 0, 0)
    def atur(s, t):
        T = s.t; J = {k: j(t) for k, j in s.J.items()}; u = T.u; nap = math.sin(t * 1.55 + s.fasa) * J['napas']; f = None
        for a, d, n in s.langkah:
            if a < t < a + d: f = halus((t - a) / d) * n; kuat = min(1, (t - a) / .3, (a + d - t) / .3)
        s.R.location = (J['x'], J['y'], J['z']); s.R.rotation_euler = (0, 0, R(J['hadap'])); b = T.p['badan']
        if f is not None: T.jalan(f, .72 * kuat)
        elif not s.dudukkah:
            for n in ('paha', 'lutut', 'kaki'):
                for q in 'LR': T.p[f'{n}.{q}'].rotation_euler = (0, 0, 0)
            T.ikut_rok()
        b.location.z = u['P'] + .0022 * nap + (.010 * abs(math.cos(f)) if f is not None else 0); b.rotation_euler = (R(J['condong'] + .35 * nap), R(J['miring'] + .5 * math.sin(t * .6 + s.fasa)), R(3 * math.sin(f)) if f is not None else 0)
        for n, q in (('kiri', 'L'), ('kanan', 'R')):
            p = J[n]; g = s.gantung[n]; ay = 0
            if f is not None and math.dist(p, g) < .02: ay = .13 * math.sin(f + (math.pi if q == 'R' else 0)) * kuat; p = (p[0], p[1] + ay, p[2] + abs(ay) * .2)
            s.lengan(q, (p[0], p[1], p[2] + .003 * nap), J['siku_' + n]); T.genggam(q, J['g_' + n]); T.p['tangan.' + q].rotation_euler = [R(i) for i in J['t_' + n]]
        # tatapan: kepala menoleh lebih dulu, bola mata menutup sisanya
        bpy.context.view_layer.update(); m = b.matrix_world.inverted() @ Vector(J['lihat']); m -= Vector((0, 0, T.Hc - u['P'])); yaw = math.degrees(math.atan2(m.x, -m.y)); pit = math.degrees(math.atan2(-m.z, math.hypot(m.x, m.y))); y1 = max(-62, min(62, yaw * .84)); p1 = max(-24, min(34, pit * .8)); a, c, d = J['kepala']
        bic = s.mulut(t); ang = 1.6 * math.sin(t * 6.1 + s.fasa) if bic else 0
        T.p['kepala'].rotation_euler = (R(p1 + a + ang + .4 * nap), R(c + .8 * math.sin(t * .5 + s.fasa)), R(y1 + d + .8 * math.sin(t * .37 + s.fasa))); T.tatap(max(-1, min(1, (yaw - y1) / 14)), max(-1, min(1, -(pit - p1) / 14)))
        k = max([J['pejam']] + [1 - abs(t - z - .07) / .07 for z in s.kedip if abs(t - z - .07) < .07]); T.kedip(min(1, k)); T.alis(J['alis'], -J['kerut']); m = {n: J[n] for n in ('senyum', 'sedih', 'datar', 'O') if J[n] > .01}
        if bic: m = {n: v * .35 for n, v in m.items()}; m[bic[0]] = max(m.get(bic[0], 0), bic[1])
        T.ekspresi(**m)
    def pasang(s, o, q, p=(0, 0, 0), putar=(0, 0, 0)):
        """Tempel objek ke telapak tangan ('kiri' atau 'kanan'); titik asalnya di pergelangan, -Z ke arah jari."""
        return baru(o, p, putar, s.t.p['tangan.' + ('L' if q == 'kiri' else 'R')])

class Tampak:
    """Objek yang muncul dan hilang pada waktu tertentu: Tampak([o, ...], [(mulai, selesai), ...])."""
    def __init__(s, o, w): s.o, s.w = [i for r in (o if isinstance(o, list) else [o]) for i in [r, *r.children_recursive]], w; s.asal = [i.hide_render for i in s.o]
    def atur(s, t):
        a = any(x <= t < y for x, y in s.w)
        for i, h in zip(s.o, s.asal): i.hide_render = h or not a

def tanpa_kepala(p, w):
    """Sudut pandang tokoh: kepala dan badannya tidak digambar pada waktu w, lengannya tetap."""
    k = p.t.p['kepala']; o = [k, *k.children_recursive, *[i for i in p.t.p['badan'].children if i.type == 'MESH']]; asal = [i.hide_render for i in o]
    def f(t):
        a = any(x <= t < y for x, y in w)
        for i, h in zip(o, asal): i.hide_render = h or a
    return f
class Adegan:
    """Satu tempat. bidik(t, p0, a0, p1, a1, lensa, fokus, bukaan): bidikan sejak t, bergerak pelan dari (p0, a0) ke (p1, a1)."""
    def __init__(s, mulai, selesai): s.mulai, s.selesai, s.B, s.isi, s.tambahan = mulai, selesai, [], [], []; c = bpy.data.cameras.new('k'); c.sensor_fit, c.sensor_height, c.clip_start = 'VERTICAL', 36, .02; c.dof.use_dof = True; s.c = c; s.K = baru(bpy.data.objects.new('k', c)); bpy.context.scene.camera = s.K
    def pemain(s, id, **a): p = Pemain(id, **a); s.isi.append(p); return p
    def bidik(s, t, p0, a0, p1=None, a1=None, lensa=50, fokus=None, bukaan=2.8): s.B.append((t, Vector(p0), Vector(a0), Vector(p1 or p0), Vector(a1 or a0), lensa, fokus, bukaan))
    def atur(s, t):
        for i in s.isi: i.atur(t)
        for f in s.tambahan: f(t)
        i = max(j for j, b in enumerate(s.B) if b[0] <= t + 1e-6 or j == 0); a, p0, a0, p1, a1, l, fk, st = s.B[i]; z = s.B[i + 1][0] if i + 1 < len(s.B) else s.selesai; p = (t - a) / (z - a); p = .5 * p + .5 * halus(p); P, A = p0.lerp(p1, p), a0.lerp(a1, p)
        P = P + Vector((math.sin(t * .9), 0, math.sin(t * 1.3 + 1))) * .0025; s.K.location = P; s.K.rotation_euler = (A - P).to_track_quat('-Z', 'Y').to_euler(); s.c.lens = l; s.c.dof.aperture_fstop = st; f = Vector(fk) if fk else A; s.c.dof.focus_distance = max(.05, (f - P).dot((A - P).normalized()))
def mesin(sampel, l, t):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = sampel; y.use_adaptive_sampling = True; y.adaptive_threshold = .02; y.use_denoising = True; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.max_bounces = 6; y.diffuse_bounces = 3; y.glossy_bounces = 3; y.transmission_bounces = 4; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False
    r = sc.render; r.use_persistent_data = True; r.resolution_x, r.resolution_y = l, t; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    if os.environ.get('CEPAT') == '1':     # EEVEE: lebih cepat, cahaya pantul lebih sederhana
        sc.render.engine = 'BLENDER_EEVEE'; e = sc.eevee; e.taa_render_samples = sampel; e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'
