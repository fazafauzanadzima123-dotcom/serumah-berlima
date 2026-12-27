"""Benda rumah dibuat menurut foto asli di fundamental/film/foto (sumber dan lisensi: foto/sumber.json).

Meter, sumbu Blender: x kanan, y ke belakang, z atas; muka benda menghadap -Y.
Bagian yang bergerak adalah objek terpisah yang menempel ke poros (empty) di sumbu putar aslinya.
Contoh: k = Kipas(); k.putar(derajat); k.toleh(derajat). Poros lain ada di k.p.
"""
import bpy, bmesh, math, os, numpy as np
from mathutils import Matrix, Vector

ASET = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aset', 'bahan')
R = math.radians

# ---------- bahan ----------
def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.,)
_b = {}
def bahan(nama, warna, kasar=.4, logam=0., bintik=0., goresan=0., tembus=0., pancar=0., lapis=0., alfa=1.):
    """bintik: kasar permukaan plastik/cat; goresan: arah gosokan logam; keduanya membuat pantulan tidak rata."""
    if nama in _b: return _b[nama]
    m = bpy.data.materials.new(nama); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']
    for k, v in {'Base Color': lin(warna), 'Roughness': kasar, 'Metallic': logam, 'Transmission Weight': tembus, 'Coat Weight': lapis, 'Coat Roughness': .08, 'Alpha': alfa}.items(): p.inputs[k].default_value = v
    if pancar: p.inputs['Emission Color'].default_value = lin(warna); p.inputs['Emission Strength'].default_value = pancar
    c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); l.new(c.outputs['Object'], g.inputs['Vector'])
    q = n.new('ShaderNodeTexNoise'); q.inputs['Detail'].default_value = 4; l.new(g.outputs['Vector'], q.inputs['Vector'])
    if goresan: g.inputs['Scale'].default_value = (3, 400, 400); q.inputs['Scale'].default_value = 1
    else: q.inputs['Scale'].default_value = 9
    a = n.new('ShaderNodeMapRange'); a.inputs['To Min'].default_value = max(.02, kasar * .75); a.inputs['To Max'].default_value = min(1, kasar * 1.35); l.new(q.outputs['Fac'], a.inputs['Value']); l.new(a.outputs['Result'], p.inputs['Roughness'])
    if bintik or goresan:
        h = q
        if bintik: h = n.new('ShaderNodeTexNoise'); h.inputs['Scale'].default_value = 700; l.new(c.outputs['Object'], h.inputs['Vector'])
        b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bintik or goresan; b.inputs['Distance'].default_value = .0004; l.new(h.outputs['Fac'], b.inputs['Height']); l.new(b.outputs['Normal'], p.inputs['Normal'])
    _b[nama] = m; return m
def kayu(nama, tekstur, warna='#ffffff', skala=1., kasar=.45, putar=(0, 0, 0), gelap=1.):
    """Kayu dari foto bahan CC0 (warna, kasar, normal), diproyeksikan ke sisi benda."""
    if nama in _b: return _b[nama]
    m = bpy.data.materials.new(nama); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']
    c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (skala,) * 3; g.inputs['Rotation'].default_value = [R(i) for i in putar]; l.new(c.outputs['Object'], g.inputs['Vector'])
    def t(j):
        i = n.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{ASET}/{tekstur}-{j}.jpg', check_existing=True); i.projection = 'BOX'; i.projection_blend = .1; l.new(g.outputs['Vector'], i.inputs['Vector'])
        if j != 'warna': i.image.colorspace_settings.name = 'Non-Color'
        return i.outputs['Color']
    x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(t('warna'), x.inputs[6]); x.inputs[7].default_value = tuple(i * gelap for i in lin(warna)[:3]) + (1,); l.new(x.outputs[2], p.inputs['Base Color'])
    k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; l.new(t('kasar'), k.inputs[0]); k.inputs[1].default_value = kasar * 1.6; l.new(k.outputs[0], p.inputs['Roughness'])
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .25; b.inputs['Distance'].default_value = .002; s = n.new('ShaderNodeSeparateColor'); l.new(t('normal'), s.inputs[0]); l.new(s.outputs[0], b.inputs['Height']); l.new(b.outputs['Normal'], p.inputs['Normal'])
    _b[nama] = m; return m

# ---------- bentuk dasar ----------
def jaring(P, F, b, halus=True, sudut=35):
    me = bpy.data.meshes.new('j'); me.from_pydata([tuple(map(float, i)) for i in P], [], [list(map(int, i)) for i in F]); me.materials.append(b)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if halus: me.shade_smooth(); me.set_sharp_from_angle(angle=R(sudut))
    return bpy.data.objects.new('j', me)
def bubut(prof, b, N=64, poros='z', sudut=35):
    """Benda putar dari profil [(jari-jari, tinggi)]."""
    P, F, baris = [], [], []
    for r, h in prof:
        if r < 1e-6: baris.append([len(P)]); P.append((0, 0, h))
        else: baris.append(list(range(len(P), len(P) + N))); P += [(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), h) for i in range(N)]
    for A, B in zip(baris, baris[1:]):
        for i in range(N):
            j = (i + 1) % N; q = [A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]]; q = list(dict.fromkeys(q))
            if len(q) > 2: F.append(q)
    P = np.array(P); 
    if poros == 'y': P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], -1)   # tinggi profil mengarah ke depan (-Y)
    return jaring(P, F, b, sudut=sudut)
