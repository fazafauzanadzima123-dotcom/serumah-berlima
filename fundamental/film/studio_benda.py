"""Foto studio benda. blender -b ... -P studio_benda.py -- <benda> <keluar> <lebar> <tinggi> <sampel> <waktu,waktu,...>
Tiap waktu (detik) menjalankan gerakkan(t), jadi terlihat bagian mana yang bergerak sendiri. "urai" = bagian dipisah.
"""
import bpy, sys, os, math, time
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import benda as B
id, keluar, L, T, S, W = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; b = B.SEMUA[id](); os.makedirs(keluar, exist_ok=True); print('BAGIAN', id, len(b.o), 'poros:', ', '.join(b.p))
# sudut pandang mengikuti foto asli: (arah kamera, titik pandang, lebar bidang)
K = dict(kipas=((-.55, -1, .10), (0, 0, 1.02), .82), kompor=((-.28, -1, .72), (0, 0, .07), 1.12), gayung=((.02, -1, .42), (.065, 0, .05), .44), keran=((.5, -1, .25), (0, -.03, -.03), .22), bak=((-.35, -1, .8), (0, 0, .42), 1.65), jam=((.25, -1, .1), (0, 0, 0), .42), wajan=((-.45, -1, .75), (0, 0, .07), .75), pintu=((.18, -1, .02), (0, 0, 1.2), 2.75))[id]
d, p, w = Vector(K[0]).normalized(), Vector(K[1]), K[2]; c = bpy.data.cameras.new('k'); c.lens = 70; c.sensor_width = 36; o = bpy.data.objects.new('k', c); sc.collection.objects.link(o); sc.camera = o; o.location = p + d * w * 70 / 36; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
dinding = id in ('keran', 'jam', 'pintu'); n = 24; P, F = [], []
pr = [(-6, 0), (1.2, 0)] + [(1.2 + 1.2 * math.sin(a), 1.2 - 1.2 * math.cos(a)) for a in [math.pi / 2 * i / n for i in range(1, n + 1)]] + [(2.4, 6)]
for y, z in pr: P += [(-7, y, z), (7, y, z)]
F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]; al = B.jaring(P, F, B.bahan('latar', '#cfc6b8', .8)); sc.collection.objects.link(al)
if id in ('keran', 'jam', 'pintu'): al.location = (0, -1.2 if id != 'pintu' else -1.1, -1.5 if id != 'pintu' else 0); g = B.kotak((0, .08, 0), (4, .06, 4), B.bahan('dinding', '#cfc6b8', .8), 0); id != 'pintu' and (sc.collection.objects.link(g), setattr(g, 'location', (0, -.02, 0)))
def lampu(a, e, u, wr):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e * w * w; l.size = u * w; l.color = wr; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = p + Vector(a) * w; q.rotation_euler = (-Vector(a)).to_track_quat('-Z', 'Y').to_euler()
lampu((-1.6, -1.3, 1.7), 95, .9, (1, .90, .78)); lampu((1.8, -1.2, .7), 26, 1.6, (.78, .88, 1)); lampu((.4, 1.1, 1.8), 40, .8, (1, .95, .9))
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; e = sc.world.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(os.path.dirname(B.ASET), 'langit', 'garden_nook.hdr')); sc.world.node_tree.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .35
sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(S); y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 8; y.use_adaptive_sampling = True; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = int(L), int(T); sc.render.use_motion_blur = False; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
for i, t in enumerate(W.split(',')):
    b.gerakkan(float(t)); sc.render.filepath = os.path.join(keluar, f'{id}-{i}.jpg'); m = time.time(); bpy.ops.render.render(write_still=True); print('GAMBAR', id, t, round(time.time() - m, 1), 's')
