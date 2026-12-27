"""Part 1 "Kacamata Ayah Ketinggalan": blender -b --factory-startup -P part1.py -- <adegan> <folder> <lebar> <tinggi> <sampel> <detik,...|awal:akhir:langkah (nomor gambar)>"""
import sys, os, time, math
SINI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [SINI, os.path.join(SINI, '..', 'film'), os.path.join(SINI, '..', 'blender')]
import bpy, waktu1 as W
nama, folder, L, T, S, daftar = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
from adegan import *
from properti import *
U = W.UCAP; m0 = time.time(); A = Adegan(*W.ADEGAN[nama]); mesin(int(S), int(L), int(T)); ev = bpy.context.scene.view_settings
def ucap(p, *n):
    for i in n: p.bicara(U[i], W.KATA[i]['kata'])
def ikut(*b): A.tambahan.extend(i.atur for i in b)

def teras():
    # rumah: lantai teras setinggi 21 cm, dinding di y = 1.75; halaman di y < 0
    dn = kayu('tembok', 'yellow_plaster', '#fff3d6', .55, .8); ub = kayu('tegel', 'terracotta_floor_tiles', '#ffd9c4', 1.1, .32); kus = kayu('kusen', 'kitchen_wood', '#7fa89a', .9, .45, (0, 90, 0), .75); tz = .21
    dinding(-3.2, 3.2, 1.75, 3.0, dn, [(-1.25, -.50, 0, 2.05), (.18, 1.06, .82, 1.92)]); baru(kotak((0, 1.742, .32), (3.2, .006, .11), kayu('plin', 'terracotta_floor_tiles', '#d99a80', 1.1, .4), .002)); lantai(-3.2, 3.2, -.02, 1.75, ub, tz, .21); lantai(-9, 9, -9, -.02, kayu('rumput', 'grass_ground', '#ffffff', .7, .95), 0)
    baru(kotak((0, -.012, tz - .012), (3.2, .022, .016), bahan('tepi teras', '#b9b1a4', .7, bintik=.6), .005)); bingkai(-1.25, -.50, tz, 2.05, 1.76, kus, bawah=False); bingkai(.18, 1.06, .82, 1.92, 1.76, kus); baru(kotak((.62, 1.77, 1.37), (.014, .02, .55), kus, .003))
    pt = kosong('daun pintu', (-1.25, 1.80, tz)); dk = kayu('daun pintu', 'dark_wood', '#a9c3b6', .8, .5, (0, 90, 0), .9); baru(kotak((.375, 0, .92), (.372, .02, .915), dk, .004), induk=pt); pt.rotation_euler.z = R(68)
    for z, h in ((.48, .30), (1.32, .38)): baru(kotak((.375, -.022, z), (.25, .008, h), dk, .006), induk=pt)
    # dalam rumah: gelap hangat
    dl = bahan('dinding dalam', '#c9a877', .9); bidang([(-3, 4.2, 0), (3, 4.2, 0), (3, 4.2, 3), (-3, 4.2, 3)], dl); lantai(-3, 3, 1.87, 4.2, ub, tz); lampu((.4, 3.2, 2.5), (.4, 3, 0), 26, .4, (1, .72, .42)); aset('painted_wooden_cabinet', (1.5, 3.9, tz)); kr = G.kain('gorden', '#c9583f', 'rough_linen', 4, .4)
    for x0, x1 in ((.18, .34), (.93, 1.06)):
        P = [(x0 + (x1 - x0) * i / 24, 1.93 + .018 * math.sin(i * 1.6), z) for i in range(25) for z in (.80, 1.95)]; baru(jaring(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(24)], kr))
    # atap teras, tiang, tanaman, perabot
    at = kayu('plafon', 'kitchen_wood', '#d8c7ae', .7, .6, gelap=.7); lantai(-3.4, 3.4, -.5, 1.75, at, 2.62, .05); baru(kotak((0, -.45, 2.52), (3.4, .05, .07), kus, .006))
    for x in (-1.62, 1.62): baru(kotak((x, .10, 1.35), (.065, .065, 1.15), bahan('tiang', '#efe6d2', .7, bintik=.4), .008)); baru(kotak((x, .10, .30), (.09, .09, .10), kus, .008))
    aset('potted_plant_01', (1.25, 1.30, tz), 20, .95); aset('potted_plant_02', (-1.42, 1.25, tz), 0, .9); aset('potted_plant_04', (1.28, .62, tz), 60, 1.1); aset('plastic_broom', (1.45, 1.62, tz), 0); kp = gelas_kopi(); kp.location = (.78, .16, tz + .005)
    sd = G.kulit_kerut('sandal hijau', '#3c5f3a', .6)
    lampu((-5.5, -5.2, 3.0), (0, .6, .7), 4.6, 1.2, (1, .69, .40), 'SUN'); lampu((1.8, -2.6, 2.0), (0, .3, 1), 24, 2.2, (.75, .86, 1)); langit((1, .90, .78), .62, 'suburban_garden', 120); ev.exposure = .15
    ay = A.pemain('darto', x=.30, y=.13, hadap=-14, lihat=(.6, -3, 1.0), senyum=.35, condong=4); ay.duduk(tz); bi = A.pemain('bimo', x=-2.3, y=-.42, hadap=80, lihat=(0, 0, 1.), senyum=0, datar=.5, kerut=.5); ri = A.pemain('rini', x=.60, y=2.35, z=tz, hadap=0, lihat=(-.2, 0, .8), senyum=0, datar=.6)
    ucap(bi, '01-bimo', '03-bimo'); ucap(ay, '02-darto', '04-darto'); sr = surat(); G1 = Gerak(sr, (-2.3, -.2, .6), (0, 0, 80)); ikut(G1)
    # Ayah menyeruput kopi, Bimo datang menyembunyikan surat di belakang badan
    kpg = Gerak(kp, (.78, .16, tz + .005)); ikut(kpg); ay.raih(.2, .01, kiri=(.76, .10, .36)); m = (.33, -.13, 1.0); kpg.k(.3, 1.2, (.40, -.17, .86)); ay.raih(.3, 1.2, kiri=(.46, -.10, .84)).k(.2, .1, g_kiri=.7); kpg.k(1.9, 1.2, (.78, .16, tz + .005)); ay.raih(1.9, 1.2, kiri=(.76, .10, .36)).k(3.2, .6, kiri=(.15, -.30, .62), g_kiri=.2)
    ay.k(-1, .01, kanan=(-.16, -.30, .62)); bi.jalan(.1, 2.7, -.46, -.42); bi.k(2.7, .5, hadap=42); bi.k(-1, .01, kiri=(.10, .17, .66), kanan=(-.10, .17, .68)); ay.k(2.0, .7, lihat=(-.42, -.40, 1.18)); bi.k(2.6, .6, lihat=(.25, -.05, 1.05), kepala=(4, 0, 0))
    bi.k(3.6, .4, lihat=(-.2, -1.2, .5)); bi.k(4.4, .4, lihat=(.25, -.05, 1.05), alis=.7)
    # menyerahkan surat (kata "surat" di detik 6)
    G1.k(4.9, .01, (-.52, -.24, .74), (0, 0, 30)).k(5.2, .9, (-.18, -.46, .93), (-8, 0, 40)); bi.k(5.0, .3, kiri=(.24, .02, .66)).raih(5.2, .9, kiri=(-.25, -.45, .80), kanan=(-.33, -.42, .80)).k(5, .8, g_kiri=.75, g_kanan=.75); vis = Tampak(sr, [(5.15, 99)]); A.tambahan.append(vis.atur)
    ay.k(5.4, .5, lihat=(-.18, -.46, .93), condong=7); G1.k(8.9, .9, (.16, -.33, .86), (-24, 0, 172)); ay.raih(7.9, .8, kanan=(-.06, -.42, .82)).k(8.0, .6, g_kanan=.8); ay.raih(8.9, .9, kanan=(.06, -.27, .78), kiri=(.27, -.24, .78)).k(8.9, .5, g_kiri=.8); bi.k(8.8, .7, kiri=(.10, -.16, .70), kanan=(-.06, -.17, .70), g_kiri=.5, g_kanan=.5)
    ay.k(9.2, .6, lihat=(.16, -.33, .86), kerut=.8, alis=-.3, senyum=0, datar=.7); G1.k(9.9, .6, (.16, -.40, .92), (-20, 0, 172)); ay.raih(9.9, .6, kanan=(.06, -.33, .83), kiri=(.27, -.30, .83))   # menjauhkan kertas
    # meraba saku lalu kepala, "Waduh"
    ay.raih(11.0, .5, kiri=(.52, -.02, .80)).k(11.0, .3, g_kiri=.1, lihat=(.55, -.3, .7), kerut=0, alis=.8, datar=0); ay.raih(11.7, .25, kiri=(.50, -.05, .74)).raih(12.0, .25, kiri=(.52, -.02, .82)); ay.k(12.5, .6, kiri=(.27, -.06, 1.44), lihat=(.1, -2, 1.5)); ay.k(13.2, .25, kiri=(.24, -.10, 1.50)).k(13.5, .25, kiri=(.27, -.06, 1.46))
    ay.k(14.2, .6, kiri=(.17, -.30, .72), lihat=(-.42, -.40, 1.18), senyum=.3, alis=.3); G1.k(14.4, .7, (.16, -.36, .84), (-24, 0, 172)); ay.raih(14.4, .7, kanan=(.06, -.29, .75), kiri=(.27, -.26, .75)).k(14.4, .5, g_kiri=.8)
    bi.k(10.6, .5, lihat=(.2, -.2, .95), alis=.9, kerut=-.3, O=.2, datar=0); bi.k(15.6, .4, lihat=(.16, -.33, .86)); bi.k(18.6, .3, lihat=(-.9, -1.6, 1.0), O=0, datar=.7); bi.k(20.2, .35, lihat=(.25, -.05, 1.05), datar=.3, alis=.6); bi.k(23.2, .6, senyum=.7, datar=0, alis=.2)
    # bangga, lalu tanda tangan
    ay.k(23.6, .7, senyum=1., alis=.6, lihat=(-.42, -.40, 1.18)); pn = pulpen(); Gp = Gerak(pn, (.10, -.40, .84), (30, 35, 0)); ikut(Gp); A.tambahan.append(Tampak(pn, [(27.6, 31.6)]).atur); ay.raih(24.9, .8, kiri=(-.20, -.30, 1.00)).k(24.9, .6, g_kiri=.1)      # mengusap bahu Bimo
    G1.k(27.2, .7, (.10, -.30, .70), (-62, 0, 172)); ay.raih(27.2, .7, kanan=(.02, -.20, .62), kiri=(.20, -.24, .76)).k(27.2, .7, lihat=(.10, -.34, .66), g_kiri=.85, condong=11)
    cr = coretan(); cr.parent = sr; A.tambahan.append(lambda t: setattr(cr.data, 'bevel_factor_end', max(.001, min(1, (t - 28.3) / 1.6))))
    M = Matrix.Translation((.10, -.30, .70)) @ Euler((R(-62), 0, R(172))).to_matrix().to_4x4()
    for i in range(18):
        x = i / 17; q = M @ Vector((.058 * x, -.0013, -.094 + .009 * math.sin(x * 21) * (1 - x * .6))); Gp.k(28.3 + 1.6 * x - .09, .09, tuple(q)); ay.raih(28.3 + 1.6 * x - .09, .09, kiri=(q.x + .035, q.y + .035, q.z + .085))
    ay.k(30.3, .7, lihat=(-.42, -.40, 1.18), condong=5).raih(30.2, .7, kiri=(.36, -.22, .66)); G1.k(30.4, 1.0, (-.14, -.44, .90), (-10, 0, 40)); ay.raih(30.4, 1.0, kanan=(-.06, -.36, .82)); bi.raih(30.9, .6, kiri=(-.23, -.45, .78), kanan=(-.32, -.42, .78)); G1.k(31.7, .7, (-.32, -.60, .84), (-30, 0, 220)); bi.raih(31.7, .7, kiri=(-.24, -.54, .73), kanan=(-.42, -.54, .73)); ay.k(31.8, .8, kanan=(-.16, -.30, .62), kiri=(.15, -.30, .62), g_kanan=.2, g_kiri=.2)
    bi.k(31.8, .6, lihat=(-.32, -.62, .84)); bi.k(32.6, 1.8, senyum=0, sedih=.75, alis=.35, kerut=-.9); ri.k(33.5, .8, kepala=(3, 5, 0), kerut=-.7, alis=.3); ay.k(33.2, .8, lihat=(1, -4, 1.2), senyum=.7)
    A.bidik(0, (-.75, -4.7, 1.30), (-.05, .5, 1.02), (-.35, -4.0, 1.24), (-.02, .4, .98), 38, (0, 0, 1), 4); A.bidik(3.9, (.75, -1.75, 1.18), (-.38, -.32, 1.06), (.62, -1.62, 1.18), (-.36, -.34, 1.06), 58, (-.44, -.42, 1.15)); A.bidik(8.9, (-.62, -1.9, 1.16), (.20, -.05, .98), (-.52, -1.75, 1.14), (.20, -.05, 1.0), 50, (.24, -.1, 1.0)); A.bidik(12.3, (.15, -2.7, 1.18), (-.06, 0, 1.05), None, None, 46, (.2, 0, 1.))
    A.bidik(15.5, (.155, .05, 1.10), (.155, -.355, .842), (.155, .03, 1.075), (.155, -.355, .845), 40, (.16, -.36, .84), 5.6); A.bidik(18.6, (.42, -1.55, 1.18), (-.44, -.40, 1.12), (.32, -1.42, 1.17), (-.44, -.40, 1.12), 70, (-.44, -.5, 1.15)); A.bidik(23.9, (-.25, -2.5, 1.20), (-.04, -.1, 1.04), (-.20, -2.25, 1.18), (-.03, -.1, 1.05), 48, (.2, -.1, 1.05))
    A.bidik(27.9, (.30, .02, 1.04), (.10, -.33, .67), (.27, -.01, 1.0), (.10, -.33, .67), 44, (.12, -.33, .66), 5.6); A.bidik(30.2, (.1, -2.55, 1.18), (-.08, -.1, 1.02), None, None, 48, (-.2, -.3, 1.05)); A.bidik(32.2, (.10, -1.75, 1.08), (-.44, -.42, 1.08), (.02, -1.50, 1.10), (-.44, -.42, 1.10), 66, (-.44, -.52, 1.15)); A.bidik(35.0, (.20, -.75, 1.42), (.62, 2.2, 1.38), (.26, -.45, 1.42), (.62, 2.2, 1.40), 62, (.6, 2.25, 1.5))

