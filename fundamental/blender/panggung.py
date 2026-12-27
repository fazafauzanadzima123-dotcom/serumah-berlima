"""Panggung animasi: rumah, lampu, kamera, dan pemain. Dipakai oleh skrip tiap part (lihat ../video-01/part1.py).

Gerak ditulis sebagai kunci: k(waktu, durasi, kanal=nilai). Mulut mengikuti waktu kata di suara/kata.json.
Arah hadap (h) dalam derajat: 0 = -y (teras), 90 = +x, 180 = +y (dapur dan kamar mandi).
"""
import bpy, sys, os, json, math, time, wave, numpy as np
from mathutils import Vector, Matrix
from tokoh import lin, jaring, bahan
from balok import kain, kotak
from warga import buat, Warga
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def halus(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def pantul(p): p = min(1, max(0, p)) - 1; return 1 + 2.2 * p**3 + 1.2 * p**2
def arah(o, p, a): o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()

class Panggung:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.S = bpy.context.scene; s.pemain = {}; s.bidik = []; s.getar = []
        bpy.ops.import_scene.gltf(filepath=AKAR + '/rumah/rumah-3d.glb'); s.daun = []
        for o in list(bpy.data.objects):
            if o.type != 'MESH': continue
            b = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo, hi = [[f(v[i] for v in b) for i in range(3)] for f in (min, max)]; g = o.parent.name if o.parent else ''
            plafon = g == 'Atap' and lo[2] > 2.7 and hi[2] < 2.86 and hi[0] - lo[0] > 5 and hi[1] - lo[1] > 5
            if (g == 'Atap' and not plafon) or g == 'Halaman' or g in ('Teras', 'Kamar Ayah dan Ibu', 'Kamar Tokoh Utama', 'Kamar Mandi') or hi[1] < 1.8: bpy.data.objects.remove(o); continue
            if plafon: o.visible_shadow = False
            if g == 'Pintu dan Jendela' and lo[0] > 3.65 and hi[0] < 3.95 and lo[1] >= 9.49 and hi[1] < 10.2: s.daun.append(o)
        s.pintu = bpy.data.objects.new('pintu mandi', None); s.pintu.location = (3.75, 9.5, 0); s.S.collection.objects.link(s.pintu); bpy.context.view_layer.update()
        for o in s.daun: m = o.matrix_world.copy(); o.parent = s.pintu; o.matrix_parent_inverse = s.pintu.matrix_world.inverted(); o.matrix_world = m
        s.lampu(); c = bpy.data.cameras.new('k'); s.K = bpy.data.objects.new('k', c); c.sensor_fit = 'VERTICAL'; c.clip_start = .05; s.S.collection.objects.link(s.K); s.S.camera = s.K
    def lampu(s):
        W = bpy.data.worlds.new('w'); s.S.world = W; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (*lin('#fff0dc'), 1); b.inputs[1].default_value = .48
        for n, p, a, e, z, w in (('utama', (2.6, 6.2, 2.62), (3.9, 9.3, .8), 58, 1.4, (1, .94, .85)), ('isi', (4.5, 7.0, 2.4), (3.6, 9.4, .9), 17, 1.2, (1, .97, .92)), ('dapur', (1.5, 10.9, 2.5), (1.5, 9.6, .8), 45, 1.0, (1, .92, .80)), ('keluarga', (2.5, 4.4, 2.6), (3.5, 6.5, .6), 48, 1.6, (1, .95, .88)), ('balik', (4.0, 9.35, 2.5), (4.1, 7.4, .9), 17, .7, (1, .95, .88))):
            l = bpy.data.lights.new(n, 'AREA'); l.energy, l.size, l.color = e, z, w; o = bpy.data.objects.new(n, l); arah(o, p, a); s.S.collection.objects.link(o)
    def di_pintu(s, o):
        """Tempel benda ke daun pintu; letaknya ditulis untuk pintu tertutup."""
        o.parent = s.pintu; o.matrix_parent_inverse = (Matrix.Translation((3.75, 9.5, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')).inverted()
    def tulisan(s, teks, p, ukuran, huruf, warna):
        c = bpy.data.curves.new('tulisan', 'FONT'); c.body = teks; c.size = ukuran; c.align_x = c.align_y = 'CENTER'; c.extrude = .002; c.font = bpy.data.fonts.load(huruf); c.materials.append(kain('tulisan ' + warna, warna))
        o = bpy.data.objects.new('tulisan', c); o.location = p; o.rotation_euler = (math.pi / 2, 0, 0); s.S.collection.objects.link(o); return o
    def masuk(s, id, **awal): s.pemain[id] = a = Pemain(id, awal); return a
    def shot(s, t, p0, a0, p1=None, a1=None, sudut=44, lama=6): s.bidik.append((t, Vector(p0), Vector(a0), Vector(p1 or p0), Vector(a1 or a0), sudut, lama))
    def atur(s, t):
        for a in s.pemain.values():
            a.atur(t); d = a.T.R.location.z < -5
            if d != a.sembunyi: a.sembunyi = d; [setattr(o, 'hide_render', d) for o in a.T.R.children_recursive]
        t0, p0, a0, p1, a1, sd, lama = [b for b in s.bidik if b[0] <= t + 1e-6][-1]; q = halus((t - t0) / lama); g = sum(math.exp(-(t - w) * 16) for w in s.getar if t >= w)
        arah(s.K, p0.lerp(p1, q) + Vector((.006 * math.sin(t * 95), 0, .009 * math.sin(t * 120))) * g, a0.lerp(a1, q)); s.K.data.angle = math.radians(sd); s.pintu.rotation_euler = (0, 0, math.radians(-90 + 1.6 * g * abs(math.sin(t * 70))))
    def mesin(s, N):
        """EEVEE bila ada kartu grafis; MESIN=cycles untuk server cloud tanpa kartu grafis."""
        if os.environ.get('MESIN') != 'cycles': s.S.render.engine = 'BLENDER_EEVEE'; s.S.eevee.taa_render_samples = N; return
        s.S.render.engine = 'CYCLES'; c = s.S.cycles; c.device = 'CPU'; c.samples = N; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.caustics_reflective = c.caustics_refractive = False; s.S.render.use_persistent_data = True
        for o in s.S.objects:
            if o.type == 'LIGHT': o.visible_camera = False
    def render(s, folder, waktu, N, w, h, fps=24):
        R = s.S.render; s.mesin(N); R.resolution_x, R.resolution_y = w, h; s.S.view_settings.view_transform = 'Standard'; R.image_settings.file_format = 'PNG'; R.image_settings.compression = 20; os.makedirs(folder, exist_ok=True); m = time.time(); n = 0
        for f in waktu:
            p = os.path.join(folder, f'{f:05d}.png')
            if os.path.exists(p): continue
            s.atur(f / fps); R.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); n += 1
            if n in (1, 5) or n % 50 == 0: print(f'FRAME {f} rata {(time.time() - m) / n:.2f} s', flush=True)
        print('SELESAI', n, round(time.time() - m), flush=True)

NOL = dict(x=0, y=0, h=0, lompat=0, bm=0, bs=0, bp=0, km=0, ks=0, kp=0, Rm=4, Rb=5, Rs=10, Rp=0, Lm=4, Lb=5, Ls=10, Lp=0, tx=0, ty=0, an=0, am=0, senyum=.35, sedih=0, datar=0, O=0, pejam=0)
class Pemain:
    def __init__(s, id, awal):
        s.id, s.T, s.awal = id, buat(id), {**NOL, **awal}; s.kunci = {c: [] for c in NOL}; s.ucap = []; s.gedor = []; s.sembunyi = False; s.g = np.random.default_rng(sum(map(ord, id)))
        s.kedip = list(np.cumsum(s.g.uniform(1.7, 4.2, 60)))
    def k(s, t, d=.3, **m):
        for c, v in m.items(): s.kunci[c].append((t, d, v)); s.kunci[c].sort()
    def nilai(s, c, t):
        v = s.awal[c]
        for w, d, z in s.kunci[c]:
            if t < w: break
            v += (z - v) * (halus if c in 'xyh' else pantul)((t - w) / d if d else 1)
        return v
    def bicara(s, t, kata, wav):
        """Bentuk mulut dari huruf hidup tiap kata, dikuatkan oleh keras suaranya."""
        w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); n = w.getframerate() // 60; e = np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)); e = np.convolve(e / (np.percentile(e, 95) + 1), np.ones(3) / 3, 'same').clip(0, 1); L = []
        for q, m, z in kata:
            h = [c for c in q.lower() if c.isalpha()]; d = (z - m) / max(1, len(h)); L += [(t + m + i * d, t + m + (i + 1) * d, {'a': 'A', 'e': 'E', 'i': 'E', 'o': 'O', 'u': 'O'}.get(c, 'tutup' if c in 'mbp' else 'sisa')) for i, c in enumerate(h)]
        s.ucap.append((t, t + len(a) / w.getframerate(), L, e))
    def suara(s, t):
        r = dict(A=0., E=0., O=0.)
        for m, z, L, e in s.ucap:
            if m <= t <= z:
                E = e[min(len(e) - 1, int((t - m) * 60))]
                for a, b, c in L:
                    q = max(0, 1 - max(0, a - t, t - b) / .055)
                    if c in r: r[c] = max(r[c], q * (.45 + .75 * E))
                return {c: min(1.1, v) for c, v in r.items()}, E
        return r, 0
    def atur(s, t):
        T, v = s.T, {c: s.nilai(c, t) for c in NOL}; q = 1 / 48; dx, dy = s.nilai('x', t + q) - s.nilai('x', t - q), s.nilai('y', t + q) - s.nilai('y', t - q); laju = math.hypot(dx, dy) / (2 * q); jln = min(1, laju / .7); f = t * 2 * math.pi * 1.9
        u, E = s.suara(t); nafas = math.sin(t * 2.1 + len(s.id)); g = sum(math.exp(-((t - w) / .055) ** 2) for w in s.gedor)
        T.R.location = (v['x'], v['y'], v['lompat'] + .022 * jln * abs(math.sin(f))); T.gerak('akar', putar=v['h'])
        rk = T.id in ('darto', 'yati', 'sum', 'ijah', 'eti', 'ratna'); am = (11 if rk else 27) * jln
        for S, o in (('R', 1), ('L', -1)): T.gerak('paha.' + S, am * o * math.sin(f))
        if 'rok' in T.p: T.gerak('rok', 3 * jln * math.sin(f), 3 * jln * math.sin(f))
        T.gerak('badan', v['bm'] + 3 * jln + .5 * nafas + 5 * g, v['bs'] + 2 * jln * math.sin(f), v['bp']); T.gerak('kepala', v['km'] - 5 * E + .6 * nafas, v['ks'] + 2.2 * E * math.sin(t * 5.1), v['kp'])
        for S, o in (('R', -1), ('L', 1)): T.ayun(S, v[S + 'm'] + 20 * jln * o * math.sin(f) + (20 * g if S == 'L' else 0), v[S + 'b'], v[S + 's'] - (34 * g if S == 'L' else 0), v[S + 'p'])
        m = max(u.values()); T.ekspresi(**u, senyum=v['senyum'] * (1 - m), sedih=v['sedih'] * (1 - m), datar=v['datar'] * (1 - m)) if m > .03 else T.ekspresi(senyum=v['senyum'], sedih=v['sedih'], datar=v['datar'], O=v['O'])
        T.kedip(max([v['pejam']] + [max(0, 1 - abs(t - w) / .09) * 1.2 for w in s.kedip])); T.tatap(v['tx'], v['ty']); T.alis(v['an'] + .5 * E, v['am'])
