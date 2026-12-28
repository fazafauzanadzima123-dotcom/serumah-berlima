"""Part 3 "Untuk Ayah": blender -b --factory-startup -P part3.py -- <adegan> <folder> <lebar> <tinggi> <sampel> <detik,...|awal:akhir:langkah (nomor gambar)>"""
import sys, os, time, math
SINI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [SINI, os.path.join(SINI, '..', 'film'), os.path.join(SINI, '..', 'blender')]
import bpy, waktu3 as W
nama, folder, L, T, S, daftar = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
from adegan import *
from properti3 import *
U = W.UCAP; m0 = time.time(); A = Adegan(*W.ADEGAN[nama]); mesin(int(S), int(L), int(T)); ev = bpy.context.scene.view_settings
def ucap(p, *n):
    for i in n: p.bicara(U[i], W.KATA[i]['kata'])
def ikut(*b): A.tambahan.extend(i.atur for i in b)

def teras():
    # teras yang sama dengan Part 1, malam, hujan baru reda
    dn = kayu('tembok', 'painted_plaster_wall', '#ffe6b0', .55, .8, gelap=1.55); ub = kayu('tegel', 'terracotta_floor_tiles', '#ffd9c4', 1.1, .22); kus = kayu('kusen', 'kitchen_wood', '#7fa89a', .9, .45, (0, 90, 0), .75); tz = .21
    dinding(-3.2, 3.2, 1.75, 3.0, dn, [(-1.25, -.50, 0, 2.05), (.18, 1.06, .82, 1.92)]); baru(kotak((0, 1.742, .32), (3.2, .006, .11), kayu('plin', 'terracotta_floor_tiles', '#d99a80', 1.1, .4), .002)); lantai(-3.2, 3.2, -.02, 1.75, ub, tz, .21); lantai(-9, 9, -14, -.02, kayu('rumput basah', 'grass_ground', '#a9b8a4', .7, .5), 0)
    baru(kotak((0, -.012, tz - .012), (3.2, .022, .016), bahan('tepi teras', '#b9b1a4', .5, bintik=.6), .005)); bingkai(-1.25, -.50, tz, 2.05, 1.76, kus, bawah=False); bingkai(.18, 1.06, .82, 1.92, 1.76, kus); baru(kotak((.62, 1.77, 1.37), (.014, .02, .55), kus, .003))
    pt = kosong('daun pintu', (-1.25, 1.80, tz)); dk = kayu('daun pintu', 'dark_wood', '#a9c3b6', .8, .5, (0, 90, 0), .9); baru(kotak((.375, 0, .92), (.372, .02, .915), dk, .004), induk=pt); A.tambahan.append(lambda t: setattr(pt.rotation_euler, 'z', R(102 if t >= 14.9 else 0)))
    # dalam rumah hangat
    dl = bahan('dinding dalam', '#d6b27e', .9); bidang([(-3, 4.2, 0), (3, 4.2, 0), (3, 4.2, 3), (-3, 4.2, 3)], dl); lantai(-3, 3, 1.87, 4.2, ub, tz); lampu((-.2, 3.4, 2.4), (-.6, 2.4, 1), 30, .4, (1, .72, .42)); lampu((-.45, 1.95, 2.0), (-.9, 2.35, 1.1), 5, .25, (1, .80, .58)); aset('painted_wooden_cabinet', (1.5, 3.9, tz)); kr = G.kain('gorden', '#c9583f', 'rough_linen', 4, .4)
    for x0, x1 in ((.18, .40), (.84, 1.06)): P = [(x0 + (x1 - x0) * i / 24, 1.93 + .018 * math.sin(i * 1.6), z) for i in range(25) for z in (.80, 1.95)]; baru(jaring(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(24)], kr))
    at = kayu('plafon', 'kitchen_wood', '#d8c7ae', .7, .6, gelap=.7); lantai(-3.4, 3.4, -.5, 1.75, at, 2.62, .05); baru(kotak((0, -.45, 2.52), (3.4, .05, .07), kus, .006))
    for x in (-1.62, 1.62): baru(kotak((x, .10, 1.35), (.065, .065, 1.15), bahan('tiang', '#efe6d2', .7, bintik=.4), .008)); baru(kotak((x, .10, .30), (.09, .09, .10), kus, .008))
    aset('potted_plant_01', (1.42, 1.38, tz), 20, .95); aset('potted_plant_02', (-1.48, .95, tz), 0, .9)
    # satu lampu kuning tergantung
    kb = bahan('kap lampu', '#2f5d50', .35, lapis=.5); lx, ly, lz = -.10, .62, 2.02; baru(bubut([(.02, .13), (.05, .11), (.15, .0), (.153, .0), (.052, .116), (.02, .137)], kb, 48), (lx, ly, lz)); baru(bubut([(0, -.03), (.024, -.02), (.028, 0), (.012, .04), (0, .05)], bahan('bohlam', '#ffdf9e', .3, pancar=14.), 20), (lx, ly, lz + .04)); baru(kawat([[(lx, ly, lz + .12), (lx, ly, 2.6)]], .004, bahan('kabel', '#26221f', .6)))
    lampu((lx, ly, lz - .04), (lx, ly, 0), 30, .06, (1, .70, .36), 'POINT'); lampu((1.5, -2.3, 2.1), (.3, .1, .9), 15, 1.0, (1, .80, .58)); lampu((-2.6, -2.0, 2.4), (.2, 0, .9), 14, 1.6, (.50, .66, 1)); lampu((-5, -9, 7), (.6, -2, 0), 1.0, 3, (.45, .60, 1), 'SUN'); langit((.10, .17, .42), .22); ev.exposure = .95
    # halaman: jalan setapak basah, genangan, pagar, rumah tetangga
    jb = kayu('jalan basah', 'concrete_floor_worn_001', '#8d949c', .8, .16); baru(kotak((1.05, -2.6, .012), (.42, 2.55, .012), jb, .004)); baru(kotak((0, -5.6, .010), (9, 1.4, .010), jb, .004)); gn = bahan('genangan', '#0c1118', .02, lapis=1.)
    for x, y, u, k in ((1.0, -1.7, .24, 1.5), (.55, -2.9, .20, 1.3), (-.6, -1.6, .30, 1.7), (1.3, -5.1, .45, 1.8), (-1.4, -4.9, .40, 1.6), (2.2, -2.4, .26, 1.4)): baru(jaring([(x + u * k * math.cos(a) * (1 + .16 * math.sin(3 * a + x)), y + u * math.sin(a) * (1 + .14 * math.cos(2 * a + y)), .0265) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], [tuple(range(40))], gn, False))
    pg = kayu('kayu pagar', 'kitchen_wood', '#d5e3dc', .9, .4); pagar(-4.2, .48, -3.85, pg); pagar(1.66, 4.4, -3.85, pg)
    for x in (.50, 1.64): baru(kotak((x, -3.85, .55), (.06, .06, .55), pg, .008)); baru(kotak((x, -3.85, 1.12), (.075, .075, .02), pg, .008))
    for x, w, c in ((-3.4, 1.7, '#3f5e6b'), (.9, 1.8, '#6b4a45'), (4.9, 1.6, '#4c5f45')): baru(kotak((x, -9.2, 1.3), (w, .8, 1.3), bahan('rumah jauh ' + c, c, .9), .02)); baru(jaring([(x - w - .25, -8.1, 2.55), (x + w + .25, -8.1, 2.55), (x + w + .1, -9.2, 3.35), (x - w - .1, -9.2, 3.35)], [(0, 1, 2, 3)], bahan('genting jauh', '#3a2320', .8), False)); baru(kotak((x + .4, -8.395, 1.45), (.32, .01, .34), bahan('jendela malam', '#ffc46a', .5, pancar=.8), 0)); baru(kotak((x + .4, -8.38, 1.45), (.012, .012, .34), kus, 0))
    A.tambahan.append(tetesan(-1.4, 1.5, -.52, 2.5, .03))
    # tokoh
    ay = A.pemain('darto', x=.30, y=.13, hadap=0, lihat=(.30, -.27, .76), senyum=.15, condong=6); ay.duduk(tz); r1 = A.pemain('rini', x=2.3, y=-5.7, hadap=-150, lihat=(.6, -2, .9), senyum=.2); r2 = A.pemain('rini', x=.95, y=.10, hadap=-14, lihat=(.35, -.05, 1.05), senyum=.5, condong=3); r2.duduk(tz)
    ib = A.pemain('yati', x=-.80, y=2.52, z=tz, hadap=8, lihat=(.30, .1, 1.0), senyum=0, sedih=.5, alis=.4, kerut=-.5); bi = A.pemain('bimo', x=-1.03, y=2.13, z=tz, hadap=20, lihat=(.30, .1, 1.0), alis=.7, kerut=-.4, senyum=0, datar=.7, condong=5); ci = A.pemain('cici', x=-.70, y=2.05, z=tz, hadap=24, lihat=(.30, .1, 1.0), alis=.9, O=.15, senyum=0, condong=5)
    A.tambahan += [Tampak(p.R, [(14.9, 99)]).atur for p in (ib, bi, ci)]; A.tambahan += [Tampak(r1.R, [(40, 57)]).atur, Tampak(r2.R, [(57, 99)]).atur]; ucap(ay, '40-darto', '41-darto', '42-darto', '43-darto', '45-darto', '47-darto'); ucap(r1, '44-rini'); ucap(r2, '46-rini', '48-rini')
    # amplop di tangan: dibaca, lalu dibuka
    am = amplop(); C = (.30, -.27, .76); Ga = Gerak(am, C, (-30, 0, 180)); ikut(Ga); ay.raih(-1, .01, kiri=(.412, -.185, .660), kanan=(.188, -.185, .660)).k(-1, .01, g_kiri=.8, g_kanan=.8)
    ay.k(3.2, .6, alis=.3, kerut=-.3).k(7.9, .4, g_kanan=.35); M = Matrix.Translation(C) @ Euler((R(-30), 0, R(180))).to_matrix().to_4x4()
    for (w, a, z), x in zip(W.KATA['40-darto']['kata'], (-.044, -.018, .016, .040)): p = M @ Vector((x, 0, -.012)); ay.raih(U['40-darto'] + a - .2, .22, kanan=(p.x - .010, p.y + .070, p.z - .060))
    ay.raih(12.6, .5, kanan=(.188, -.185, .660)).k(12.6, .3, g_kanan=.8); ay.k(12.9, .8, lihat=(.1, -4, 1.25), senyum=.35, alis=.5, condong=2).k(13.9, .8, senyum=.85, lihat=(.30, -.27, .76), condong=6)
    sr = surat_rini(); Gs = Gerak(sr, C, (-30, 0, 180)); ikut(Gs); A.tambahan.append(Tampak(sr, [(18.5, 999)]).atur); D = (.30, -.28, .785); ay.raih(18.2, .4, kanan=(.27, -.215, .745)); ay.k(18.0, .5, alis=.5, kerut=.2, senyum=.5); Gs.k(18.8, 1.2, (.30, -.33, .865), (-38, 0, 180)); ay.raih(18.8, 1.2, kanan=(.215, -.245, .775))
    Ga.k(20.79, .01, (-.24, .03, tz + .004), (-90, 0, 14)); Gs.k(20.79, .01, D, (-30, 0, 180)); ay.raih(20.79, .01, kiri=(.398, -.175, .645), kanan=(.202, -.175, .645)); N = Matrix.Translation(D) @ Euler((R(-30), 0, R(180))).to_matrix().to_4x4()
    def telusur(k, L_):
        for (w, a, z), (x, y) in zip(W.KATA[k]['kata'], L_): p = N @ Vector((x, 0, y)); ay.raih(U[k] + a - .2, .22, kanan=(p.x - .010, p.y + .096, p.z - .116))
    ay.k(20.8, .1, g_kanan=.35, senyum=.45, kerut=.1); telusur('41-darto', ((-.060, .076), (-.045, .076), (-.010, .076), (.045, .076), (-.050, .050), (.005, .050), (.045, .050)))
    ay.k(26.7, 1.2, senyum=0, sedih=.35, kerut=-.6, alis=.2); ay.raih(27.0, .8, kanan=(.202, -.175, .645)); ay.k(28.4, .8, sedih=.6, kerut=-.9); telusur('42-darto', ((-.045, .024), (.030, .024), (-.045, -.002), (.005, -.002), (-.050, -.028), (.010, -.028)))
    ay.k(33.4, .8, sedih=.75, kerut=-1., alis=.5); ay.raih(35.4, .5, kanan=(.202, -.175, .645)); Gs.k(36.0, 1.5, (.33, -.25, .545), (-78, 0, 180)); ay.raih(36.0, 1.5, kiri=(.455, -.155, .575), kanan=(.19, -.155, .575)); ay.k(36.0, 1.0, lihat=(.3, -.9, .55), condong=9)
    ay.k(37.6, .9, kanan=(-.020, -.375, 1.285), g_kanan=.5, pejam=1., sedih=.9, condong=11); [ay.k(39. + i * 1.1, .5, condong=13).k(39.5 + i * 1.1, .5, condong=10.5) for i in range(7)]
    # Rini pulang, berhenti di pagar
    r1.jalan(40.4, 3.3, 1.07, -3.62, .40); r1.k(43.6, .5, hadap=-169); r1.k(43.3, .6, lihat=(.30, .1, .95), senyum=0, datar=.6); r1.k(45.2, .5, lihat=(-.24, .03, .25), alis=.8, O=.25).k(46.4, .6, lihat=(.33, -.17, .6), O=0).k(47.4, .7, lihat=(.30, .1, 1.05), sedih=.6, datar=0, kerut=-.8, alis=.3)
    py = payung(); r1.k(-1, .01, kanan=(-.20, -.20, .93), g_kanan=.9)
    def bawa(t):
        if t < 57: bpy.context.view_layer.update(); py.location = r1.R.matrix_world @ Vector((-.20, -.235, .95)); py.rotation_euler = (R(4), R(-5), r1.R.rotation_euler.z)
        else: py.location = (1.95, -.62, .245); py.rotation_euler = (R(-62), R(0), R(-150))
    A.tambahan.append(bawa); lampu((.1, -2.7, 1.5), (1.07, -3.6, 1.2), 7, .6, (1, .78, .52))
    ay.k(48.2, .8, kanan=(-.17, -.30, .90), pejam=0., lihat=(1.05, -3.6, 1.2), condong=3, sedih=.6, alis=.7, g_kanan=.3); ay.k(51.2, .8, sedih=.35)
    r1.k(51.9, .6, sedih=.1, senyum=.35, kerut=-.6); r1.jalan(54.2, 3.0, 1.02, -1.0, .40)
    ay.k(54.9, .5, alis=.9, lihat=(1.05, -2.6, 1.15)); ay.k(56.9, .1, lihat=(.95, .10, 1.02), sedih=.2, alis=.3, hadap=8)
    # duduk berdua
    r2.k(-1, .01, kiri=(.075, -.27, .84), kanan=(-.075, -.27, .84), g_kiri=.4, g_kanan=.4); r2.k(59.6, .8, lihat=(.7, -3.5, 1.2), senyum=.7).k(60.9, .5, lihat=(.35, -.05, 1.05), alis=.5); r2.k(62.4, .5, senyum=1.); ay.k(61.6, .8, senyum=.35, sedih=.3, kerut=-.8)
    [ay.k(64.9 + i * .28, .13, condong=6).k(65.04 + i * .28, .13, condong=2.5) for i in range(4)]; ay.k(64.6, .4, senyum=1., alis=.4, sedih=0).k(64.6, .3, pejam=.75).k(66.0, .3, pejam=0.).k(67.8, .4, pejam=.6, senyum=1.).k(68.7, .4, pejam=.0); [ay.k(67.7 + i * .3, .14, condong=6).k(67.85 + i * .3, .14, condong=3) for i in range(4)]
    r2.k(68.9, .5, lihat=(.32, -.05, 1.05), sedih=0, alis=.3, kerut=-.6, senyum=.6).k(72.4, .5, senyum=1.); A.tambahan += [air_mata(ay, [(33.9, 1.6, 36.8), (48.6, 1.2, 53.), (55., .1, 57.0), (65.4, 1.4, 69.4)]), air_mata(r2, [(70.8, 1.6, 79.)])]
    # merangkul, sandar di bahu; keluarga keluar tersenyum
    ay.raih(73.2, 1.0, kiri=(.80, .33, .80)).k(73.2, .8, g_kiri=.1, lihat=(.75, -.4, .95), senyum=.8, kerut=-.4); r2.k(73.4, 1.1, x=.86, miring=-11, lihat=(.55, -1.6, .75), kepala=(4, -14, 0), senyum=.75, pejam=0.); r2.k(75.4, .8, pejam=1.); ay.k(76.2, 1.0, lihat=(.45, -4, 1.0), miring=3)
    ib.k(72.9, .01, x=-.62, y=2.02, hadap=22, senyum=.9, sedih=0, kerut=0); bi.k(72.9, .01, x=-1.02, y=1.94, hadap=28, senyum=.9, O=0, kerut=0, datar=0); ci.k(72.9, .01, x=-.72, y=1.62, hadap=22, senyum=1., O=0)
    A.tambahan.append(tanpa_kepala(ay, [(5.2, 8.2), (20.8, 24.2), (30.0, 33.4)]))
    A.bidik(0, (-.75, -3.3, 1.22), (.02, .4, 1.14), (-.45, -2.6, 1.17), (.08, .4, 1.08), 34, (.3, .1, 1), 4); A.bidik(5.2, (.30, -.01, 1.05), (.30, -.27, .755), (.30, -.03, 1.01), (.30, -.27, .76), 40, C, 8); A.bidik(8.2, (.66, -1.22, 1.06), (.29, .08, .96), (.58, -1.08, 1.06), (.29, .08, .98), 44, (.30, -.05, 1.04), 4)
    A.bidik(14.9, (-.42, .05, 1.16), (-.88, 2.1, 1.20), (-.47, .22, 1.16), (-.88, 2.1, 1.20), 42, (-.85, 2.1, 1.1), 4); A.bidik(17.9, (-.42, -1.12, 1.08), (.27, -.04, .92), (-.34, -1.02, 1.08), (.27, -.04, .93), 46, (.28, -.15, .95), 4); A.bidik(20.8, (.30, .03, 1.10), (.30, -.28, .775), (.30, .01, 1.07), (.30, -.28, .78), 36, D, 8)
    A.bidik(24.2, (.06, -.98, 1.00), (.30, .05, 1.00), (.10, -.84, 1.01), (.30, .05, 1.03), 48, (.30, -.05, 1.04)); A.bidik(30.0, (.30, .03, 1.09), (.30, -.28, .765), (.30, .01, 1.06), (.30, -.28, .765), 38, D, 8); A.bidik(33.4, (.62, -1.30, 1.02), (.29, .02, .93), (.56, -1.55, 1.04), (.29, .02, .92), 46, (.30, -.05, 1.04), 4)
    A.bidik(41.0, (.98, 1.48, 1.40), (.88, -3.6, .92), (1.0, 1.30, 1.38), (.92, -3.6, .96), 36, (1.07, -3.6, 1.1), 2.2); A.bidik(45.0, (.52, -1.85, 1.24), (1.05, -3.6, 1.16), (.56, -2.05, 1.24), (1.05, -3.6, 1.18), 42, (1.05, -3.55, 1.2)); A.bidik(48.9, (.62, -1.20, 1.04), (.30, .05, .99), (.58, -1.12, 1.04), (.30, .05, 1.0), 48, (.32, -.05, 1.04)); A.bidik(52.1, (.60, -2.25, 1.24), (1.05, -3.6, 1.20), (.62, -2.15, 1.24), (1.05, -3.5, 1.20), 52, (1.05, -3.5, 1.2))
    A.bidik(55.0, (.62, -1.14, 1.04), (.30, .05, 1.0), None, None, 50, (.32, -.05, 1.04)); A.bidik(57.0, (.52, -2.25, 1.12), (.66, .1, .90), (.58, -1.98, 1.10), (.66, .1, .92), 37, (.6, 0, 1.), 4); A.bidik(64.4, (.60, -1.18, 1.03), (.31, .05, 1.0), (.55, -1.05, 1.03), (.31, .05, 1.02), 48, (.32, -.05, 1.04)); A.bidik(69.2, (.45, -1.10, 1.03), (.94, .05, .98), (.50, -1.0, 1.03), (.94, .05, 1.0), 50, (.93, -.03, 1.)); A.bidik(73.0, (.62, -2.3, 1.12), (.42, .3, .98), (.55, -3.3, 1.28), (.34, .4, 1.04), 36, (.55, .1, 1.), 5.6)