def makan():
    dn = kayu('tembok', 'beige_wall_001', '#cfe0d2', .5, .85); ub = kayu('lantai', 'terrazzo_tiles', '#f2e2cf', .8, .35); ky = kayu('meja', 'wood_table_001', '#ffdcb8', .8, .4); mh = kayu('kusen', 'dark_wood', '#c98f63', .8, .5); dinding(-3, 3, 1.75, 2.9, dn); lantai(-3, 3, -5, 1.75, ub); baru(kotak((0, 1.742, .07), (3, .008, .07), mh, .002)); bidang([(-2.4, 1.75, 0), (-2.4, -5, 0), (-2.4, -5, 2.9), (-2.4, 1.75, 2.9)], dn); bidang([(2.4, 1.75, 0), (2.4, -5, 0), (2.4, -5, 2.9), (2.4, 1.75, 2.9)], dn)
    meja((0, 0, 0), (.62, .40), .60, ky); aset('painted_wooden_cabinet', (-1.25, 1.45, 0)); aset('potted_plant_04', (1.25, 1.45, 0), 0, 1.5); j = B.Jam(); j.R.location = (.62, 1.72, 1.98); j.pukul(7, 12)
    # bingkai foto keluarga dan kalender
    baru(kotak((-.12, 1.735, 1.93), (.17, .012, .13), mh, .004)); baru(kotak((-.12, 1.721, 1.93), (.145, .002, .105), kertas('#e8d7b0'), 0)); [baru(bubut([(0, 0), (r, 0), (r, .001), (0, .001)], bahan('foto ' + w, w, .7), 24, 'y'), (-.12 + x, 1.7185, 1.93 + z), skala=(1, 1, 1.15)) for x, z, r, w in ((-.07, .0, .032, '#4b3a2c'), (0, .015, .034, '#c98d17'), (.07, .0, .030, '#586b5a'), (-.035, -.05, .027, '#d8690f'), (.035, -.055, .025, '#cf5f76'))]
    for x, y, z, b in ((0, .16, 0, 3), (-.40, -.02, 40, 5), (.40, -.02, 70, 6)): p = piring(True, b); p.location = (x, y, .60); p.rotation_euler.z = R(z)
    ts = aset('tea_set_01', (.12, -.16, .60), 30, .8); wb = aset('wooden_bowl_01', (-.14, -.14, .60), 0, .7)
    for i in range(6): baru(B.tempe(1.), (-.14 + .045 * math.cos(i * 1.05), -.14 + .045 * math.sin(i * 1.05), .635 + .008 * (i % 2)), (8 * math.sin(i), 9, i * 57))
    lp = aset('modern_ceiling_lamp_01', (0, .05, 2.55), 0, .9); lampu((0, .02, 1.95), (0, 0, 0), 38, .22, (1, .74, .44), 'POINT'); lampu((-1.9, -2.4, 2.3), (0, .3, 1.), 58, 1.2, (1, .82, .62)); lampu((2.0, -1.8, 1.7), (0, .3, 1), 13, 1.5, (.60, .74, 1)); langit((.55, .66, 1), .10); ev.exposure = .25
    ay = A.pemain('darto', x=0, y=.58, hadap=0, lihat=(0, 0, .65), senyum=.3); ay.duduk(.42); bi = A.pemain('bimo', x=.70, y=.02, hadap=-72, lihat=(.3, 0, .62), senyum=.1); bi.duduk(.44); ci = A.pemain('cici', x=-.70, y=.0, hadap=72, lihat=(-.3, 0, .62), senyum=.4); ci.duduk(.54); ib = A.pemain('yati', x=-.98, y=.92, hadap=25, lihat=(-.7, .5, 1.0), senyum=.5); ri = A.pemain('rini', x=.56, y=.86, hadap=-22, lihat=(.2, .3, .7), senyum=.3)
    ucap(ib, '05-yati'); ucap(ay, '06-darto', '10-darto'); ucap(bi, '07-bimo'); ucap(ci, '08-cici'); ucap(ri, '09-rini'); s0 = 37.5
    un = undangan(); Gu = Gerak(un, (-.80, .60, .96), (-10, 0, 25)); ikut(Gu); ib.k(0, .01, x=-1.35, y=.95).jalan(37.6, 1.5, -.50, .84, .36).k(39.0, .5, hadap=20); 
    def ikut_ibu(t): 
        if t < 41.9: w = ib.R.matrix_world; un.location = w @ Vector((.0, -.30, .98)); un.rotation_euler = (R(-18), 0, ib.R.rotation_euler.z + math.pi)
    A.tambahan.append(ikut_ibu); ib.k(0, .01, kiri=(.075, -.23, .89), kanan=(-.075, -.23, .89), g_kiri=.75, g_kanan=.75, lihat=(-.4, .4, .95)); ib.k(40.2, .5, lihat=(0, .5, 1.05))
    # makan
    sk = {}
    for p, x0, y0 in ((ay, 0, .16), (bi, .40, -.02), (ci, -.40, -.02)):
        s = sendok(); p.pasang(s, 'kanan', (0, -.01, -.115), (62, 0, 0)); sk[p.id] = s; p.k(0, .01, g_kanan=.9); u = p.t.u; mul = Vector((p.J['x'](0), p.J['y'](0), 0)); a = R(p.J['hadap'](0)); f = Vector((math.sin(a), -math.cos(a), 0)); n = Vector((-f.y, f.x, 0)); z = p.J['z'](0) + p.t.Hc - .10; at = mul + f * (u['K'][2] + .11) - n * .045 + Vector((0, 0, z - .02)); bw = Vector((x0, y0, .70)) - f * .09 - n * .02
        p.raih(0, .01, kanan=tuple(bw), kiri=tuple(Vector((x0, y0, .655)) - f * .16 + n * .20)); t = s0 + {'darto': .2, 'bimo': .9, 'cici': 1.6}[p.id]
        for i in range(2 if p is ay else 3):
            if t + 2.2 > (43. if p is ay else 44.7): break
            p.raih(t, .7, kanan=tuple(at)).raih(t + 1.0, .7, kanan=tuple(bw)); p.k(t + .7, .2, O=.5).k(t + .95, .2, O=0); t += 2.5
    ay.k(40.9, .5, lihat=(-.5, .8, 1.25)); bi.k(41.2, .5, lihat=(-.4, .8, 1.2)); ci.k(41.3, .5, lihat=(0, .5, 1.05)); ri.k(40.8, .5, lihat=(-.4, .8, 1.2))
    # undangan ke tangan Ayah: diterima terbalik
    Gu.k(41.9, .9, (-.05, .22, .92), (-18, 180, 180)); ib.raih(41.8, .6, kanan=(-.30, .52, .93)).k(42.6, .7, kiri=(.10, -.20, .78), kanan=(-.10, -.20, .78)); ay.raih(41.9, .9, kiri=(.06, .32, .86), kanan=(-.16, .32, .86)).k(41.9, .6, g_kiri=.8, g_kanan=.8, lihat=(-.05, .22, .92), kerut=.5); A.tambahan.append(Tampak(sk['darto'], [(0, 41.9)]).atur); sd2 = sendok(); sd2.location = (.12, .12, .625); sd2.rotation_euler = (R(80), 0, R(70)); A.tambahan.append(Tampak(sd2, [(41.9, 99)]).atur)
    ay.raih(43.3, .5, kiri=(.24, .38, .98)).k(43.4, .4, lihat=(-.5, .8, 1.3), alis=.7, kerut=0, g_kiri=.1)
    for p, t in ((bi, 44.5), (ci, 44.6)): p.k(t, .3, lihat=(0, .5, 1.05), alis=-.3, senyum=0, datar=.8)
    bi.k(46.6, .4, lihat=(-.65, 0, .95)); ci.k(46.7, .4, lihat=(.65, 0, 1.0)); bi.k(47.6, .5, lihat=(.35, .6, 1.2), datar=.3); ay.raih(45.0, .5, kiri=(.06, .32, .86)).k(45, .4, lihat=(.6, -.1, .95), senyum=.4, g_kiri=.8)
    # Rini cepat-cepat menawarkan diri
    ri.k(47.3, .4, lihat=(-.05, .25, .92), alis=.8, senyum=.1, condong=9).k(47.3, .6, x=.44, y=.72, hadap=-38).raih(47.6, .5, kanan=(.16, .36, .92)).k(47.6, .3, g_kanan=.05); ay.k(47.9, .4, lihat=(.45, .7, 1.25)); Gu.k(49.3, .5, (-.10, .27, .90), (-24, 180, 180)); ay.raih(49.3, .5, kiri=(.02, .37, .84), kanan=(-.20, .37, .84)).k(49.4, .4, senyum=.8, kepala=(-5, 0, 0), alis=.4); ri.k(50.2, .7, kanan=None, condong=0, alis=.2, kerut=-.5, senyum=0, g_kanan=.3).k(50.4, .6, lihat=(-.09, .27, .90)); ay.k(51.9, .5, lihat=(-.09, .27, .90), kepala=(0, 0, 0), kerut=.3)
    ib.k(43.2, .6, lihat=(0, .5, 1.05)); ib.k(50.8, .7, lihat=(.45, .7, 1.25), senyum=.6); ri.k(55.0, .8, sedih=.5, lihat=(0, .55, 1.05), kepala=(2, 6, 0))
    A.bidik(37.5, (.62, -3.35, 1.62), (-.06, .3, .92), (.36, -3.05, 1.55), (-.04, .3, .95), 38, (0, .3, .9), 4); A.bidik(40.2, (.52, -1.25, 1.34), (-.38, .75, 1.10), (.42, -1.05, 1.32), (-.38, .75, 1.12), 46, (-.48, .8, 1.25)); A.bidik(42.9, (-.28, -1.35, 1.22), (0, .5, .98), (-.20, -1.2, 1.20), (0, .5, 1.0), 48, (0, .5, 1.05)); A.bidik(44.9, (0, -2.75, 1.36), (0, .1, .92), (0, -2.6, 1.34), (0, .1, .93), 40, (0, .1, .95), 5.6)
    A.bidik(47.5, (-.55, -1.25, 1.34), (.22, .62, 1.08), (-.48, -1.12, 1.32), (.22, .62, 1.10), 48, (.2, .6, 1.15)); A.bidik(51.9, (-.02, .66, 1.32), (-.095, .27, .90), (-.03, .62, 1.27), (-.10, .27, .90), 40, (-.10, .27, .90), 5.6); A.bidik(54.7, (-.10, -.75, 1.36), (.44, .74, 1.28), (-.02, -.55, 1.36), (.44, .74, 1.30), 62, (.44, .68, 1.33))

