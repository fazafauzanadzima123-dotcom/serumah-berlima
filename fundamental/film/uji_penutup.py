"""Gambar keluarga berkumpul untuk menguji penutup.py: blender -b ... -P uji_penutup.py -- <keluar.jpg> <lebar> <tinggi> <sampel>"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import keluarga as G, benda as B
keluar, L, T, S = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def bidang(P, b): sc.collection.objects.link(B.jaring(P, [(0, 1, 2, 3)], b, False))
bidang([(-4, 1.25, 0), (4, 1.25, 0), (4, 1.25, 4), (-4, 1.25, 4)], B.bahan('dinding', '#cfae7c', .85)); bidang([(-4, -7, 0), (4, -7, 0), (4, 1.25, 0), (-4, 1.25, 0)], B.bahan('lantai', '#7d5136', .35)); bidang([(-4, 1.235, .0), (4, 1.235, 0), (4, 1.235, .12), (-4, 1.235, .12)], B.bahan('plin', '#5a3520', .5))
def aset(n, p, z=0, s=1):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(G.SINI, 'aset', n, n + '.gltf')); r = bpy.data.objects.new(n, None); sc.collection.objects.link(r)
    for o in set(bpy.data.objects) - a - {r}:
        if o.parent is None: o.parent = r
    r.location, r.rotation_euler.z, r.scale = p, z, (s,) * 3
aset('painted_wooden_cabinet', (-.95, 1.0, 0)); aset('potted_plant_01', (.98, .85, 0))
for id, x, y, z, sy, sz in [('darto', -.46, .42, 10, 2, 8), ('rini', .02, .52, 0, 0, -6), ('yati', .47, .40, -12, 4, -8), ('bimo', -.24, -.12, 8, -4, 10), ('cici', .25, -.18, -9, -6, -8)]:
    t = G.buat(id); t.R.location = (x, y, 0); t.R.rotation_euler.z = math.radians(z); t.ekspresi(senyum=.75); t.gerak('kepala', sy, 0, sz)
    for q in 'LR': t.ayun(q, 4 if q == 'L' else -3, 4, 14); t.genggam(q, .25)
def lampu(p, e, u, w, ke=(0, .2, .9)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e, u, w; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(ke) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
lampu((-1.9, -2.2, 2.6), 130, .9, (1, .80, .58)); lampu((2.4, -2., 1.4), 22, 1.8, (.62, .75, 1)); lampu((.2, .9, 2.9), 45, .5, (1, .78, .52))
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; n = sc.world.node_tree.nodes['Background'].inputs; n[0].default_value = (.75, .82, 1, 1); n[1].default_value = .14
c = bpy.data.cameras.new('k'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = 50; k = bpy.data.objects.new('k', c); sc.collection.objects.link(k); sc.camera = k; k.location = (0, -3.9, 1.25); k.rotation_euler = (Vector((0, .2, .98)) - k.location).to_track_quat('-Z', 'Y').to_euler()
c.dof.use_dof = True; c.dof.focus_distance = 3.95; c.dof.aperture_fstop = 2.8
sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(S); y.use_denoising = True; y.max_bounces = 6
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r = sc.render; r.resolution_x, r.resolution_y = int(L), int(T); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94; r.filepath = os.path.abspath(keluar); bpy.ops.render.render(write_still=True)