def kasur():
    # kamar: kasur rendah menempel dinding, lima orang di bawah satu selimut
    dn = kayu('tembok', 'painted_plaster_wall', '#8fb3c7', .5, .85); ub = kayu('lantai', 'terrazzo_tiles', '#d9cbb8', .8, .4); mh = kayu('kusen', 'dark_wood', '#c98f63', .8, .5); y1 = 1.62; zk = .45; gt = G.kain('gorden', '#c9583f', 'rough_linen', 4, .4)
    dinding(-2.3, 2.5, y1, 2.8, dn, [(.62, 1.42, 1.62, 2.38)]); bingkai(.62, 1.42, 1.62, 2.38, y1 + .01, mh); baru(kotak((1.02, y1 + .02, 2.0), (.012, .02, .38), mh, .003)); lantai(-2.3, 2.5, -4, 1.62, ub); lantai(-2.3, 2.5, -4, 1.8, bahan('plafon', '#d8d2c4', .9), 2.84, .04); bidang([(-2.0, y1, 0), (-2.0, -4, 0), (-2.0, -4, 2.8), (-2.0, y1, 2.8)], dn); bidang([(2.3, y1, 0), (2.3, -4, 0), (2.3, -4, 2.8), (2.3, y1, 2.8)], dn)
    for x0, x1 in ((.50, .72), (1.32, 1.54)): P = [(x0 + (x1 - x0) * i / 24, y1 - .05 + .018 * math.sin(i * 1.6), z) for i in range(25) for z in (1.56, 2.44)]; baru(jaring(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(24)], gt))
    baru(kotak((.10, .92, .13), (1.32, .66, .13), mh, .02)); baru(kotak((.10, .92, .355), (1.30, .645, .095), G.kain('kasur', '#efe3cf', 'cotton_jersey', 5, .5), .05, 6)); baru(kotak((.10, 1.585, .62), (1.34, .025, .50), mh, .02))
    for x, w in ((-.72, '#e9b44c'), (-.05, '#d86f57'), (.62, '#6ea08c'), (1.12, '#e9b44c')): baru(kotak((x, 1.45, .74), (.29, .075, .22), G.kain('bantal ' + w, w, 'cotton_jersey', 5, .5), .07, 8))
    # foto keluarga, lampu, bulan
    baru(kotak((-.72, y1 - .012, 1.98), (.17, .012, .13), mh, .004)); baru(kotak((-.72, y1 - .026, 1.98), (.145, .002, .105), kertas('#e8d7b0'), 0)); [baru(bubut([(0, 0), (r, 0), (r, .001), (0, .001)], bahan('foto ' + w, w, .7), 24, 'y'), (-.72 + x, y1 - .0285, 1.98 + z), skala=(1, 1, 1.15)) for x, z, r, w in ((-.07, .0, .032, '#4b3a2c'), (0, .015, .034, '#c98d17'), (.07, .0, .030, '#586b5a'), (-.035, -.05, .027, '#d8690f'), (.035, -.055, .025, '#cf5f76'))]
    aset('side_table_01', (-1.62, 1.25, 0), 0, 1.); lampu((-1.55, .85, 1.45), (0, .8, 1.), 9, .16, (1, .68, .36), 'POINT'); lu = lampu((.1, .1, 2.45), (.1, 1., .8), 34, .5, (1, .76, .48)); lk = lampu((-1.1, -2.0, 2.0), (.1, 1., 1.), 30, 1.2, (1, .80, .58)); lampu((1.9, -1.4, 2.1), (.2, 1., 1), 13, 1.2, (.55, .70, 1)); lampu((1.6, 3.2, 3.2), (.6, 1.2, 1.4), 25, .5, (.45, .62, 1)); langit((.10, .17, .45), .10); ev.exposure = .80
    e0 = {l: l.data.energy for l in (lu, lk)}; A.tambahan.append(lambda t: [setattr(l.data, 'energy', e * (1 - .45 * halus((t - 108) / 8))) for l, e in e0.items()])
    ay = A.pemain('darto', x=.02, y=1.16, hadap=0, lihat=(.02, .74, .98), senyum=.3, condong=3); ib = A.pemain('yati', x=-.72, y=1.20, hadap=16, lihat=(-.05, .8, 1.0), senyum=.6); ri = A.pemain('rini', x=.62, y=1.18, hadap=-14, lihat=(.08, .8, 1.0), senyum=.6); bi = A.pemain('bimo', x=1.08, y=.98, hadap=-26, lihat=(.1, .8, 1.0), senyum=.5); ci = A.pemain('cici', x=-.42, y=.84, hadap=26, lihat=(.02, .8, 1.0), senyum=.7)
    K_ = ((ay, .27), (ib, .23), (ri, .28), (bi, .22), (ci, .17)); [p.duduk(zk + (.07 if p is ci else -.02)) for p, _ in K_]; ucap(ay, '49-darto', '52-darto'); ucap(ci, '50-cici'); ucap(ri, '51-rini')
    selimut([(p.J['x'](0), p.J['y'](0) - .02, w, p.t.u['d'] * 1.72 + .055) for p, w in K_], zk, -1.24, 1.44, .22, 1.10, G.kain('selimut', '#2f7f7b', 'knitted_fleece', 4, .8))
    # buku dongeng asli, kacamata bening
    bk, buka = buku_dongeng(); Gb = Gerak(bk, (.02, .74, 1.02), (24, 0, 0)); ikut(Gb); Jb = Jalur(14.); A.tambahan.append(lambda t: buka(Jb(t))); ay.raih(-1, .01, kiri=(.175, .80, .925), kanan=(-.135, .80, .925)).k(-1, .01, g_kiri=.75, g_kanan=.75)
    pk = pakai_kacamata(ay); km = kacamata_ayah(1.12); A.tambahan += [Tampak(pk, [(0, 103.9)]).atur, Tampak(km, [(103.9, 999)]).atur]; Gk = Gerak(km, (.02, .97, 1.30), (0, 0, 0)); ikut(Gk)
    for p, kr_, kn_ in ((ib, (.13, -.24, .70), (-.13, -.24, .70)), (ri, (.12, -.24, .72), (-.12, -.24, .72)), (bi, (.13, -.24, .64), (-.13, -.24, .64)), (ci, (.09, -.20, .46), (-.09, -.20, .46))): p.k(-1, .01, kiri=kr_, kanan=kn_)
    ay.k(83.4, .6, kerut=.5, lihat=(.06, .74, 1.02), alis=.1, senyum=.1)
    for (w, a, z), x in zip(W.KATA['49-darto']['kata'], (.10, .07, .02, -.05, -.08)): ay.k(U['49-darto'] + a - .2, .25, lihat=(x, .74, 1.0))
    ay.k(U['49-darto'] + 4.9, .4, kerut=0, alis=.7, senyum=.9, lihat=(.1, -2, 1.25))
    # hening: saling pandang
    ib.k(90.2, .5, senyum=0, datar=.5, alis=.6); ri.k(90.4, .5, senyum=0, datar=.4, alis=.6); bi.k(90.3, .5, senyum=0, datar=.6, alis=.8); ci.k(90.2, .4, senyum=0, datar=.6, kerut=.5); bi.k(91.0, .4, lihat=(.62, 1.0, 1.15)); ri.k(91.2, .4, lihat=(1.0, .9, 1.1)); ib.k(91.4, .4, lihat=(.02, 1.0, 1.25)); ay.k(91.2, .5, senyum=.4, lihat=(-.6, .9, 1.1)); ci.k(92.3, .4, lihat=(.02, .98, 1.26), datar=0, alis=.3)
    # tertawa
    for p, m, n in ((ay, 94.7, 9), (ib, 94.9, 8), (ri, 94.8, 8), (bi, 94.5, 10)):
        p.k(m, .3, lihat=(-.42, .5, 1.0) if p is ay else (-.40, .8, 1.05) if p is bi else (.02, .6, 1.15), senyum=1., datar=0, sedih=0, alis=.6, kerut=0, O=.45).k(m + .2, .3, pejam=.85); [p.k(m + .2 + i * .34, .16, condong=8).k(m + .37 + i * .34, .16, condong=2) for i in range(n)]; p.k(m + 3.3, .5, O=0, senyum=.8).k(m + 3.0, .5, pejam=0.)
    ci.k(94.9, .5, kerut=.2, lihat=(-.6, 1.1, 1.1)).k(96.0, .5, kerut=0, senyum=1., O=.35).k(96.2, .3, pejam=.8).k(98.0, .4, O=0, pejam=0.); ib.k(95.6, .5, lihat=(-.4, .9, .95)); ri.k(98.2, .5, lihat=(.05, .8, 1.02)); ay.k(98.3, .5, lihat=(.5, 1.0, 1.15)); bi.k(98.3, .5, lihat=(.1, .85, 1.1))
    # Rini menutup buku, menyandarkan kepala
    ri.raih(98.9, .8, kanan=(.22, .78, 1.02)).k(98.9, .5, g_kanan=.2); Jb.k(99.8, .9, 87.); ay.raih(99.8, .9, kiri=(.075, .80, .925), kanan=(-.055, .82, .915)); ri.raih(99.8, .9, kanan=(.12, .74, 1.00)); Gb.k(101.9, 1.1, (-.05, .64, .892), (0, -90, -80)); ay.raih(101.9, 1.1, kiri=(.21, .76, .93), kanan=(-.16, .78, .93))
    ri.raih(101.6, .7, kanan=(.42, .88, .90)); ri.k(101.8, 1.1, x=.54, miring=-10, kepala=(3, -13, 0), lihat=(.1, -1.5, .95), senyum=.75)
    # melepas kacamata, menatap langit-langit
    ay.k(103.0, .9, kanan=(-.185, -.255, 1.345), g_kanan=.6); Gk.k(103.9, .6, (.0, .84, 1.27), (10, 0, 0)).k(104.5, .9, (-.14, .70, .945), (30, 0, 14)); ay.k(103.9, .6, kanan=(-.17, -.375, 1.335)).raih(104.5, .9, kanan=(-.255, .76, .935)); ay.k(105.3, .9, lihat=(.20, -1.1, 2.35), senyum=.55, alis=.4, condong=-2)
    ci.k(106.0, 1.2, miring=9, lihat=(.02, .9, 1.25), senyum=.6); bi.k(106.6, 1.2, miring=-6, lihat=(.05, .9, 1.25), senyum=.5); ib.k(105.6, .8, lihat=(.02, .95, 1.25), senyum=.8)
    for p, t in ((ci, 111.2), (bi, 113.0), (ri, 114.2)): p.k(t, 1.2, pejam=1., O=0, senyum=.4)
    ay.k(113.2, 1.2, lihat=(.35, .4, .95), senyum=.7); ib.k(114.6, 1.4, lihat=(-.4, .8, .95))
    A.bidik(79, (.18, -2.75, 1.50), (.18, 1.1, .98), (.18, -2.45, 1.45), (.18, 1.1, .98), 32, (.1, .9, 1.1), 4); A.bidik(84.0, (.30, -.28, 1.22), (.02, 1.02, 1.16), (.25, -.14, 1.22), (.02, 1.02, 1.17), 42, (.02, .97, 1.26), 4); A.bidik(89.9, (.18, -1.95, 1.40), (.18, 1.1, .96), (.18, -1.85, 1.40), (.18, 1.1, .96), 29, (.1, .95, 1.1), 5.6)
    A.bidik(92.5, (.30, -.22, 1.12), (-.38, .82, 1.03), (.26, -.16, 1.12), (-.38, .82, 1.03), 44, (-.42, .72, 1.0)); A.bidik(94.5, (.18, -1.80, 1.38), (.18, 1.1, .96), (.18, -1.98, 1.40), (.18, 1.1, .96), 29, (.1, .95, 1.1), 5.6); A.bidik(98.7, (.34, -.80, 1.24), (.27, 1.0, 1.10), (.32, -.70, 1.24), (.27, 1.0, 1.09), 39, (.35, .95, 1.2), 4)
    A.bidik(102.6, (.36, -.52, 1.20), (.16, 1.05, 1.14), (.32, -.42, 1.18), (.16, 1.05, 1.16), 40, (.02, .97, 1.26), 4); A.bidik(106.2, (.18, -1.85, 1.40), (.18, 1.1, .96), (.18, -2.95, 1.55), (.18, 1.1, .98), 31, (.1, .95, 1.1), 5.6)

{'teras': teras, 'kasur': kasur}[nama](); os.makedirs(folder, exist_ok=True); print('SIAP', nama, round(time.time() - m0), 's', flush=True)
F = [int(round(float(i) * W.FPS)) for i in daftar.split(',')] if ':' not in daftar else list(range(*map(int, daftar.split(':')))); sc = bpy.context.scene
for f in F:
    p = os.path.join(folder, f'{f:05d}.jpg')
    if os.path.exists(p): continue
    m = time.time(); A.atur(f / W.FPS); sc.render.filepath = p + '.t.jpg'; bpy.ops.render.render(write_still=True); os.replace(p + '.t.jpg', p); print('GAMBAR', f, round(f / W.FPS, 2), round(time.time() - m, 1), 's', flush=True)