def hajatan():
    import warga
    mr, em, pt = G.kain('kain merah', '#a5161f', 'cotton_jersey', 2.5, .3, kilau=.5), G.kain('kain emas', '#d99b2b', 'cotton_jersey', 2.5, .3, kilau=.6), G.kain('kain putih', '#f3e9d6', 'cotton_jersey', 2.5, .3, kilau=.4)
    lantai(-9, 9, -9, 9, kayu('aspal', 'concrete_floor_worn_001', '#cfc4b4', .5, .9)); lantai(-2.2, 2.2, -3.2, 5.6, G.kain('karpet', '#8c1c22', 'knitted_fleece', 3, .8), .012, .012)
    # langit-langit kain melengkung, belang merah-emas-putih
    for j in range(16):
        x0, x1 = -3.2 + j * .4, -2.8 + j * .4; P = []
        for i in range(41):
            y = -3.2 + i * .23; z = 2.72 - .17 * abs(math.sin((y + 3.2) / 1.84 * math.pi)) ** 0.8 * -1 + .0
            for q in range(5): x = x0 + (x1 - x0) * q / 4; P.append((x, y, z - .09 * math.sin(q / 4 * math.pi)))
        baru(jaring(P, [(5 * i + q, 5 * i + q + 1, 5 * i + q + 6, 5 * i + q + 5) for i in range(40) for q in range(4)], (mr, em, pt)[j % 3]))
    def tirai(x0, x1, y, z0, z1, b, n=60, l=.03): P = [(x0 + (x1 - x0) * i / n, y + l * math.sin(i * 1.3), z) for i in range(n + 1) for z in (z0, z1)]; return baru(jaring(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], b))
    for x in (-2.15, 2.15):
        for y in (-1.2, 1.6, 4.4): baru(kotak((x, y, 1.35), (.045, .045, 1.35), pt, .02)); baru(kotak((x, y, 1.75), (.06, .06, .05), mr, .02)); 
    # pelaminan
    tirai(-2.2, 2.2, 5.35, 0, 2.8, pt, 90, .05); tirai(-2.2, -1.1, 5.2, 0, 2.8, em, 30, .05); tirai(1.1, 2.2, 5.2, 0, 2.8, em, 30, .05); baru(kotak((0, 4.8, .12), (1.7, .55, .12), mr, .02)); g = random.Random(8); mm, pp, kn = bahan('bunga merah muda', '#e88aa0', .6), bahan('bunga putih', '#fbf4ea', .6), bahan('bunga kuning', '#f0b429', .6)
    for q, b in enumerate((mm, pp, kn)): bola_bunga([(1.05 * math.cos(a) + g.gauss(0, .09), 5.05 + g.gauss(0, .05), 1.45 + .95 * math.sin(a) + g.gauss(0, .09)) for a in [g.uniform(-.2, 3.34) for _ in range(90)]], .085, b, q)
    aset('painted_wooden_chair_01', (-.33, 4.8, .24), 0); aset('painted_wooden_chair_01', (.33, 4.8, .24), 0)
    # meja prasmanan di kiri belakang
    baru(kotak((-1.55, 1.9, .37), (.42, 1.1, .37), pt, .02)); baru(kotak((-1.55, 1.9, .745), (.45, 1.13, .006), em, .004)); lg = bahan('baja', '#d9dbdd', .16, 1.)
    for i in range(4): y = 1.1 + i * .52; baru(kotak((-1.55, y, .82), (.20, .15, .06), lg, .02)); baru(bubut([(0, .11), (.07, .10), (.15, .05), (.165, 0)], lg, 40), (-1.55, y, .88), skala=(1.15, .88, 1))
    # lampu untai, janur
    bl = [(x, y) for y in (-2.2, -.6, 1.0, 2.6, 4.2) for x in np.linspace(-2.1, 2.1, 9)]; hb = [bahan('bola lampu ' + w, w, .3, pancar=9.) for w in ('#ffd27a', '#ff8a5c', '#ffe9b0')]; kw = bahan('kabel', '#26221f', .6)
    for i, (x, y) in enumerate(bl): baru(bubut([(0, -.035), (.020, -.025), (.026, 0), (.014, .024), (0, .034)], hb[i % 3], 16), (x, y, 2.44 - .10 * math.cos(x * 1.5)))
    for y in (-2.2, -.6, 1.0, 2.6, 4.2): baru(kawat([[(x, y, 2.48 - .10 * math.cos(x * 1.5)) for x in np.linspace(-2.1, 2.1, 30)]], .004, kw))
    jn = bahan('janur', '#d9d46a', .5)
    for q in (-1, 1):
        P, F = [], []; ax = lengkung([(q * 1.95, -.9, 1.2), (q * 1.95, -.95, 2.0), (q * 1.7, -1.1, 2.42), (q * 1.25, -1.2, 2.28), (q * 1.02, -1.25, 1.95)], 14); baru(kawat([ax], .014, jn))
        for i, c in enumerate(ax[6::2]): n = len(P); L = .34; w = .012; a = i * 1.1; d = Vector((.22 * math.cos(a), .22 * math.sin(a), -L)); P += [tuple(Vector(c) + v) for v in (Vector((-w, 0, 0)), Vector((w, 0, 0)), d * .6 + Vector((w, 0, 0)), d, d * .6 + Vector((-w, 0, 0)))]; F.append(tuple(range(n, n + 5)))
        baru(jaring(P, F, jn, False))
    # papan bunga
    pb = kosong('papan bunga', (1.10, 1.75, 0), (0, 0, -14)); baru(kotak((0, 0, 1.12), (.62, .02, .46), G.kain('beludru', '#17324f', 'knitted_fleece', 5, .4), .01), induk=pb); hr = bahan('huruf emas', '#f0c04a', .35, .4); hp = bahan('huruf putih', '#fbf6ea', .5)
    teks('Selamat Menempuh\nHidup Baru', .092, hp, (0, -.024, 1.36), induk=pb, huruf=HURUF); teks('DEWI & ANTON', .135, hr, (0, -.024, 1.07), induk=pb, huruf=HURUF); teks('Turut berbahagia,\nwarga Gang Mawar', .052, hp, (0, -.024, .84), induk=pb, huruf=HURUF)
    for q, b in enumerate((mm, pp, kn)):
        P = []
        for i in range(70): u = g.uniform(0, 4); s, f = int(u), u % 1 * 2 - 1; P.append([(f * .64, -.03, 1.60), (.64, -.03, 1.12 + f * .48), (f * .64, -.03, .64), (-.64, -.03, 1.12 + f * .48)][s])
        baru_ = bola_bunga([(x + g.gauss(0, .02), y + g.gauss(0, .012), z + g.gauss(0, .02)) for x, y, z in P], .050, b, 10 + q); baru_.parent = pb
    for q in (-1, 1): baru(kotak((q * .45, .05, .55), (.02, .02, .55), bahan('bambu', '#b8924f', .6), .004), induk=pb)
    # tamu
    IDS = list(warga.WARGA); TM = [(IDS[0], -1.0, 3.2, 40), (IDS[1], -.55, 3.5, -60), (IDS[2], .30, 3.6, 30), (IDS[3], .75, 3.3, -40), (IDS[4], -1.0, 2.0, 80)]; tamu = []
    for id, x, y, h in TM: t = warga.buat(id); t.R.location = (x, y, 0); t.R.rotation_euler.z = R(h); t.ekspresi(senyum=.8); t.ayun('L', 40, 4, 60); t.ayun('R', 30, 4, 70); tamu.append((t, h))
    def ramai(t):
        for i, (w, h) in enumerate(tamu): w.gerak('kepala', 4 * math.sin(t * 1.3 + i), 0, 14 * math.sin(t * .5 + i * 2)); w.R.rotation_euler.z = R(h + 4 * math.sin(t * .4 + i)); w.ayun('R', 34 + 12 * math.sin(t * 1.4 + i * 1.7), 4, 74 + 14 * math.sin(t * 1.4 + i * 1.7))
    A.tambahan.append(ramai)
    lampu((-3.4, -4.2, 3.6), (0, .3, .9), 3.0, 2, (1, .90, .74), 'SUN'); lampu((-1.6, -2.6, 2.4), (0, .2, 1), 60, 1.4, (1, .86, .68)); lampu((1.9, -2.2, 1.8), (0, .2, 1), 26, 1.4, (1, .70, .60)); lampu((0, 3.6, 2.5), (0, 4.8, 1.2), 60, .8, (1, .84, .60)); langit((1, .95, .88), .75, 'suburban_garden', 60); ev.exposure = .05
    ay = A.pemain('darto', x=-.36, y=.36, hadap=14, senyum=.6, lihat=(-.1, -.1, .9)); berkemeja(ay); ib = A.pemain('yati', x=.13, y=.46, hadap=0, senyum=.35, lihat=(.1, .1, .9)); ri = A.pemain('rini', x=.58, y=.34, hadap=-14, senyum=.25, lihat=(.5, 0, .9)); bi = A.pemain('bimo', x=-.17, y=-.20, hadap=10, senyum=.6, lihat=(-.1, -.6, .7)); ci = A.pemain('cici', x=.30, y=-.26, hadap=-8, senyum=.7, lihat=(.3, -.7, .5))
    ucap(ib, '11-yati'); ucap(ay, '12-darto'); ucap(ri, '13-rini'); ucap(ci, '14-cici'); beku = 83.0
    def makanan(p, benih, dz, mulai, akhir, jeda=2.7):
        """Piring di telapak kiri dan sendok di tangan kanan; menyuap sampai `akhir`."""
        u = p.t.u; z = u['B'] - dz; pl = piring(True, benih); pl.parent = p.t.p['badan']; pl.location = (.07, -u['d'] - .20, z - u['P']); pl.scale = (.92,) * 3; p.k(0, .01, kiri=(.125, -u['d'] - .115, z - .035), t_kiri=(48, 0, 0), g_kiri=.1, siku_kiri=-8); s = sendok(); p.pasang(s, 'kanan', (0, -.01, -.115), (64, 0, 0)); bw = (-.045, -u['d'] - .125, z + .085); at = (-.055, -u['K'][2] - .10, p.t.Hc - .115); p.k(0, .01, kanan=bw, g_kanan=.9); t = mulai
        while t + 1.8 < akhir: p.k(t, .7, kanan=at).k(t + 1.05, .7, kanan=bw); p.k(t + .75, .2, O=.6).k(t + 1.0, .2, O=0); t += jeda
        return pl
    makanan(ay, 1, .30, 59.2, 83); makanan(ib, 2, .29, 60.0, 65); makanan(bi, 7, .27, 58.8, 82.9, 2.2); ri.k(0, .01, kiri=(.07, -.22, .80), kanan=(-.07, -.22, .80), g_kiri=.8, g_kanan=.8)
    kn_, tt = kotak_nasi(); Gk = Gerak(kn_, (.30, -.49, .49), (0, 0, -8)); ikut(Gk); ci.raih(0, .01, kiri=(.405, -.43, .50), kanan=(.195, -.46, .50)).k(0, .01, g_kiri=.3, g_kanan=.3, t_kiri=(30, 0, 0), t_kanan=(30, 0, 0)); Gt = Jalur(-112.); Gt.k(85.4, 2.6, 0.); A.tambahan.append(lambda t: setattr(tt, 'rotation_euler', (R(Gt(t)), 0, 0)))
    un = undangan(); Gu = Gerak(un, (.52, .07, .90), (-22, 0, 166)); ikut(Gu)
    # percakapan
    ib.k(62.8, .7, lihat=(-1.2, 2.6, 1.2), kerut=.3, senyum=.1); ib.k(64.2, .7, lihat=(1.6, 1.2, 1.2)); ib.k(65.6, .5, lihat=(-.36, .3, 1.35), alis=.3).k(65.7, .5, miring=-4, condong=3); ay.k(66.6, .5, lihat=(-.2, -1.5, 1.1)); ay.k(69.8, .5, lihat=(.13, .4, 1.25), senyum=.9, alis=.5); ay.k(72.0, .5, lihat=(-.1, -.1, .9))
    ri.k(66.0, .6, lihat=(.52, .07, .90)); ri.k(72.4, .8, lihat=(1.05, 1.6, 1.2), hadap=22, kerut=.4, senyum=0, datar=.5); ri.k(78.2, .5, lihat=(.52, .07, .90), hadap=-6); ri.k(79.2, .4, alis=1., O=.45, datar=0, kerut=-.4); ri.k(80.2, .4, lihat=(.13, .4, 1.25), O=0, condong=2, hadap=-30)
    for p, t in ((ib, 82.9), (ay, 83.2), (bi, 83.3), (ci, 83.4)): p.k(t, .25, lihat=(.4 * (p is not ay), -4, 1.2), O=.0, datar=.9, senyum=0, alis=1., kerut=-.2, napas=.2)
    ib.k(82.5, .3, miring=0, condong=0); ri.k(83.0, .4, lihat=(.2, -4, 1.2), hadap=0, datar=.8, alis=.4)
    for p, t in ((ay, 84.3), (bi, 84.5), (ib, 84.8), (ri, 85.0)): p.k(t, .5, lihat=(.30, -.4, .72))
    ci.k(84.9, .5, lihat=(.30, -.49, .52)); ci.raih(85.2, .4, kanan=(.21, -.52, .66)).raih(85.6, 2.3, kanan=(.24, -.62, .585)).k(85.2, .4, t_kanan=(0, 0, 0)); ci.k(88.4, .4, lihat=(-.1, -2.6, 1.1), senyum=.5, datar=0, alis=.5); ci.k(90.9, .4, senyum=1.); ay.k(91.0, .5, lihat=(.13, .4, 1.25), senyum=.2)
    A.bidik(58.5, (.55, -4.6, 1.75), (.05, 1.6, 1.35), (.25, -3.7, 1.55), (.05, .8, 1.15), 34, (.1, .3, 1), 5.6); A.bidik(62.6, (-.35, -2.55, 1.28), (.10, .2, 1.02), (-.15, -2.35, 1.26), (.10, .2, 1.03), 44, (.1, .3, 1.1)); A.bidik(65.9, (-.75, -1.35, 1.38), (-.06, .42, 1.17), (-.66, -1.25, 1.38), (-.06, .42, 1.18), 52, (0, .4, 1.25)); A.bidik(72.3, (-.10, -1.25, 1.40), (.56, .36, 1.26), (-.05, -1.12, 1.40), (.56, .36, 1.28), 56, (.56, .28, 1.3))
    A.bidik(74.4, (.72, -.15, 1.28), (1.10, 1.75, 1.13), (.78, .10, 1.25), (1.10, 1.75, 1.13), 40, (1.10, 1.72, 1.1), 5.6); A.bidik(77.2, (.62, .50, 1.36), (.52, .065, .90), (.60, .46, 1.30), (.52, .065, .90), 42, (.52, .07, .9), 5.6); A.bidik(79.4, (-.12, -1.15, 1.36), (.42, .38, 1.22), (-.06, -1.05, 1.36), (.42, .38, 1.23), 50, (.5, .3, 1.28)); A.bidik(82.8, (.10, -2.9, 1.20), (.10, .1, .96), (.10, -2.6, 1.18), (.10, .1, .97), 46, (.1, .1, 1.1), 5.6); A.bidik(85.1, (.42, -1.55, 1.02), (.29, -.35, .66), (.38, -1.42, .98), (.29, -.35, .67), 52, (.3, -.45, .7)); A.bidik(90.5, (.10, -2.75, 1.18), (.10, .1, .96), None, None, 46, (.1, .1, 1.), 5.6)

