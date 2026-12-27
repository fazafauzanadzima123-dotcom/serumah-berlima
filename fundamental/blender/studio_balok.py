"""Foto studio tokoh balok. blender -b --factory-startup -P studio_balok.py -- keluaran.png mode sampel lebar tinggi tokoh,tokoh"""
import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from warga import buat, WARGA; from tokoh import lin, jaring, bahan
from mathutils import Vector
out, mode, N, w, h, ids = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; t = {}; X = dict(darto=-1.22, yati=-.48, rini=.15, bimo=.80, cici=1.42)
if ids.split(',')[0] in WARGA: X = {i: (n - (len(ids.split(',')) - 1) / 2) * .74 for n, i in enumerate(ids.split(','))}
for n, i in enumerate(ids.split(',')): a = time.time(); t[i if i not in t else i + str(n)] = o = buat(i); o.R.location.x = X.get(i, 0); print('BUAT', i, round(time.time() - a, 1), flush=True)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (*lin('#f6f1ea'), 1); b.inputs[1].default_value = .75
pr = [(-6, 0)] + [(3 + 1.5 * math.sin(a / 12 * math.pi / 2), 1.5 - 1.5 * math.cos(a / 12 * math.pi / 2)) for a in range(13)] + [(4.5, 9)]
S.collection.objects.link(jaring('layar', [(x, y, z) for y, z in pr for x in (-9, 9)], [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(len(pr) - 1)], bahan('lantai', '#f5e8d4', .9, spek=.1), bl=True))
def arah(o, p, a): o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
for n, p, e, s, c in (('utama', (-3, -4.5, 4.2), 190, 1.6, (1, .96, .90)), ('isi', (4, -4, 2.4), 40, 4, (.96, .98, 1)), ('tepi', (1.5, 4, 3.6), 110, 2.5, (1, .97, .92))):
    l = bpy.data.lights.new(n, 'AREA'); l.energy, l.size, l.color = e, s, c; o = bpy.data.objects.new(n, l); arah(o, p, (0, 0, .8)); S.collection.objects.link(o)
c = bpy.data.cameras.new('k'); k = bpy.data.objects.new('k', c); S.collection.objects.link(k); S.camera = k; c.sensor_fit = 'VERTICAL'
arah(k, (0, -8, 1.35), (.07, 0, .70)); c.angle = math.radians(13.8)
if mode == 'ekspresi':
    for n, i in enumerate(t): t[i].R.location = ((n - (len(t) - 1) / 2) * .62, 0, 1.4 - t[i].Hc)
    arah(k, (0, -6, 1.5), (0, 0, 1.38)); c.angle = math.radians(11.5)
    for i, (m, kd, al, tt) in dict(darto=(dict(E=1), 0, (1, .6), (1, 0)), yati=(dict(senyum=1), 1, (.3, 0), (0, 0)), rini=(dict(datar=1), .45, (-.4, 0), (-1, 0)), bimo=(dict(teriak=1), 0, (0, -.8), (0, 0)), cici=(dict(O=1), 0, (1, 0), (-1, .5))).items():
        if i in t: t[i].ekspresi(**m); t[i].kedip(kd); t[i].alis(*al); t[i].tatap(*tt)
if mode == 'dekat':
    for n, i in enumerate(t): t[i].R.location = ((n - (len(t) - 1) / 2) * .62, 0, 1.4 - t[i].Hc); t[i].ekspresi(senyum=1); t[i].gerak('akar', putar=(0, 0, 40, 40)[n % 4])
    arah(k, (0, -6, 1.6), (0, 0, 1.40)); c.angle = math.radians(7.4)
if mode == 'putar':
    for n, i in enumerate(t): t[i].gerak('akar', putar=(150, 60, 180, -120, -45)[n])
if mode == 'warga':
    P = dict(sum=((5, 8, 100, 20), (18, 4, 35, 25)), rt=((0, 5, 0, 0), (15, 4, 75, 30)), hasan=((0, 5, 5, 0), (15, 5, 95, 15)), dimas=((0, 9, 8, 0), (10, 8, 70, 10)), ijah=((20, 10, 25, 0), (0, 6, 8, 0)), asep=((15, 5, 75, 45), (15, 5, 75, 35)),
        ucup=((-10, 150, 20, 0), (0, 14, 5, 0)), eti=((15, 5, 70, 45), (15, 5, 70, 30)), ratna=((15, 5, 75, 45), (15, 5, 75, 35)), jali=((0, 7, 5, 0), (15, 8, 95, 0)), yudha=((0, 5, 5, 0), (15, 5, 80, 25)), raka=((-20, 32, 75, 60), (-20, 32, 75, 60)))
    for n, i in enumerate(t): a = t[i]; a.ayun('R', *P[i][0]); a.ayun('L', *P[i][1]); a.gerak('kepala', samping=(3, -2, 2, -4, 4, -2)[n % 6]); a.ekspresi(**({'senyum': 1} if n % 2 else {'A': .5} if i in ('sum', 'ucup') else {})); a.barang()
    arah(k, (0, -10, 1.35), (0, 0, .62)); c.sensor_fit = 'HORIZONTAL'; c.angle = math.radians(27)
if mode == 'pose':
    p = {i: t.get(i) for i in X}
    if p['darto']: a = p['darto']; a.ayun('R', 35, 12, 75, 25); a.gerak('kepala', 0, 5); a.gerak('akar', putar=8)
    if p['yati']: a = p['yati']; a.ayun('L', 30, 25, 60); a.ekspresi(A=.6); a.gerak('kepala', samping=-4)
    if p['rini']: a = p['rini']; a.ayun('R', 25, 0, 70, 35); a.ayun('L', 25, 0, 70, 35); a.gerak('kepala', samping=4)
    if p['bimo']: a = p['bimo']; a.ayun('L', 20, 140, 25); a.ekspresi(A=1); a.gerak('paha.R', 14); a.gerak('paha.L', -10); a.ayun('R', -15, 6, 10)
    if p['cici']: a = p['cici']; a.ayun('L', 10, 30); a.ayun('R', 10, 30); a.ekspresi(senyum=1); a.gerak('kepala', samping=6)
if mode == 'potret':   # out = folder; satu PNG tembus pandang per tokoh, skala sama
    bpy.data.objects['layar'].hide_render = True; S.render.film_transparent = True; arah(k, (0, -10, 1.05), (0, 0, .82)); c.angle = math.radians(10.2)
    for i in t: t[i].R.location.x = 0; t[i].ekspresi(senyum=1); [t[i].ayun(q, 2, 5, 8) for q in 'LR']
R = S.render; R.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = int(N); R.resolution_x, R.resolution_y = int(w), int(h); R.filepath = out; S.view_settings.view_transform = 'Standard'
a = time.time()
if mode == 'potret':
    for i in t:
        for j in t:
            for o in t[j].R.children_recursive: o.hide_render = j != i
        R.filepath = os.path.join(out, i + '.png'); bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(write_still=True)
print('RENDER', round(time.time() - a, 1))
if mode == 'pose': bpy.ops.wm.save_as_mainfile(filepath=out.replace('.png', '.blend'), compress=True)