def kotak(c, h, b, tumpul=.004, seg=3, bentuk=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
    for v in bm.verts: v.co = Vector((v.co.x * h[0], v.co.y * h[1], v.co.z * h[2]))
    if bentuk:
        for v in bm.verts: v.co = Vector(bentuk(*v.co))
    if tumpul: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=tumpul, segments=seg, profile=.5, affect='EDGES')
    for v in bm.verts: v.co += Vector(c)
    me = bpy.data.meshes.new('j'); bm.to_mesh(me); bm.free(); me.materials.append(b); me.shade_smooth(); me.set_sharp_from_angle(angle=R(50)); return bpy.data.objects.new('j', me)
def kawat(garis, r, b, tutup=False, res=3):
    """Banyak kawat bulat dalam satu objek. garis: daftar deretan titik; r tunggal atau per titik."""
    c = bpy.data.curves.new('j', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1. if np.ndim(r) else r; c.bevel_resolution = res; c.use_fill_caps = True; c.materials.append(b)
    for g in garis:
        s = c.splines.new('POLY'); s.points.add(len(g) - 1); s.points.foreach_set('co', np.c_[np.asarray(g, float), np.ones(len(g))].ravel()); s.use_cyclic_u = tutup; s.use_smooth = True
        if np.ndim(r): s.points.foreach_set('radius', np.asarray(r, float))
    return bpy.data.objects.new('j', c)
def lengkung(titik, n=10):
    """Haluskan deretan titik (Catmull-Rom)."""
    T = np.array(titik, float); T = np.vstack([2 * T[0] - T[1], T, 2 * T[-1] - T[-2]]); o = []
    for i in range(1, len(T) - 2):
        for t in np.arange(n) / n: a, b, c, d = T[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array(o + [T[-2]])
def lingkar(r, N=96, y=0., z=0.): a = np.arange(N) * 2 * np.pi / N; return np.stack([r * np.cos(a), np.full(N, y), z + r * np.sin(a)], -1)
def tulisan(isi, besar, b, tebal=.0004):
    c = bpy.data.curves.new('j', 'FONT'); c.body = isi; c.size = besar; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = tebal; c.materials.append(b); o = bpy.data.objects.new('j', c); o.rotation_euler = (R(90), 0, 0); return o

class Benda:
    nama, bergerak = 'benda', ()
    def __init__(s): s.p, s.pos, s.o = {}, {}, {}; s.R = s.poros('akar', (0, 0, 0)); s.buat()
    def poros(s, n, p, induk=None):
        o = bpy.data.objects.new(f'{s.nama}.{n}', None); o.empty_display_size = .03; bpy.context.scene.collection.objects.link(o); s.p[n], s.pos[n] = o, Vector(p)
        if induk: o.parent = s.p[induk]; o.location = s.pos[n] - s.pos[induk]
        return o
    def isi(s, nama, n, o, geser=(0, 0, 0)):
        """Tempel objek ke poros n; titiknya ditulis dalam koordinat benda, jadi pusatnya digeser ke poros."""
        o.name = f'{s.nama}.{nama}'; bpy.context.scene.collection.objects.link(o); o.parent = s.p[n]; o.location = Vector(geser) - s.pos[n]; s.o.setdefault(nama, []).append(o); return o

# ---------- kipas berdiri: foto kipas-jaring (jaring, bilah), kipas-belakang (mesin), kipas-depan (tiang, alas) ----------
class Kipas(Benda):
    nama = 'kipas'; bergerak = ('kepala (menoleh)', 'dongak', 'baling', 'tombol 1-4', 'kenop toleh')
    def buat(s):
        hit, kaw, bil = bahan('plastik hitam', '#17181a', .38, bintik=.12), bahan('kawat hitam', '#0e0f10', .28, lapis=.4), bahan('bilah', '#202327', .22, lapis=.5)
        krom, abu = bahan('krom', '#d6d7d8', .12, 1.), bahan('plastik abu', '#7d8288', .4, bintik=.1); Z = 1.08
        s.isi('alas', 'akar', bubut([(0, 0), (.205, 0), (.212, .006), (.212, .014), (.200, .024), (.150, .034), (.075, .043), (.052, .052), (.046, .075), (.040, .09), (0, .09)], hit, 96))
        s.isi('tiang bawah', 'akar', bubut([(0, .08), (.0235, .08), (.0235, .62), (.0275, .625), (.0275, .665), (.022, .672), (0, .672)], hit)); s.isi('tiang atas', 'akar', bubut([(.0165, .6), (.0165, .86)], krom))
        s.isi('mur tinggi', 'akar', kawat([[(0, -.02, .645), (0, -.052, .645)]], .012, abu)); s.poros('panel', (0, 0, .87), 'akar')
        s.isi('kotak tombol', 'panel', kotak((0, -.004, .895), (.047, .036, .072), hit, .014, 4, lambda x, y, z: (x * (1 - .25 * (z > 0)), y - .012 * (z < 0), z)))
        for i in range(4):
            x = -.027 + i * .018; s.poros(f'tombol {i + 1}', (x, -.05, .872), 'panel'); s.isi(f'tombol {i + 1}', f'tombol {i + 1}', kotak((x, -.051, .872), (.0072, .008, .015), abu if i else bahan('tombol merah', '#b3261e', .35), .003))
        s.poros('kepala', (0, .012, .965), 'akar'); s.isi('leher', 'kepala', bubut([(0, .955), (.026, .955), (.026, .985), (.020, 1.0), (.018, 1.035), (0, 1.035)], hit), (0, .012, 0))
        s.poros('dongak', (0, .012, Z - .035), 'kepala'); s.isi('sendi', 'dongak', kawat([[(-.028, .012, Z - .035), (.028, .012, Z - .035)]], .017, hit)); s.isi('penyangga', 'dongak', kotak((0, .02, Z - .04), (.017, .035, .03), hit, .008))
        # mesin: silinder dengan ujung membulat dan celah udara
        m = [(0, -.128), (.030, -.127), (.050, -.118), (.061, -.102), (.066, -.08)] + [(r, h) for i in range(5) for r, h in ((.067, -.074 + i * .016), (.067, -.066 + i * .016), (.0625, -.065 + i * .016), (.0625, -.060 + i * .016))] + [(.066, .010), (.058, .022), (.040, .026), (0, .026)]
        s.isi('mesin', 'dongak', bubut(m, hit, 72, 'y'), (0, .012, Z)); s.poros('kenop toleh', (0, .065, Z + .06), 'dongak'); s.isi('kenop toleh', 'kenop toleh', bubut([(.004, Z + .055), (.004, Z + .078), (.0095, Z + .080), (.0095, Z + .094), (.007, Z + .097), (0, Z + .097)], abu, 24), (0, .065, 0))
        s.isi('poros besi', 'dongak', bubut([(.004, 0), (.004, .055), (0, .055)], krom, 20, 'y'), (0, 0, Z))
        # jaring: kawat miring berlawanan arah di depan dan belakang, bersilang seperti di foto
        def sisi(y0, dalam, cembung, puntir, N=100):
            g = []
            for i in range(N):
                t = np.linspace(0, 1, 15); r = dalam + (.226 - dalam) * t; a = 2 * np.pi * i / N + puntir * t; g.append(np.stack([r * np.cos(a), y0 + cembung * (1 - t**2.6), Z + r * np.sin(a)], -1))
            return g
        yt = -.052; dep = sisi(yt, .074, -.052, .42); bel = sisi(yt, .070, .046, -.42)
        s.isi('jaring depan', 'dongak', kawat(dep, .00115, kaw, res=1)); s.isi('jaring belakang', 'dongak', kawat(bel, .00115, kaw, res=1))
        for nm, r, y, w in (('bingkai', .2265, yt, .0052), ('cincin depan', .165, yt - .036, .0017), ('cincin belakang', .160, yt + .033, .0017), ('cincin mesin', .070, yt + .046, .004)): s.isi(nm, 'dongak', kawat([lingkar(r, 128, y, Z)], w, kaw, True))
        for a in (20, 110, 200, 290): x, z = .2275 * math.cos(R(a)), .2275 * math.sin(R(a)); o = s.isi('penjepit', 'dongak', kotak((0, 0, 0), (.006, .010, .009), hit, .002)); o.location = Vector((x, yt, Z + z)) - s.pos['dongak']; o.rotation_euler = (0, -R(a), 0)
        s.isi('piring tengah', 'dongak', bubut([(0, .064), (.030, .063), (.060, .058), (.072, .051), (.076, .046), (.076, .042), (.070, .042), (0, .046)], hit, 72, 'y'), (0, yt, Z)); s.isi('lencana', 'dongak', bubut([(0, .0665), (.020, .066), (.0225, .063)], krom, 48, 'y'), (0, yt, Z))
        # baling-baling: tiga bilah lebar berujung bulat pada satu pusat
        s.poros('baling', (0, yt, Z), 'dongak'); s.isi('pusat baling', 'baling', bubut([(0, .026), (.022, .025), (.034, .018), (.037, .006), (.037, -.020), (0, -.020)], bil, 48, 'y'), (0, yt, Z)); s.isi('mur baling', 'baling', bubut([(0, .038), (.008, .037), (.011, .032), (.011, .024)], abu, 24, 'y'), (0, yt, Z))
        nu, nv = 26, 21; P, F = [], []
        for k in range(3):
            q = len(P)
            for i in range(nu):
                u = i / (nu - 1); r = .032 + .170 * u; L = (.40 + .30 * min(1, u * 1.7)) * math.sqrt(max(0, 1 - max(0, (u - .72) / .28) ** 2.3)) + .012
                for j in range(nv): v = 2 * j / (nv - 1) - 1; a = 2 * math.pi * k / 3 + v * L + .34 * u; P.append((r * math.cos(a), yt - .002 + .021 * v * (1 - .35 * u) + .008 * v * v - .004, Z + r * math.sin(a)))
            F += [(q + i * nv + j, q + (i + 1) * nv + j, q + (i + 1) * nv + j + 1, q + i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
        o = s.isi('bilah', 'baling', jaring(P, F, bil)); w = o.modifiers.new('tebal', 'SOLIDIFY'); w.thickness = .0022
        s.isi('kabel', 'akar', kawat([lengkung([(0, .03, .86), (.004, .05, .70), (-.004, .042, .40), (.01, .06, .10), (.05, .19, .012), (.17, .33, .004), (.36, .36, .004)])], .0033, hit))
    def putar(s, d): s.p['baling'].rotation_euler.y = R(d)
    def toleh(s, d): s.p['kepala'].rotation_euler.z = R(d)
    def dongak(s, d): s.p['dongak'].rotation_euler.x = R(-d)
    def tekan(s, i): 
        for j in range(1, 5): s.p[f'tombol {j}'].location.y = s.pos[f'tombol {j}'].y - s.pos['panel'].y + (.005 if j == i else 0)
    def gerakkan(s, t): s.putar(t * 337); s.toleh(40 * math.sin(t * .8)); s.tekan(2)

# ---------- kompor tiga tungku: foto kompor ----------
class Kompor(Benda):
    nama = 'kompor'; bergerak = ('kenop 1-3', 'api 1-3', 'tatakan 1-3')
    TUNGKU = ((-.225, .02), (.0, .085), (.225, .02))
    def buat(s):
        baja, hit, bak = bahan('baja gosok', '#b9b4a8', .27, 1., goresan=.25), bahan('enamel hitam', '#0c0c0d', .2, lapis=.6), bahan('besi tuang', '#1b1a1a', .6, bintik=.5)
        tung, mer, krom = bahan('kepala tungku', '#8c8a86', .5, .9, bintik=.4), bahan('garis merah', '#e2371f', .4), bahan('krom', '#d6d7d8', .12, 1.); kar = bahan('karet', '#151515', .8)
        s.isi('badan', 'akar', kotak((0, 0, .066), (.36, .195, .042), baja, .006, 4, lambda x, y, z: (x * (1.0 if z < 0 else .985), y + (.022 if z > 0 and y < 0 else 0), z)))
        for x in (-.3, .3):
            for y in (-.15, .15): s.isi('kaki', 'akar', bubut([(0, 0), (.016, 0), (.018, .004), (.018, .026), (0, .026)], kar, 24), (x, y, 0))
        t = .108; api = bpy.data.materials.new('api'); api.use_nodes = True; n, l = api.node_tree.nodes, api.node_tree.links; n.clear()
        e, tr, mx, out, lw, ge, rm = [n.new('ShaderNode' + i) for i in ('Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'LayerWeight', 'TexCoord', 'ValToRGB')]
        se = n.new('ShaderNodeSeparateXYZ'); l.new(ge.outputs['Generated'], se.inputs[0]); l.new(se.outputs['Z'], rm.inputs[0]); rm.color_ramp.elements[0].color = (.02, .10, 1, 1); rm.color_ramp.elements[1].color = (.25, .55, 1, 1); e.inputs['Strength'].default_value = 9
        l.new(rm.outputs[0], e.inputs['Color']); lw.inputs[0].default_value = .35; mt = n.new('ShaderNodeMapRange'); mt.inputs['To Min'].default_value = .55; mt.inputs['To Max'].default_value = .05; l.new(lw.outputs['Facing'], mt.inputs[0]); l.new(mt.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
        for i, (x, y) in enumerate(s.TUNGKU, 1):
            k = 1 if i != 2 else .86; g = (x, y, t)
            s.isi('piring baja', 'akar', bubut([(.112 * k, .0002), (.110 * k, .003), (.100 * k, .003), (.096 * k, -.006)], baja, 72), g); s.isi('mangkuk', 'akar', bubut([(.103 * k, .0034), (.098 * k, .0012), (.045, .0008), (0, .0008)], hit, 72), g)
            s.isi('kepala tungku', 'akar', bubut([(0, -.016), (.030 * k, -.016), (.030 * k, .004), (.040 * k, .008), (.041 * k, .017), (.036 * k, .021), (.022 * k, .0225), (.016 * k, .021), (.013 * k, .006), (0, .006)], tung, 48), g)
            lub = [[(math.cos(a) * r * k, math.sin(a) * r * k, z) for r, z in ((.0385, .0128), (.0418, .0128))] for a in np.linspace(0, 2 * np.pi, 36, endpoint=False)]; s.isi('lubang gas', 'akar', kawat(lub, .0012, hit, res=1), g)
            nm = f'tatakan {i}'; s.poros(nm, g, 'akar'); s.isi(nm, nm, bubut([(.099 * k, .002), (.101 * k, .008), (.097 * k, .012), (.082 * k, .010), (.080 * k, .004), (.099 * k, .002)], bak, 72), g)
            for a in (45, 135, 225, 315):
                o = s.isi(nm, nm, kotak((.066 * k, 0, .021), (.034 * k, .0032, .012), bak, .0018, 2, lambda p, q, r: (p, q, r + (.006 if r > 0 and p < 0 else 0) - (0 if r > 0 or p > 0 else -.008))), g); o.rotation_euler.z = R(a + (0 if i != 2 else 0))
            nm = f'api {i}'; s.poros(nm, (x, y, t + .013), 'akar'); P, F = [], []
            for a in np.linspace(0, 2 * np.pi, 36, endpoint=False):
                q = len(P); c = np.array([math.cos(a), math.sin(a), 0]); w = np.array([-math.sin(a), math.cos(a), 0]); v = np.array([0, 0, 1.])
                for u in np.linspace(0, 1, 7):
                    m = c * (.041 * k + .017 * math.sin(u * 1.9)) + v * (.026 * u**1.3); rr = .0030 * (1 - u) ** .6 * (.75 + .9 * u) + .0001
                    for h in range(6): P.append(m + rr * (w * math.cos(h * math.pi / 3) + (c * .6 + v * .4) * math.sin(h * math.pi / 3)) + np.array([x, y, t + .013]))
                F += [(q + b * 6 + h, q + b * 6 + (h + 1) % 6, q + (b + 1) * 6 + (h + 1) % 6, q + (b + 1) * 6 + h) for b in range(6) for h in range(6)]
            s.isi(nm, nm, jaring(P, F, api)); s.p[nm].scale = (0, 0, 0)
            nm = f'kenop {i}'; kx, kz, ky = (-.225, 0, .225)[i - 1], .066, -.186; s.poros(nm, (kx, ky, kz), 'akar'); s.isi('ring kenop', 'akar', bubut([(.027, 0), (.027, .003), (.0245, .0055), (.0225, .003), (.0225, 0)], krom, 48, 'y'), (kx, ky, kz))
            s.isi(nm, nm, bubut([(0, .012), (.017, .012), (.0205, .010), (.0215, .002), (.0215, 0)], hit, 48, 'y'), (kx, ky, kz)); s.isi(nm, nm, kotak((0, -.018, 0), (.0205, .010, .0062), hit, .003, 3), (kx, ky, kz)); s.isi(nm, nm, kotak((.010, -.0282, 0), (.0095, .0006, .0019), mer, .0003, 1), (kx, ky, kz))
            s.p[nm].rotation_euler.y = 0
    def nyala(s, i, besar=1., t=0.):
        """Kenop berputar dan api ikut membesar; t memberi getaran api."""
        s.p[f'kenop {i}'].rotation_euler.y = R(-90 * min(1, besar * 1.2) if besar else 0); k = besar * (1 + .05 * math.sin(t * 31) + .04 * math.sin(t * 47 + i)); s.p[f'api {i}'].scale = (min(1, besar * 3), min(1, besar * 3), k)
    def gerakkan(s, t): s.nyala(1, min(1, t / 1.5), t); s.nyala(3, .5 + .4 * math.sin(t * 2), t)

# ---------- gayung hijau: foto gayung ----------
class Gayung(Benda):
    nama = 'gayung'; bergerak = ('air (permukaan)',)
    def buat(s):
        h = bahan('plastik gayung', '#07861c', .3, bintik=.08, lapis=.25); t, r0, r1 = .098, .0715, .0825
        s.isi('mangkuk', 'akar', bubut([(0, .0), (r0 - .008, 0), (r0 - .002, .002), (r0, .008), (r1, t - .004), (r1 + .004, t - .003), (r1 + .0045, t), (r1, t + .0015), (r1 - .003, t - .001), (r0 - .0025, .010), (r0 - .010, .004), (0, .004)], h, 96, sudut=50))
        # gagang melengkung, menyempit di tengah, ujung bertakik dan berlubang gantungan
        n, m = 34, 9; P, F = [], []
        for i in range(n):
            u = i / (n - 1); x = r1 - .002 + u * .150; w = .012 * (1 - u) ** 5 + .0135 + .0035 * u**2; z = t - .004 + .012 * math.sin(u * math.pi * .9) - .012 * u * u; dp = .020 * (1 - u) ** 4 + .009 + .007 * u**6
            for j in range(m): v = 2 * j / (m - 1) - 1; P.append((x + .006 * (1 - v * v) * (u > .97), w * v, z - dp * abs(v) ** 6))
        F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]
        F = [f for f in F if not (.186 < np.mean([P[q][0] for q in f]) < .206 and abs(np.mean([P[q][1] for q in f])) < .005)]
        o = s.isi('gagang', 'akar', jaring(P, F, h)); w = o.modifiers.new('tebal', 'SOLIDIFY'); w.thickness = .003; w = o.modifiers.new('halus', 'SUBSURF'); w.levels = w.render_levels = 2
        s.poros('air', (0, 0, .07), 'akar'); s.isi('air', 'air', bubut([(0, .07), (.0755, .07)], bahan('air', '#cfe9ee', .03, tembus=1.), 64)); s.p['air'].scale = (0, 0, 0)
    def isi_air(s, v): s.p['air'].scale = (v > 0,) * 3; s.p['air'].location.z = .02 + .06 * v
    def gerakkan(s, t): s.R.rotation_euler = (R(18 * math.sin(t * 2)), 0, 0)

# ---------- keran dinding: foto gayung (keran di atas bak) ----------
class Keran(Benda):
    nama = 'keran'; bergerak = ('tuas', 'air')
    def buat(s):
        k = bahan('krom kusam', '#aeb0b1', .22, 1., bintik=.05); s.isi('piringan', 'akar', bubut([(0, 0), (.026, 0), (.026, .004), (.020, .008), (.013, .010), (0, .010)], k, 48, 'y'))
        s.isi('badan', 'akar', kawat([lengkung([(0, 0, 0), (0, -.030, 0), (0, -.055, 0), (0, -.070, -.004), (0, -.078, -.018), (0, -.079, -.044)])], .0095, k, res=6)); s.isi('cincin', 'akar', bubut([(.0095, -.044), (.0118, -.044), (.0118, -.030), (.0095, -.028)], k, 32), (0, -.079, 0))
        s.isi('mur', 'akar', bubut([(0, .038), (.0145, .038), (.0145, .022), (0, .022)], k, 6, 'y', 20)); s.isi('batang', 'akar', bubut([(0, 0), (.0105, 0), (.0105, .016), (.006, .019), (.006, .026), (0, .026)], k, 32), (0, -.050, .006))
        s.poros('tuas', (0, -.050, .030), 'akar'); s.isi('tuas', 'tuas', kotak((-.012, -.050, .034), (.026, .0075, .0032), k, .0026, 3, lambda x, y, z: (x, y * (1.25 if x < 0 else .9), z + (.004 if x < 0 else 0))))
        s.poros('air', (0, -.079, -.046), 'akar'); s.isi('air', 'air', bubut([(.0062, -.046), (.0050, -.09), (.0044, -.20), (.0042, -.45)], bahan('air', '#cfe9ee', .03, tembus=1.), 20), (0, -.079, 0)); s.p['air'].scale = (0, 0, 0)
    def buka(s, v): s.p['tuas'].rotation_euler.z = R(90 * v); a = min(1, v * 2); s.p['air'].scale = (a, a, 1 if v > .02 else 0)
    def gerakkan(s, t): s.buka(.5 - .5 * math.cos(t * 1.5))

# ---------- bak mandi berubin: foto gayung (ubin putih, tepi bulat krem) dan bak-mandi ----------
class Bak(Benda):
    nama = 'bak'; bergerak = ('air (naik turun)',)
    def buat(s, w=.90, d=.85, h=.72, tb=.13):
        ub, tep, nat = bahan('ubin putih', '#ddd8cd', .16, lapis=.5), bahan('ubin tepi', '#cda792', .2, lapis=.4), bahan('nat', '#8d7764', .9); W, D = w / 2, d / 2; g = .0024
        for c, k in (((-W + tb / 2, 0, h / 2), (tb / 2, D - tb, h / 2)), ((W - tb / 2, 0, h / 2), (tb / 2, D - tb, h / 2)), ((0, -D + tb / 2, h / 2), (W, tb / 2, h / 2)), ((0, D - tb / 2, h / 2), (W, tb / 2, h / 2)), ((0, 0, .10), (W - tb, D - tb, .10))): s.isi('beton', 'akar', kotak(c, [k[0] - .003 * (k[0] > .3), k[1] - .003 * (k[1] == tb / 2), k[2] - .003], nat, 0))
        def ubin(c, k): s.isi('ubin', 'akar', kotak(c, [max(i - g, .003) for i in k], ub, .0012, 2))
        nx, nz, ny = 5, 3, 4; zt = h - .035
        for j in range(nz):
            z = zt * (j + .5) / nz
            for i in range(nx): ubin((-W + w * (i + .5) / nx, -D, z), (w / nx / 2, .004, zt / nz / 2))
            for i in range(ny):
                for q in (-1, 1): ubin((q * W, -D + d * (i + .5) / ny, z), (.004, d / ny / 2, zt / nz / 2))
        iw, idd = w - 2 * tb, d - 2 * tb
        for i in range(4):
            for j in range(3):
                z = .2 + (h - .2) * (j + .5) / 3
                for q in (-1, 1): ubin((q * iw / 2, -idd / 2 + idd * (i + .5) / 4, z), (.004, idd / 8, (h - .2) / 6)); ubin((-iw / 2 + iw * (i + .5) / 4, q * idd / 2, z), (iw / 8, .004, (h - .2) / 6))
        for i in range(nx): x = -W + .018 + (w - .036) * (i + .5) / nx; [ubin((x, q * (D - tb / 2 - .009), h - .001), ((w - .036) / nx / 2, tb / 2 - .009, .004)) for q in (-1, 1)]
        for i in range(ny - 1):
            for q in (-1, 1): ubin((q * (W - tb / 2 - .009), -D + tb + idd * (i + .5) / (ny - 1), h - .001), (tb / 2 - .009, idd / (ny - 1) / 2, .004))
        # tepi luar: potongan ubin seperempat lingkaran sepanjang 4,5 cm
        r = .030; a = np.linspace(0, math.pi / 2, 7)
        def tepi(p, arah, ke, n):
            for i in range(n[1]):
                L = n[0] / n[1] / 2 - .0018; m = Vector(p) + Vector(arah) * (n[0] * (i + .5) / n[1]); P = [m + Vector(arah) * e * L + Vector(ke) * (r * math.cos(b) - r + .006) + Vector((0, 0, r * math.sin(b) - r + .005)) for e in (-1, 1) for b in a] + [m + Vector(arah) * e * L + Vector(ke) * -r + Vector((0, 0, -r)) for e in (-1, 1)]
                k = len(a); s.isi('tepi', 'akar', jaring(P, [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)] + [list(range(k)) + [2 * k], list(range(k, 2 * k)) + [2 * k + 1]], tep))
        tepi((-W, -D, h), (1, 0, 0), (0, -1, 0), (w, 20)); tepi((-W, -D, h), (0, 1, 0), (-1, 0, 0), (d, 19)); tepi((W, -D, h), (0, 1, 0), (1, 0, 0), (d, 19))
        air = bahan('air bak', '#b9dfe2', .02, tembus=1.); n = air.node_tree.nodes; l = air.node_tree.links; q = n.new('ShaderNodeTexNoise'); q.noise_dimensions = '4D'; q.inputs['Scale'].default_value = 7; b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .45; b.inputs['Distance'].default_value = .03; l.new(q.outputs['Fac'], b.inputs['Height']); l.new(b.outputs['Normal'], n['Principled BSDF'].inputs['Normal']); s.riak = q
        s.poros('air', (0, 0, h - .12), 'akar'); s.isi('air', 'air', jaring([(-iw / 2, -idd / 2, h - .12), (iw / 2, -idd / 2, h - .12), (iw / 2, idd / 2, h - .12), (-iw / 2, idd / 2, h - .12)], [(0, 1, 2, 3)], air))
    def gerakkan(s, t): s.riak.inputs['W'].default_value = t * .6; s.p['air'].location.z = s.pos['air'].z + .01 * math.sin(t * 2)

# ---------- jam dinding merah: foto jam ----------
class Jam(Benda):
    nama = 'jam'; bergerak = ('jarum jam', 'jarum menit')
    def buat(s):
        mer, put, hit, krom = bahan('cat merah jam', '#5c0a10', .3, lapis=.25), bahan('muka jam', '#f0ede4', .6), bahan('tinta', '#171515', .6), bahan('krom', '#d6d7d8', .12, 1.); jm = bahan('jarum merah', '#7a0a10', .45)
        s.isi('bingkai', 'akar', bubut([(0, 0), (.150, 0), (.160, .006), (.163, .020), (.160, .036), (.152, .044), (.146, .042), (.144, .036)], mer, 128, 'y')); s.isi('ring krom', 'akar', bubut([(.144, .036), (.1435, .040), (.139, .038), (.137, .022)], krom, 128, 'y')); s.isi('muka', 'akar', bubut([(0, .020), (.138, .020)], put, 96, 'y'))
        for i in range(1, 13): a = R(90 - 30 * i); s.isi('angka', 'akar', tulisan(str(i), .034, hit), (.112 * math.cos(a), -.0205, .112 * math.sin(a)))
        for i in range(60): a = R(6 * i); r = .0018 if i % 5 == 0 else .0009; s.isi('titik', 'akar', bubut([(0, .0207), (r, .0206)], hit, 12, 'y'), (.090 * math.cos(a), 0, .090 * math.sin(a)))
        def jarum(L, w, y): return jaring([(-w * .5, y, -.024), (w * .5, y, -.024), (w, y, 0), (w * .75, y, L * .72), (0, y, L), (-w * .75, y, L * .72), (-w, y, 0)] + [(0, y - .0012, -.024), (0, y - .0012, L * .72)], [(0, 1, 7), (1, 2, 7), (2, 3, 8, 7), (3, 4, 8), (4, 5, 8), (5, 6, 7, 8), (6, 0, 7)], jm)
        for nm, L, w, y in (('jarum jam', .068, .0048, -.024), ('jarum menit', .100, .0040, -.027)): s.poros(nm, (0, y, 0), 'akar'); s.isi(nm, nm, jarum(L, w, y))
        s.isi('pusat', 'akar', bubut([(0, .031), (.005, .030), (.006, .022)], jm, 24, 'y'))
        s.isi('kaca', 'akar', bubut([(0, .042), (.07, .041), (.139, .036)], bahan('kaca', '#ffffff', .01, tembus=1.), 96, 'y')).visible_shadow = False
    def pukul(s, j, m): s.p['jarum menit'].rotation_euler.y = R(6 * m); s.p['jarum jam'].rotation_euler.y = R(30 * (j % 12 + m / 60))
    def gerakkan(s, t): m = 35 + t * 20; s.pukul(10 + m // 60, m % 60)

# ---------- wajan dan sutil kayu: foto wajan, wajan-atas ----------
class Wajan(Benda):
    nama = 'wajan'; bergerak = ('sutil', 'isi (tempe 1-7)')
    def buat(s):
        b = bahan('besi wajan', '#1d1b1a', .34, .75, bintik=.25); ky = kayu('kayu sutil', 'kitchen_wood', '#ffe2ad', 2.2, .6); u = np.linspace(0, 1, 18); luar = [(.02 + .145 * x, .075 * x**1.9) for x in u]; dalam = [(r - .0025, z + .0025) for r, z in luar[::-1]]
        s.isi('badan', 'akar', bubut([(0, 0)] + luar + [(.1665, .0765)] + dalam + [(0, .0025)], b, 96, sudut=60)); s.isi('gagang', 'akar', kawat([lengkung([(-.155, 0, .068), (-.20, 0, .082), (-.26, 0, .092), (-.36, 0, .100)])], .0095, b, res=6))
        s.isi('kuping', 'akar', kawat([[(.158 + .048 * math.sin(a), -.033 * math.cos(a), .071 + .014 * math.sin(a)) for a in np.linspace(0, math.pi, 28)]], .0058, b, res=5))
        for x, y in ((-.152, .012), (-.152, -.012), (.150, .034), (.150, -.034)): s.isi('paku', 'akar', bubut([(0, .005), (.004, .004), (.006, 0)], bahan('krom kusam', '#aeb0b1', .22, 1., bintik=.05), 16), (x, y, .066))
        my = bahan('minyak', '#c98a1e', .04, tembus=.9); s.isi('minyak', 'akar', bubut([(0, .013), (.081, .013)], my, 64)); rng = np.random.default_rng(3)
        for i in range(7):
            a = 2 * math.pi * i / 6; x, y = (0, 0) if i == 6 else (.052 * math.cos(a), .052 * math.sin(a)); nm = f'tempe {i + 1}'; s.poros(nm, (x, y, .015), 'akar'); s.isi(nm, nm, tempe(rng.uniform(.9, 1.08)), (x, y, .013 if i == 6 else .017)); s.p[nm].rotation_euler = (0, 0, rng.uniform(0, 6))
        s.poros('sutil', (.05, -.01, .018), 'akar'); g = (.05, -.01, .018)
        P, F = [], []; n, m = 30, 12
        for i in range(n):
            v = i / (n - 1); L = .30 * v; w = .030 * (1 - min(1, v / .36) ** 3) + .0085; tt = .0022 + .0055 * min(1, v / .4)
            for j in range(m): a = 2 * math.pi * j / m; c, d = math.cos(a), math.sin(a); P.append((g[0] + w * math.copysign(abs(c) ** .6, c) * (1 if v < .985 else .6) * 1., g[1] + tt * math.copysign(abs(d) ** .7, d), g[2] + L - .012 * (1 - (c * c)) * (v == 0)))
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))]
        s.isi('sutil', 'sutil', jaring(P, F, ky, sudut=70)); s.p['sutil'].rotation_euler = (R(-20), R(48), 0)
    def aduk(s, t): s.p['sutil'].location = s.pos['sutil'] + Vector((.03 * math.cos(t * 3), .035 * math.sin(t * 3), .004 * math.sin(t * 6))); s.p['sutil'].rotation_euler = (R(-20 + 8 * math.sin(t * 3)), R(48 + 5 * math.cos(t * 3)), 0)
    def gerakkan(s, t): s.aduk(t)
def tempe(k=1., gosong=False):
    """Tempe goreng menurut foto tempe: potongan segitiga, butir kedelai keemasan yang menonjol."""
    m = _b.get(f'tempe{gosong}')
    if not m:
        m = bahan(f'tempe{gosong}', '#b9762c', .5); n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; c = n.new('ShaderNodeTexCoord'); v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 175; l.new(c.outputs['Object'], v.inputs['Vector']); r = n.new('ShaderNodeValToRGB'); l.new(v.outputs['Distance'], r.inputs[0])
        a, b = ('#3a2010', '#120a06') if gosong else ('#c08a35', '#7d4c18'); r.color_ramp.elements[0].color = lin(a); r.color_ramp.elements[1].color = lin(b); r.color_ramp.elements[1].position = .7; l.new(r.outputs[0], p.inputs['Base Color'])
        u = n.new('ShaderNodeBump'); u.invert = True; u.inputs['Strength'].default_value = 1.; u.inputs['Distance'].default_value = .0024; l.new(v.outputs['Distance'], u.inputs['Height']); l.new(u.outputs['Normal'], p.inputs['Normal'])
    T = [(-.029 * k, -.018 * k), (.029 * k, -.018 * k), (0, .027 * k)]; o = jaring([(x, y, z) for z in (0, .011) for x, y in T], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], m)
    e = o.modifiers.new('tumpul', 'BEVEL'); e.width = .003; e.segments = 3; return o

# ---------- pintu kamar mandi: foto pintu (kusen, ventilasi, papan nama, gagang), pintu-panel (panel) ----------
class Pintu(Benda):
    nama = 'pintu'; bergerak = ('daun', 'gagang', 'lidah kunci')
    def buat(s, w=.74, h=2.0, atas=.42, papan='KAMAR MANDI'):
        kus = kayu('kayu kusen', 'kitchen_wood', '#a4532f', .9, .4, (0, 90, 0), .55); dn = kayu('kayu daun', 'dark_wood', '#8f8a80', .8, .45, (0, 90, 0), .62); kun = bahan('kuningan', '#c9a14e', .2, 1., bintik=.05); W = w / 2; k = .055; T = h + atas
        for q in (-1, 1): s.isi('kusen', 'akar', kotak((q * (W + k / 2), 0, (T + k * 2) / 2), (k / 2, .065, (T + k * 2) / 2), kus, .005))
        for z in (h + k / 2, T + k * 1.5): s.isi('kusen', 'akar', kotak((0, 0, z), (W, .060, k / 2), kus, .005))
        for i in range(7): s.isi('jeruji', 'akar', kotak((-W + w * (i + 1) / 8, 0, h + k + atas / 2), (.008, .011, atas / 2), kus, .003))
        # daun: engsel di kanan, gagang di kiri, seperti foto
        s.poros('daun', (W - .003, -.030, 0), 'akar'); y, t = -.012, .018; a, L, Z0 = .105, w - .008, .012; H = h - .016; x0 = -W + .004
        for x in (x0 + a / 2, x0 + L - a / 2): s.isi('daun', 'daun', kotak((x, y, Z0 + H / 2), (a / 2, t, H / 2), dn, .003))
        for z0, z1 in ((Z0, Z0 + .20), (Z0 + .86, Z0 + .98), (Z0 + H - .12, Z0 + H)): s.isi('daun', 'daun', kotak((x0 + L / 2, y, (z0 + z1) / 2), (L / 2 - a + .001, t - .0004, (z1 - z0) / 2), dn, .003))
        for z0, z1 in ((Z0 + .20, Z0 + .86), (Z0 + .98, Z0 + H - .12)):
            c, e = (x0 + L / 2, y, (z0 + z1) / 2), (L / 2 - a, (z1 - z0) / 2); s.isi('panel', 'daun', kotak(c, (e[0] + .002, .006, e[1] + .002), dn, 0)); s.isi('panel', 'daun', kotak(c, (e[0] - .016, .0135, e[1] - .016), dn, .012, 2))
        for z in (.25, 1.0, h - .25): s.isi('engsel', 'daun', bubut([(0, z - .05), (.0065, z - .05), (.0065, z + .05), (0, z + .05)], kun, 20), (W - .001, -.036, 0))
        gx, gz = x0 + .052, 1.02; s.poros('gagang', (gx, y - t, gz), 'daun')
        for q in (-1, 1): s.isi('pelat gagang', 'daun', kotak((gx, y + q * (t + .0015), gz - .035), (.021, .0022, .115), kun, .002)); s.isi('lubang kunci', 'daun', bubut([(0, 0), (.0042, .0001)], bahan('tinta', '#171515', .6), 16, 'y'), (gx, y - t - .0039, gz - .085)) if q < 0 else None
        for q in (-1, 1):
            yy = y + q * t; s.isi('gagang', 'gagang', kawat([lengkung([(gx, yy, gz), (gx, yy + q * .030, gz), (gx + .006, yy + q * .046, gz), (gx + .030, yy + q * .053, gz + .003), (gx + .070, yy + q * .052, gz + .004), (gx + .105, yy + q * .050, gz - .006), (gx + .122, yy + q * .046, gz - .016)])], .0085, kun, res=6))
            s.isi('leher gagang', 'gagang', kawat([[(gx, yy, gz), (gx, yy + q * .010, gz)]], .013, kun, res=6))
        s.poros('lidah', (x0, y, gz - .01), 'daun'); s.isi('lidah kunci', 'lidah', kotak((x0 - .004, y, gz - .01), (.008, .006, .010), kun, .001))
        put, hit = bahan('papan nama', '#d9d9d6', .35), bahan('tinta', '#171515', .6); s.isi('papan', 'daun', kotak((0, y - t - .0025, 1.56), (.135, .0025, .032), put, .0015)); s.isi('tulisan', 'daun', tulisan(papan, .034, hit), (0, y - t - .0055, 1.56))
        for q in (-1, 1): s.isi('sekrup', 'daun', bubut([(0, .0015), (.003, .0010), (.0036, 0)], kun, 16, 'y'), (q * .126, y - t - .005, 1.56))
    def buka(s, d): s.p['daun'].rotation_euler.z = R(-d)      # engsel kanan: terbuka ke dalam kamar mandi (+Y)
    def tekan(s, v): s.p['gagang'].rotation_euler.y = R(38 * v); s.p['lidah'].location.x = s.pos['lidah'].x - s.pos['daun'].x + .010 * v
    def gerakkan(s, t): v = min(1, t / .5) if t < 1 else max(0, 1 - (t - 1.2) / .4) if t > 1.2 else 1; s.tekan(v); u = min(1, max(0, (t - .8) / 1.8)); s.buka(65 * u * u * (3 - 2 * u))

SEMUA = dict(kipas=Kipas, kompor=Kompor, gayung=Gayung, keran=Keran, bak=Bak, jam=Jam, wajan=Wajan, pintu=Pintu)
