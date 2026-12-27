"""Foto studio tokoh: blender -b ... -P studio_tokoh.py -- <tokoh> <keluar> <lebar> <tinggi> <sampel> <tampilan,...>
Tampilan: foto (sudut foto asli), wajah, miring, belakang, jalan atau jalan<fase radian>, urai (semua bagian bergerak direnggangkan)."""
import bpy, sys, os, math, time
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import keluarga as G, benda as B
id, keluar, L, T, S, W = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; m = time.time(); t = G.buat(id); os.makedirs(keluar, exist_ok=True)
print('BAGIAN', id, round(time.time() - m, 1), 's; poros:', len(t.p), 'titik:', sum(len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH')); hi = t.Hc + t.u['K'][1] + .05
F, P = [], []
for y, z in [(-6, 0), (1.2, 0)] + [(1.2 + 1.2 * math.sin(a), 1.2 - 1.2 * math.cos(a)) for a in [math.pi / 48 * i for i in range(1, 25)]] + [(2.4, 7)]: P += [(-7, y, z), (7, y, z)]
sc.collection.objects.link(B.jaring(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(26)], B.bahan('latar', '#e6d8c4', .85)))
def lampu(p, e, u, w):
    l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e, u, w; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector((0, 0, hi * .55)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
lampu((-1.7, -2.3, 2.4), 95, 1.1, (1, .92, .82)); lampu((2.2, -1.8, 1.2), 26, 1.6, (.82, .9, 1)); lampu((.9, 1.5, 2.3), 55, .8, (1, .95, .9))
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (1, .95, .88, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .35
c = bpy.data.cameras.new('k'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = 85; k = bpy.data.objects.new('k', c); sc.collection.objects.link(k); sc.camera = k
def kamera(arah, p, tinggi): d = Vector(arah).normalized(); k.location = Vector(p) + d * tinggi * 85 / 36; k.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(S); y.use_denoising = True; y.max_bounces = 6; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1; r = sc.render; r.resolution_x, r.resolution_y = int(L), int(T); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
def tegak():
    for n, o in t.p.items(): 
        if n.split('.')[0] in ('lengan', 'siku', 'tangan', 'jari', 'jempol', 'paha', 'lutut', 'kaki', 'badan', 'kepala'): o.rotation_euler = (0, 0, 0)
    for q in 'LR': t.ayun(q, 0, 2.5, 6); t.genggam(q, .18)
    t.R.rotation_euler.z = 0
for i, v in enumerate(W.split(',')):
    tegak(); t.ekspresi(senyum=.4); kamera((0, -1, .04), (0, 0, hi * .5), hi * 1.18)
    if v == 'wajah': kamera((.35, -1, .03), (0, 0, t.Hc + .01), .62)
    if v == 'miring': t.R.rotation_euler.z = math.radians(38); t.gerak('kepala', 4, 0, -14)
    if v == 'belakang': t.R.rotation_euler.z = math.radians(155)
    if v.startswith('jalan'): t.jalan(float(v[5:] or 1.1)); t.R.rotation_euler.z = math.radians(62)
    if v == 'urai':
        for n, o in t.p.items():
            j = n.split('.')[0]; q = 1 if n.endswith('.L') else -1; g = dict(kepala=(0, 0, .10), lengan=(q * .09, 0, .0), siku=(0, 0, -.06), tangan=(0, 0, -.05), jari=(0, 0, -.035), jempol=(-q * .02, -.03, 0), paha=(q * .05, 0, -.05), lutut=(0, 0, -.05), kaki=(0, 0, -.05), badan=(0, 0, .22), rok=(0, 0, -.12), alis=(0, -.01, .02), mata=(q * .012, -.02, 0)).get(j)
            if g: o.location = o.location + Vector(g)
        kamera((.45, -1, .1), (0, 0, hi * .5 + .16), hi * 1.62)
    if v != 'urai': t.ikut_rok()
    t.R.location.z = .20 if v == 'urai' else 0
    m = time.time(); r.filepath = os.path.join(keluar, f'{id}-{i:02d}-{v}.jpg'); bpy.ops.render.render(write_still=True); print('GAMBAR', id, v, round(time.time() - m, 1), 's')
