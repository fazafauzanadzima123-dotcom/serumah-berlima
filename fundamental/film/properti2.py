"""Benda tambahan untuk Part 2: uap, kucing, gerobak, spanduk, obeng, kaleng jahit, amplop. Muka benda menghadap -Y."""
from properti import *

def uap(p, lebar=.34, tinggi=.62, kuat=.30, n=3):
    """Uap naik: beberapa lembar tembus pandang dengan kabut yang bergerak. Mengembalikan f(t)."""
    m = bpy.data.materials.new('uap'); m.use_nodes = True; N, l = m.node_tree.nodes, m.node_tree.links; N.clear(); T = lambda i: N.new('ShaderNode' + i)
    out, mx, tr, em, co, mp, nz, sp, rm = T('OutputMaterial'), T('MixShader'), T('BsdfTransparent'), T('BsdfDiffuse'), T('TexCoord'), T('Mapping'), T('TexNoise'), T('SeparateXYZ'), T('MapRange')
    em.inputs[0].default_value = (1, 1, 1, 1); mp.inputs['Scale'].default_value = (7, 7, 3.6); nz.inputs['Detail'].default_value = 5; nz.inputs['Distortion'].default_value = 1.1; l.new(co.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs['Vector']); l.new(co.outputs['UV'], sp.inputs[0])
    rm.inputs['From Min'].default_value, rm.inputs['From Max'].default_value = .45, .72; l.new(nz.outputs['Fac'], rm.inputs['Value'])
    def h(op, a, b):
        k = T('Math'); k.operation = op; k.use_clamp = True
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): k.inputs[i].default_value = v
            else: l.new(v, k.inputs[i])
        return k.outputs[0]
    X, Y = sp.outputs[0], sp.outputs[1]; sisi = h('MULTIPLY', h('MULTIPLY', X, h('SUBTRACT', 1., X)), 4.); atas = h('MULTIPLY', h('SUBTRACT', 1., Y), h('MULTIPLY', Y, 6.)); l.new(h('MULTIPLY', h('MULTIPLY', h('MULTIPLY', sisi, sisi), atas), h('MULTIPLY', rm.outputs['Result'], kuat)), mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    for i in range(n):
        o = bidang([(-lebar / 2, 0, 0), (lebar / 2, 0, 0), (lebar / 2, 0, tinggi), (-lebar / 2, 0, tinggi)], m); o.location = (p[0], p[1] + (i - (n - 1) / 2) * .055, p[2]); u = o.data.uv_layers.new(name='u')
        for q in o.data.polygons[0].loop_indices: v = o.data.vertices[o.data.loops[q].vertex_index].co; u.data[q].uv = (v.x / lebar + .5, v.z / tinggi)
        o.visible_shadow = False
    return lambda t: setattr(mp.inputs['Location'], 'default_value', (.12 * math.sin(t * .5), t * .10, -t * .75))

def kucing():
    """Kucing oranye bergaya kotak, duduk menghadap -Y. Poros: 'kepala', 'ekor'."""
    r = kosong('kucing'); o, p, h = G.kain('bulu oranye', '#d98a35', 'terry_cloth', 9, .5), G.kain('bulu putih', '#f4ead9', 'terry_cloth', 9, .5), bahan('mata kucing', '#171310', .08, lapis=1.); m = bahan('hidung kucing', '#d77f7b', .5); g = G.kain('belang', '#a85f1d', 'terry_cloth', 9, .5)
    baru(kotak((0, .03, .085), (.058, .075, .085), o, .035, 6), induk=r); baru(kotak((0, -.046, .085), (.036, .012, .060), p, .012, 4), induk=r)
    for q in (1, -1): baru(kotak((q * .030, -.060, .030), (.017, .020, .032), p, .012, 4), induk=r); baru(kotak((q * .056, .040, .035), (.018, .050, .034), o, .016, 4), induk=r)
    for i in range(3): baru(kotak((0, .010 + .034 * i, .1705), (.034, .007, .0025), g, .002), induk=r)
    k = kosong('kepala', (0, -.030, .175), induk=r); baru(kotak((0, -.012, .048), (.064, .050, .050), o, .024, 6), induk=k); baru(kotak((0, -.062, .028), (.026, .008, .017), p, .007, 4), induk=k); baru(kotak((0, -.071, .037), (.007, .003, .005), m, .002), induk=k)
    for q in (1, -1):
        baru(jaring([(q * .058, -.010, .088), (q * .018, -.010, .094), (q * .046, .004, .146), (q * .044, .018, .090)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], o, False), induk=k); baru(kotak((q * .031, -.061, .056), (.0105, .0035, .014), h, .0034, 3), induk=k); baru(kotak((q * .028, -.0650, .062), (.0030, .0006, .0036), bahan('kilau', '#ffffff', .2, pancar=1.2), 0), induk=k)
        for z in (.030, .024): baru(kawat([[(q * .024, -.068, z), (q * .080, -.062, z + (z - .027) * 2.5)]], .0006, bahan('kumis kucing', '#fbf6ea', .5)), induk=k)
    for x in (-.018, 0, .018): baru(kotak((x, -.020, .0985), (.0045, .022, .0015), g, .001), induk=k)
    e = kosong('ekor', (0, .10, .03), induk=r); baru(kawat([lengkung([(0, 0, 0), (.02, .05, .02), (.07, .08, .05), (.12, .07, .10), (.13, .05, .16)])], .014, o, res=6), induk=e); return r, k, e

def obeng():
    """Titik asal di ujung; batang ke +Z. Anak 'putar' berputar pada porosnya."""
    r = kosong('obeng'); q = kosong('putar', induk=r); baru(kawat([[(0, 0, 0), (0, 0, .095)]], .0030, bahan('krom', '#d6d7d8', .12, 1.)), induk=q); b = bahan('gagang obeng', '#d8261c', .25, lapis=.4)
    baru(bubut([(0, .090), (.009, .090), (.012, .100), (.0135, .120), (.0125, .165), (.010, .180), (0, .183)], b, 24), induk=q); [baru(kotak((.0128 * math.cos(a), .0128 * math.sin(a), .135), (.0018, .0018, .030), bahan('garis obeng', '#ffd23a', .4), .001), induk=q) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]; return r, q

def amplop():
    """Amplop kuning tua bertulisan anak kelas dua."""
    r = kosong('amplop'); k = bahan('amplop tua', '#e7c980', .9, bintik=.5); g = bahan('lipatan amplop', '#c29f56', .9); baru(kotak((0, 0, 0), (.080, .0012, .054), k, .0010, 2), induk=r)
    W = ['#c8372d', '#2f6db5', '#3f8f4a', '#d9762b', '#8a4fa8']; kata = 'Untuk Ayah'; x = -.056; rng = random.Random(4); f = bpy.data.fonts.load(HURUF, check_existing=True) if os.path.exists(HURUF) else None
    for i, c in enumerate(kata):
        if c == ' ': x += .009; continue
        o = tulisan(c, .0225 + rng.uniform(-.0015, .002), bahan('krayon ' + W[i % 5], W[i % 5], .8), .00008); o.data.align_x = 'LEFT'
        if f: o.data.font = f
        baru(o, (x, -.0014, .010 + rng.uniform(-.0022, .0022)), (0, rng.uniform(-7, 7), 0), r); x += {'t': .0085, 'U': .0145, 'A': .0145}.get(c, .0125)
    # bunga dan matahari kecil gambar anak
    m = bahan('krayon #c8372d', '#c8372d', .8); h = bahan('krayon #3f8f4a', '#3f8f4a', .8); u = bahan('krayon #d9762b', '#d9762b', .8); gb = lambda L, b: baru(kawat([[(a, -.0015, c) for a, c in L]], .00055, b), induk=r)
    gb([(-.046, -.040), (-.047, -.024)], h); gb([(-.047 + .0075 * abs(math.cos(2.5 * a)) * math.cos(a), -.020 + .0075 * abs(math.cos(2.5 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)], m)
    gb([(.048 + .0065 * math.cos(a), -.026 + .0065 * math.sin(a)) for a in np.linspace(0, 6.4, 40)], u); [gb([(.048 + .009 * math.cos(a), -.026 + .009 * math.sin(a)), (.048 + .013 * math.cos(a), -.026 + .013 * math.sin(a))], u) for a in np.linspace(0, 6.28, 9)[:-1]]
    t = np.linspace(0, 2 * math.pi, 50); gb([(.0005 * 16 * math.sin(a) ** 3, -.028 + .0005 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in t], m)
    baru(kawat([[(-.080, .0014, .054), (0, .0016, -.004), (.080, .0014, .054)]], .0006, g), induk=r)
    # pinggir lusuh karena sering dipegang
    for q in (1, -1):
        for z in (1, -1): baru(kotak((q * .0775, -.00005, z * .0515), (.0030, .0013, .0030), g, .001), induk=r)
    return r

def kaleng_jahit():
    """Kaleng biskuit biru berisi benang. Mengembalikan (kaleng, tutup, [gulungan])."""
    r = kosong('kaleng'); b = bahan('kaleng biru', '#1f4c8c', .30, .35, bintik=.08); e = bahan('emas kaleng', '#cfa045', .28, .9); d = bahan('kaleng dalam', '#c8ccd0', .30, 1.); bw = bahan('krem kaleng', '#f1e3c2', .5)
    baru(bubut([(0, .001), (.112, .001), (.113, .004), (.113, .070), (.111, .070), (.110, .006), (0, .004)], b, 96), induk=r); baru(kawat([lingkaran(.1135, .066, 96)], .0014, e, True), induk=r); baru(kawat([lingkaran(.1135, .006, 96)], .0014, e, True), induk=r); baru(bubut([(0, .0045), (.109, .0065), (.110, .069)], d, 96), induk=r)
    for i in range(14): a = i / 14 * 2 * math.pi; o = baru(bubut([(0, .0012), (.012, .0010), (.013, 0)], bw if i % 2 else e, 20, 'y'), (.1132 * math.sin(a), -.1132 * math.cos(a), .036)); o.rotation_euler.z = a; o.parent = r
    t = kosong('tutup'); baru(bubut([(.1165, -.016), (.1165, .001), (.113, .004), (.096, .004), (.094, .006), (0, .006), (0, .004), (.112, .000), (.1150, -.016)], b, 96), induk=t); baru(kawat([lingkaran(.096, .0055, 96)], .0014, e, True), induk=t); mm = bahan('bunga kaleng', '#c8453c', .5)
    for i in range(6): a = i / 6 * 2 * math.pi; baru(bubut([(0, .0072), (.020, .0066), (.021, .0058)], mm if i % 2 else bw, 24), (.050 * math.cos(a), .050 * math.sin(a), 0), induk=t)
    baru(bubut([(0, .0076), (.022, .0070), (.023, .0058)], e, 24), induk=t); B_ = []
    for i, (x, y, w) in enumerate([(-.058, -.030, '#c8372d'), (.004, -.062, '#2f8f86'), (.062, -.022, '#e0a52b'), (-.050, .040, '#5a4a9c'), (.012, .012, '#e27ba0'), (.060, .046, '#3f7d3c')]):
        g = kosong('benang'); ky = bahan('kayu gulungan', '#c89a62', .55); baru(bubut([(0, 0), (.019, 0), (.020, .003), (.013, .007), (.013, .033), (.020, .037), (.019, .040), (.004, .040), (.004, .030), (0, .030)], ky, 32), induk=g); bn = G.kain('benang ' + w, w, 'cotton_jersey', 8, .4)
        baru(bubut([(.013, .007)] + [(.0185 + .0006 * (j % 2), .008 + j * .0012) for j in range(21)] + [(.013, .033)], bn, 32), induk=g); g.parent = r; g.location = (x, y, .022); g.rotation_euler = (R(8 * math.sin(i * 2)), R(8 * math.cos(i * 3)), 0); B_.append(g)
    return r, t, B_

def umbul(P, z=.16, benih=0):
    """Untaian bendera segitiga warna-warni sepanjang titik P."""
    L = lengkung(P, 14); baru(kawat([L], .003, bahan('tali', '#e9e2d2', .8))); W = ['#d8342b', '#f2b632', '#2f8f86', '#f4efe2', '#3a69b0', '#e2719a']
    for i in range(1, len(L) - 1, 2): a, b = Vector(L[i - 1]), Vector(L[i + 1]); w = W[(i // 2 + benih) % 6]; c = (a + b) / 2; baru(jaring([a, b, c + Vector((0, .015 * math.sin(i), -z))], [(0, 1, 2)], G.kain('umbul ' + w, w, 'cotton_jersey', 4, .3, kilau=.3), False))
def spanduk(isi, x0, x1, y, z0, z1, latar, warna, besar, anak=None):
    n = 40; P = [(x0 + (x1 - x0) * i / n, y + .03 * math.sin(i * .42), z + .02 * math.sin(i * .16)) for i in range(n + 1) for z in (z0, z1)]; baru(jaring(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], G.kain('spanduk ' + latar, latar, 'cotton_jersey', 3, .3)))
    teks(isi, besar, bahan('cat ' + warna, warna, .6), ((x0 + x1) / 2, y - .036, (z0 + z1) / 2), huruf=HURUF)

def gerobak(p):
    """Gerobak bakso: badan biru, kaca, roda, tulisan di depan."""
    r = kosong('gerobak', p); b, pt, m = bahan('cat gerobak', '#1f7fb0', .35, lapis=.4), bahan('cat putih gerobak', '#f4efe2', .4, lapis=.3), bahan('cat merah gerobak', '#cf2f27', .35, lapis=.4); al = bahan('aluminium', '#c4c8cb', .28, 1.); kc = bahan('kaca gerobak', '#ffffff', .02, tembus=1., alfa=.12); hj = bahan('karet', '#151515', .8)
    baru(kotak((0, 0, .60), (.52, .27, .22), b, .010), induk=r); baru(kotak((0, -.272, .60), (.47, .004, .17), pt, .004), induk=r); teks('BAKSO', .175, bahan('huruf merah', '#c9251e', .45), (0, -.277, .650), induk=r, huruf=HURUF); teks('10.000', .105, bahan('huruf biru', '#1b4f86', .45), (0, -.277, .505), induk=r, huruf=HURUF)
    baru(kotak((0, 0, .835), (.54, .29, .012), al, .004), induk=r); baru(kotak((0, 0, 1.46), (.60, .36, .022), m, .010), induk=r); baru(kotak((0, -.352, 1.40), (.60, .010, .055), pt, .004), induk=r); teks('PAK KUMIS', .070, bahan('huruf merah', '#c9251e', .45), (0, -.364, 1.40), induk=r, huruf=HURUF)
    for x in (-.50, .50):
        for y in (-.25, .25): baru(kotak((x, y, 1.14), (.014, .014, .30), pt, .003), induk=r)
    baru(kotak((-.24, -.25, 1.0), (.24, .003, .15), kc, 0), induk=r); baru(kotak((-.24, 0, .95), (.24, .25, .006), al, .002), induk=r); g = random.Random(3)
    for i in range(26): baru(bubut([(0, -.026), (.018, -.019), (.026, 0), (.018, .019), (0, .026)], bahan('bakso', '#a97b5a', .45), 18), (-.42 + .055 * (i % 7) + g.uniform(-.006, .006), -.16 + .06 * (i // 7), .982 + .018 * (i % 2)), induk=r)
    baru(bubut([(0, 0), (.125, 0), (.130, .01), (.130, .20), (.134, .205), (.126, .205), (.125, .02), (0, .02)], al, 64), (.26, .02, .847), induk=r); baru(bubut([(0, .19), (.126, .19)], bahan('kuah', '#c79a56', .1), 48), (.26, .02, .847), induk=r)
    for i in range(3): baru(bubut([(0, 0), (.035, 0), (.062, .042), (.060, .043), (.033, .004), (0, .004)], bahan('mangkuk ayam', '#f3eee2', .15, lapis=.6), 40), (-.40 + .0 * i, .12, .847 + .016 * i), induk=r)
    for x in (-.34, .34):
        for y in (-.30, .30): baru(bubut([(.155, -.018), (.180, -.020), (.186, 0), (.180, .020), (.155, .018), (.155, -.018)], hj, 64, 'y'), (x, y, .19), induk=r); baru(bubut([(0, .012), (.03, .012), (.03, -.012), (0, -.012)], m, 24, 'y'), (x, y, .19), induk=r); baru(kawat([[(x, y, .19), (x + .158 * math.cos(a), y, .19 + .158 * math.sin(a))] for a in np.linspace(0, 6.28, 9)[:-1]], .005, pt), induk=r)
    return r
def buah(p, w, r=.045, nx=5, ny=4, benih=1, keranjang=True):
    """Keranjang kayu berisi buah atau sayur bulat warna w."""
    k = kosong('buah', p); g = random.Random(benih); ky = kayu('peti', 'kitchen_wood', '#e0b57c', 1.2, .7); u, v = nx * r * .98 + .02, ny * r * .98 + .02
    if keranjang: baru(kotak((0, 0, .015), (u, v, .012), ky, .002), induk=k); [baru(kotak(c, h, ky, .002), induk=k) for c, h in [((0, -v, .06), (u, .008, .05)), ((0, v, .06), (u, .008, .05)), ((-u, 0, .06), (.008, v, .05)), ((u, 0, .06), (.008, v, .05))]]
    b = bahan('buah ' + w, w, .32, lapis=.25)
    for l in range(2):
        for i in range(nx - l):
            for j in range(ny - l): baru(bubut([(0, -r * .92), (r * .62, -r * .75), (r, 0), (r * .66, r * .74), (r * .12, r * .82), (0, r * .74)], b, 20), ((i - (nx - 1 - l) / 2) * r * 1.92 + g.uniform(-.004, .004), (j - (ny - 1 - l) / 2) * r * 1.92, .075 + r * .4 + l * r * 1.5), (g.uniform(-30, 30), g.uniform(-30, 30), 0), k)
    return k