def malam():
    dn = kayu('tembok', 'painted_plaster_wall', '#8fb3c7', .5, .85); dd = kayu('tembok dapur', 'beige_wall_001', '#e6cfa3', .5, .85); ub = kayu('lantai', 'terrazzo_tiles', '#d9cbb8', .8, .4); mh = kayu('kusen', 'dark_wood', '#c98f63', .8, .5); y1 = 1.6
    dinding(-2.4, 2.6, y1, 2.8, dn, [(.42, 1.16, 0, 2.02)]); lantai(-2.4, 3.2, -4, 5.6, ub); bingkai(.42, 1.16, 0, 2.02, y1 + .06, mh, bawah=False); bidang([(-1.5, y1, 0), (-1.5, -4, 0), (-1.5, -4, 2.8), (-1.5, y1, 2.8)], dn); bidang([(-2.4, 1.725, 0), (3.2, 1.725, 0), (3.2, 1.725, 0), (-2.4, 1.725, 0)], dd); dinding(-2.4, 3.2, 4.6, 2.8, dd)
    # kamar: papan kait, kasur, lemari
    baru(kotak((-.42, y1 - .012, 1.40), (.48, .012, .035), mh, .004)); kt = bahan('kait', '#c9a14e', .25, 1.)
    for x in (-.76, -.42, -.08): baru(kawat([lengkung([(x, y1 - .02, 1.41), (x, y1 - .05, 1.395), (x, y1 - .065, 1.40), (x, y1 - .068, 1.42)])], .005, kt))
    tp = G.kain('handuk biru', '#e6e0d2', 'terry_cloth', 4, .8); baru(kotak((-.77, y1 - .05, 1.16), (.10, .018, .24), tp, .015)); aset('modern_wooden_cabinet', (-1.05, 1.32, 0), 90, .9) if False else None; aset('wicker_basket_01', (.18, 1.38, 0), 0, 1.1)
    # dapur
    ky = kayu('meja', 'wood_table_001', '#ffdcb8', .8, .4); meja((.80, 3.15, 0), (.50, .34), .60, ky); aset('painted_wooden_shelves', (1.95, 4.35, 0), 0, 1.); aset('electric_stove', (-.35, 4.2, 0), 0, .9); aset('jug_01', (1.12, 3.30, .60), 30, .8); aset('wooden_bucket_01', (.05, 4.25, 0)); bk = buku(); bk.location = (.80, 3.10, .60)
    kb = bahan('kap lampu', '#2f5d50', .35, lapis=.5); baru(bubut([(.02, .13), (.05, .11), (.15, .0), (.153, .0), (.052, .116), (.02, .137)], kb, 48), (.80, 3.10, 1.62)); baru(bubut([(0, -.03), (.024, -.02), (.028, 0), (.012, .04), (0, .05)], bahan('bohlam', '#ffdf9e', .3, pancar=14.), 20), (.80, 3.10, 1.66)); baru(kawat([[(.80, 3.10, 1.74), (.80, 3.10, 2.8)]], .004, bahan('kabel', '#26221f', .6)))
    lampu((.80, 3.10, 1.60), (.80, 3.10, 0), 15, .06, (1, .70, .36), 'POINT'); lampu((1.6, 4.3, 2.3), (.8, 3.2, .8), 5, .8, (.55, .68, 1)); lampu((-1.2, -1.2, 2.3), (-.3, 1.2, .9), 21, .7, (.58, .72, 1)); lampu((.9, -.4, 2.2), (-.2, 1., .9), 13, .7, (1, .80, .56)); langit((.35, .48, 1), .05); ev.exposure = .45
    ay = A.pemain('darto', x=.80, y=3.62, hadap=0, lihat=(.76, 3.06, .62), senyum=0, datar=.3, condong=9); ay.duduk(.42); bi = A.pemain('bimo', x=-.35, y=1.12, hadap=170, lihat=(-.3, 1.55, 1.2), senyum=.2)
    ucap(bi, '15-bimo'); ucap(ay, '16-darto')
    # menggantung baju: kait di x = -.42; kacamata jatuh dari saku di 96.4
    bj = baju_gantung(); Gb = Gerak(bj, (-.42, 1.40, 1.06)); ikut(Gb); Gb.k(93.0, 1.3, (-.42, 1.44, 1.45)).k(94.3, .4, (-.42, y1 - .066, 1.415)); bi.raih(0, .01, kiri=(-.45, 1.36, 1.00), kanan=(-.39, 1.36, 1.00)).k(0, .01, g_kiri=.7, g_kanan=.7, hadap=172); bi.raih(93.0, 1.3, kiri=(-.46, 1.40, 1.36), kanan=(-.38, 1.40, 1.36)).k(93.2, 1, lihat=(-.42, 1.5, 1.40)); bi.k(94.9, .7, kiri=None, kanan=None, g_kiri=.3, g_kanan=.3)
    km = kacamata_ayah(); s0 = (-.31, y1 - .10, 1.20); Gm = Gerak(km, s0, (80, 0, 10)); ikut(Gm)
    def ayun(t): bj.rotation_euler = (0, R(5 * math.exp(-(t - 94.7) * .9) * math.sin((t - 94.7) * 5)) if t > 94.7 else 0, 0)
    A.tambahan.append(ayun); lt = (-.20, 1.22, .030); t0 = 95.9
    for i in range(12): a = (i + 1) / 12; Gm.p.k(t0 + .46 * i / 12, .46 / 12, (s0[0] + (lt[0] - s0[0]) * a, s0[1] + (lt[1] - s0[1]) * a, s0[2] + (lt[2] - s0[2]) * a * a))
    Gm.q.k(t0, .46, (200, 0, 60)); Gm.k(t0 + .46, .13, (-.17, 1.16, .10), (300, 0, 100)).k(t0 + .59, .14, (-.15, 1.10, .045), (90, 0, 150)).k(t0 + .73, .25, (-.14, 1.08, .045), (90, 0, 168))
    bi.k(96.5, .4, lihat=(-.14, 1.08, .05), alis=.6, O=.3).k(96.6, .7, hadap=120); bi.k(97.4, .9, condong=52, z=-.10, kepala=(-10, 0, 0)).raih(97.5, .9, kanan=(-.17, 1.13, .16)).k(97.6, .7, g_kanan=.05).k(98.4, .3, g_kanan=.8, O=0)
    # diambil, dilihat, dipakai
    Gm.k(98.8, 1.1, (-.08, .82, 1.02), (0, 0, 28)); bi.raih(98.8, 1.1, kanan=(-.18, .90, .93)).k(98.8, 1.1, condong=0, z=0, hadap=30, kepala=(0, 0, 0)).k(98.8, .8, lihat=(-.08, .82, 1.02), kerut=.3)
    Gm.k(100.4, .7, (-.08, .80, 1.06), (0, 0, 62)).k(101.5, .8, (-.26, .98, 1.17), (0, 0, 30)); bi.raih(101.5, .8, kanan=(-.40, .90, 1.10), kiri=(-.17, .85, 1.10)).k(101.5, .5, g_kiri=.6, pejam=.0); pk = pakai_kacamata(bi); A.tambahan += [Tampak(pk, [(102.3, 999)]).atur, Tampak(km, [(0, 102.3)]).atur]; bi.k(102.6, .6, kiri=(.14, -.24, .72), kanan=(-.14, -.24, .72), g_kiri=.3, g_kanan=.3).k(102.7, .5, lihat=(.02, .75, .82), kerut=0, alis=.3); bi.k(103.6, .5, lihat=(.3, -1.5, 1.25), alis=.9)
    bi.k(104.4, .4, lihat=(.0, -.2, 1.1), kerut=.5, alis=.4)
    # suara dari dapur: menoleh, berjalan ke pintu, mengintip dari tepi kusen
    bi.k(107.2, .5, lihat=(.9, 2.5, 1.1), kerut=0, alis=.7, kiri=None, kanan=None); bi.jalan(107.6, 1.5, .22, 1.22, .34); bi.k(109.0, .5, hadap=150); bi.k(109.2, .6, x=.36, y=1.36, miring=-7, lihat=(.80, 3.4, .95)).k(109.2, .6, kiri=(.02, -.27, .86), g_kiri=.4)
    ay.k(0, .01, kiri=(.16, -.36, .0)).raih(0, .01, kiri=(1.03, 3.27, .66), kanan=(.60, 3.17, .665)).k(0, .01, g_kiri=.2, g_kanan=.8, kerut=.6)
    # jari menelusuri "Ini ibu.": terbaca dari kursi Ayah, x menurun = maju... halaman tulisan di x = .72
    U0 = U['16-darto']; K = W.KATA['16-darto']['kata']; X = [.80, .775, .725, .690]
    X = [.80 - .076 + d for d in (.066, .036, -.012, -.050)][::1]
    for (w, a, z), x in zip(K, X): ay.raih(U0 + a - .25, .3, kanan=(x - .02, 3.135 + .085, .665))
    ay.k(115.5, .5, lihat=(.74, 3.07, .62)); ay.k(U0 + 3.5, .5, alis=.5, kerut=0, senyum=.55, datar=0)
    bi.k(120.9, .5, kanan=(-.02, -.235, 1.015), g_kanan=.35, alis=1., kerut=-.8, O=.3).k(121.0, .5, siku_kanan=20); bi.k(122.6, .8, sedih=.7, O=0); bi.k(123.6, .8, lihat=(.7, 3.4, .75), miring=-3)
    A.bidik(92.5, (.55, -1.35, 1.36), (-.40, 1.3, 1.10), (.42, -1.15, 1.34), (-.40, 1.3, 1.12), 46, (-.36, 1.2, 1.1), 4); A.bidik(95.7, (.10, .10, .42), (-.18, 1.20, .30), (.04, .22, .34), (-.16, 1.12, .14), 40, (-.16, 1.12, .1), 4); A.bidik(98.5, (.45, -.55, 1.16), (-.24, 1.0, 1.02), (.36, -.38, 1.16), (-.24, 1.0, 1.06), 52, (-.22, .92, 1.1)); A.bidik(102.0, (.22, -.25, 1.17), (-.33, 1.08, 1.13), (.16, -.12, 1.17), (-.33, 1.08, 1.13), 58, (-.3, .95, 1.15))
    A.bidik(107.0, (.75, -1.5, 1.42), (.18, 1.5, 1.12), (.62, -1.1, 1.40), (.35, 1.6, 1.10), 40, (.2, 1.2, 1.1), 4); A.bidik(110.2, (.60, .55, 1.32), (.78, 3.5, .98), (.68, .95, 1.28), (.79, 3.5, .97), 44, (.80, 3.45, 1.0)); A.bidik(114.6, (.60, 3.62, 1.08), (.735, 3.09, .62), (.62, 3.58, 1.03), (.725, 3.09, .62), 40, (.73, 3.1, .62), 5.6); A.bidik(118.9, (1.18, 2.30, .98), (.80, 3.5, .97), (1.12, 2.38, .98), (.80, 3.5, .98), 60, (.8, 3.45, 1.)); A.bidik(121.0, (.80, 2.95, 1.12), (.36, 1.40, 1.12), (.72, 2.65, 1.13), (.36, 1.40, 1.13), 56, (.38, 1.3, 1.15))

{'teras': teras, 'makan': makan, 'hajatan': hajatan, 'malam': malam}[nama](); os.makedirs(folder, exist_ok=True); print('SIAP', nama, round(time.time() - m0), 's', flush=True)
F = [int(round(float(i) * W.FPS)) for i in daftar.split(',')] if ':' not in daftar else list(range(*map(int, daftar.split(':')))); sc = bpy.context.scene
for f in F:
    p = os.path.join(folder, f'{f:05d}.jpg')
    if os.path.exists(p): continue
    m = time.time(); A.atur(f / W.FPS); sc.render.filepath = p + '.t.jpg'; bpy.ops.render.render(write_still=True); os.replace(p + '.t.jpg', p); print('GAMBAR', f, round(f / W.FPS, 2), round(time.time() - m, 1), 's', flush=True)
