"""Tokoh berbadan kotak menurut foto asli keluarga (proporsi, rambut, hijab, kain, alas kaki).

Memakai kerangka poros Balok (blender/balok.py). Sumbu bentuk: x kiri tokoh, y atas, z depan.
Bagian bergerak: badan, kepala, lengan, siku, tangan, jari, jempol, paha, lutut, kaki, mata, bola, pejam, alis, rok, bibir.
"""
import os, sys, math, numpy as np, bpy
SINI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(SINI, '..', 'blender')]
import balok
from balok import Balok, kotak, kotak2, elips
from tokoh import isi, jaring, ke_bl, bahan, gambar, smin, smax, ss, ell, kap, lin, _bunga, _sarung, _garis, _denim
BAHAN = os.path.join(SINI, 'aset', 'bahan')
KULIT = '#d4854a'
# P pinggul/pinggang, B bahu, w/d setengah lebar/tebal badan, K setengah ukuran kepala, a setengah lebar lengan, L panjang lengan
UKURAN = {
 'darto': dict(P=.70, B=1.18, w=.225, d=.165, K=(.172, .180, .160), a=.070, L=.60, leher=.012, mata=.064, alis=.0140, kaki=.215),
 'yati': dict(P=.62, B=1.10, w=.180, d=.135, K=(.158, .163, .146), a=.062, L=.54, leher=.008, mata=.059, alis=.0092, kaki=.17),
 'rini': dict(P=.66, B=1.17, w=.158, d=.115, K=(.146, .152, .136), a=.052, L=.55, leher=.008, mata=.055, alis=.0082, kaki=.158),
 'bimo': dict(P=.55, B=1.00, w=.176, d=.125, K=(.158, .156, .144), a=.060, L=.49, leher=.036, mata=.061, alis=.0108, kaki=.172),
 'cici': dict(P=.40, B=.72, w=.132, d=.105, K=(.148, .148, .134), a=.046, L=.35, mata=.057, alis=.0084, kaki=.135),
 'ijah': dict(P=.54, B=.94, w=.172, d=.135, K=(.152, .155, .140), a=.056, L=.47, leher=.006, mata=.057, alis=.0072, kaki=.165)}

# ---------- kain dari foto bahan CC0 ----------
def kain(nama, warna=None, tekstur='cotton_jersey', skala=5., kuat=.5, motif=None, ukuran=.15, w=512, h=512, kilau=.25, ragam=.35):
    """Warna atau motif sendiri, dengan serat (warna dan tonjolan) dari foto kain asli."""
    ada = bpy.data.materials.get(nama)
    if ada: return ada
    m = bpy.data.materials.new(nama); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; c = n.new('ShaderNodeTexCoord')
    def t(img, s, data=False):
        g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (s,) * 3; l.new(c.outputs['Object'], g.inputs['Vector']); i = n.new('ShaderNodeTexImage'); i.image = img; i.projection = 'BOX'; i.projection_blend = .15; l.new(g.outputs['Vector'], i.inputs['Vector'])
        if data: img.colorspace_settings.name = 'Non-Color'
        return i.outputs['Color']
    f = lambda j: bpy.data.images.load(f'{BAHAN}/{tekstur}-{j}.jpg', check_existing=True)
    # serat: terang-gelap foto kain dibagi rata-ratanya, lalu dikalikan ke warna baju
    im = f('warna'); q = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(q); rata = float(q.reshape(-1, 4)[::97, :3].mean()) ** 2.2 + .02
    bw = n.new('ShaderNodeRGBToBW'); l.new(t(im, skala), bw.inputs[0]); r = n.new('ShaderNodeMapRange'); r.clamp = False; r.inputs['From Min'].default_value = 0; r.inputs['From Max'].default_value = rata; r.inputs['To Min'].default_value = 1 - ragam; r.inputs['To Max'].default_value = 1; l.new(bw.outputs[0], r.inputs[0])
    cl = n.new('ShaderNodeClamp'); cl.inputs['Max'].default_value = 1.25; l.new(r.outputs[0], cl.inputs[0]); x = n.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; l.new(cl.outputs[0], x.inputs['Scale']); x.inputs[0].default_value = lin(warna or '#ffffff')
    if motif: l.new(t(gambar(nama, motif, w, h), 1 / ukuran), x.inputs[0])
    l.new(x.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .88; p.inputs['Specular IOR Level'].default_value = .2; p.inputs['Sheen Weight'].default_value = kilau; p.inputs['Sheen Roughness'].default_value = .5
    # kerut lembut + serat
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 3; nz.inputs['Distortion'].default_value = .6; l.new(c.outputs['Object'], nz.inputs['Vector'])
    b0 = n.new('ShaderNodeBump'); b0.inputs['Strength'].default_value = .35; b0.inputs['Distance'].default_value = .012; l.new(nz.outputs['Fac'], b0.inputs['Height'])
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = kuat; b.inputs['Distance'].default_value = .0015; l.new(bw.outputs[0], b.inputs['Height']); l.new(b0.outputs['Normal'], b.inputs['Normal']); l.new(b.outputs['Normal'], p.inputs['Normal']); return m
def kulit_kerut(nama, warna, kasar=.55): return bahan(nama, warna, kasar, spek=.35)

class Tokoh(Balok):
    kulit, warna_rambut, warna_alis, lebar_mulut, warna_mulut = KULIT, '#17110f', '#1c1411', .80, '#40110c'
    def __init__(s, id):
        s.kumisan, s.telinga = id == 'darto', id in ('darto', 'bimo', 'ijah')
        if id == 'ijah': s.kulit, s.warna_rambut, s.warna_alis = '#c67d49', '#d9d5cf', '#b9b2aa'
        balok.UKURAN[id] = UKURAN[id]; super().__init__(id)
    def susun(s):
        u = s.u
        for S, q in (('L', 1), ('R', -1)):
            x = s.pos['lengan.' + S][0]; yt = u['B'] - u['L'] * .88; a = u['a']; s.poros('jari.' + S, (x, yt - a * .75, 0), 'tangan.' + S); s.poros('jempol.' + S, (x - q * a * .35, yt - a * .15, a * .55), 'tangan.' + S)
            k = q * u['w'] * .5; s.poros('lutut.' + S, (k, u['P'] * .53, 0), 'paha.' + S); s.poros('kaki.' + S, (k, .075, -.01), 'lutut.' + S)
        getattr(s, s.id)()
    # ---------- wajah menurut foto: mata hitam lonjong, dua kilau, putih tipis di tepi luar, alis tebal ----------
    def muka(s):
        K, y0, z = np.array(s.u['K']), s.Hc, s.zm; k = K[1] / .156; pipi = (.030, .026, .024)
        def kepala(x, y, w):
            v = kotak((0, y0, 0), K, .098)(x, y, w); return v
        s.f_kepala = kepala; bk = bahan('kulit wajah ' + s.kulit, s.kulit, .52, sss=.18, titik=True, spek=.3); s.kl = bahan('kulit ' + s.kulit, s.kulit, .52, sss=.18, spek=.3)
        def rona(x, y, w):
            m = np.exp(-(((np.abs(x) - K[0] * .60) / .036) ** 2 + ((y - y0 + .046 * k) / .028) ** 2)) * (w > 0) * .42; h = np.exp(-((x / .022) ** 2 + ((y - y0 + .030 * k) / .018) ** 2)) * (w > 0) * .22
            c = lin(s.kulit)[None] + (lin('#de6a4c') - lin(s.kulit)) * (m + h)[:, None]
            return c
        s.bagian('kepala', 'kepala', kepala, (0, y0, 0), K, bk, warna=rona, res=.006); s.blok('leher', 'badan', (0, s.u['B'] - .01, 0), (K[0] * .42, .055, K[2] * .42), .045, s.kl)
        hit, put, kil = bahan('mata hitam', '#0b0706', .06, spek=.8), bahan('mata putih', '#f3eee6', .25), bahan('kilau mata', '#ffffff', .3, pancar=1.2); s.ram = s.b_rambut(s.warna_rambut); ram = s.b_rambut(s.warna_alis)
        for S, q in (('L', 1), ('R', -1)):
            x, y = q * s.u['mata'], y0 + .006 * k; m = s.poros('mata.' + S, (x, y, z), 'kepala'); s.poros('bola.' + S, (x, y, z), 'mata.' + S)
            s.bola('putih', 'mata.' + S, (x + q * .0028, y, z - .001), (.0235 * k, .0322 * k, .0050), put); s.bola('hitam', 'bola.' + S, (x - q * .001, y, z + .0014), (.0200 * k, .0298 * k, .0052), hit)
            s.bola('kilau', 'bola.' + S, (x + .0062 * k, y + .0125 * k, z + .0062), (.0058 * k, .0072 * k, .0016), kil); s.bola('kilau kecil', 'bola.' + S, (x - .0060 * k, y - .0135 * k, z + .0061), (.0028 * k, .0034 * k, .0012), kil)
            t = s.poros('pejam.' + S, (x, y - .006, z), 'kepala'); s.bagian('pejam', 'pejam.' + S, lambda a, b, c: smin(kap(a, b, c, (x - .022 * k, y, z), (x, y - .011, z), .0036), kap(a, b, c, (x, y - .011, z), (x + .022 * k, y, z), .0036), .012), (x, y - .006, z), (.034, .02, .008), bahan('bulu mata', '#1a120f', .9, spek=.0), .0022); t.scale = (0, 0, 0)
            r, ya = s.u['alis'], y0 + .060 * k; s.poros('alis.' + S, (x, ya, z), 'kepala')
            T = [(x + q * (.004 + .031 * k * i), ya + .007 - .012 * (i + .15) ** 2, z + .001 - .006 * (i > .6)) for i in np.linspace(-1, 1, 7)]; tb = [r * (.62 + .38 * math.sin(math.pi * (.12 + .80 * (1 - (i + 1) / 2)))) for i in np.linspace(-1, 1, 7)]
            s.bagian('alis', 'alis.' + S, lambda a, b, c: np.minimum.reduce([kap(a, b, c, T[i], T[i + 1], tb[i], tb[i + 1]) for i in range(6)]), (x, ya, z), (.055, .035, .02), ram, .0028)
        hr = np.array((.026, .021, .024) if s.kumisan else (.0165, .0140, .0165)) * k; s.bola('hidung', 'kepala', (0, y0 - .031 * k, z + .004), hr, bahan('hidung ' + s.kulit, '#cc7440' if s.id != 'ijah' else '#b96c3e', .5, sss=.18, spek=.3), 32, 20)
        s.mulut(y0 - (.092 if s.kumisan else .064) * k)
        if s.telinga:
            r = np.array((.018, .042, .031)) * (k if s.id != 'darto' else 1.05)
            for q in (1, -1):
                c = (q * (K[0] + r[0] * .75), y0 - .010, -.008); s.bagian('telinga', 'kepala', lambda x, y, w: smax(ell(x, y, w, c, r * 1.12), -ell(x, y, w, (c[0] + q * .012, c[1] + .002, c[2] + r[2] * .55), r * (.95, .62, .62)), .006), c, r * 1.3, s.kl, .0036)
    def b_rambut(s, warna):
        nm = 'rambut helai ' + warna; m = bpy.data.materials.get(nm)
        if m: return m
        m = bpy.data.materials.new(nm); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; p.inputs['Base Color'].default_value = (*lin(warna), 1); p.inputs['Roughness'].default_value = .62; p.inputs['Specular IOR Level'].default_value = .28; p.inputs['Anisotropic'].default_value = .5
        c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (260, 260, 14); l.new(c.outputs['Object'], g.inputs['Vector']); q = n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 1; q.inputs['Detail'].default_value = 3; q.inputs['Distortion'].default_value = .4; l.new(g.outputs['Vector'], q.inputs['Vector'])
        b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .002; l.new(q.outputs['Fac'], b.inputs['Height']); l.new(b.outputs['Normal'], p.inputs['Normal']); return m
    # ---------- lengan dan tangan: empat jari beralur + jempol, bisa menggenggam ----------
    def lengan(s, atas, bawah, manset=None):
        a, L, B = s.u['a'], s.u['L'], s.u['B']; ys, yt = B - L * .47, B - L * .88
        for S, q in (('L', 1), ('R', -1)):
            x = s.pos['lengan.' + S][0]
            s.blok('lengan atas', 'lengan.' + S, (x, (B - .010 + ys - a * .55) / 2, 0), (a, (B - .010 - ys + a * .55) / 2, a * 1.05), a * .62, atas, res=.006)
            s.blok('lengan bawah', 'siku.' + S, (x, (ys + a * .55 + yt) / 2, 0), (a * .97, (ys + a * .55 - yt) / 2, a * 1.02), a * .50, bawah, res=.006)
            if manset: s.bagian('manset', 'siku.' + S, lambda p, v, w: kotak((x, yt + .016, 0), (a * .90, .022, a * .94), .016)(p, v, w) + .0012 * np.sin((np.arctan2(p - x, w)) * 34), (x, yt + .016, 0), (a, .026, a), manset, .004)
            r = a * .80; al = lambda w: .0035 * sum(np.exp(-((w - i * r * .47) / .0042) ** 2) for i in (-1, 0, 1))
            s.bagian('telapak', 'tangan.' + S, kotak((x, yt - a * .36, 0), (r * .62, a * .52, r), r * .45), (x, yt - a * .36, 0), (r, a * .6, r), s.kl, .0042)
            s.bagian('jari', 'jari.' + S, lambda p, v, w: kotak((x, yt - a * 1.16, 0), (r * .50, a * .56, r * .98), r * .42)(p, v, w) + al(w), (x, yt - a * 1.16, 0), (r, a * .65, r), s.kl, .0036)
            s.bagian('jempol', 'jempol.' + S, lambda p, v, w: kap(p, v, w, (x - q * r * .15, yt - a * .20, r * .62), (x - q * r * .42, yt - a * .98, r * 1.05), r * .34, r * .27), (x - q * r * .3, yt - a * .6, r * .85), (r * .7, a * .75, r * .7), s.kl, .0036)
    def genggam(s, S, v):
        q = -1 if S == 'L' else 1; s.p['jari.' + S].rotation_euler = (0, math.radians(q * -78 * v), 0); s.p['jempol.' + S].rotation_euler = (math.radians(18 * v), math.radians(q * -22 * v), 0)
    # ---------- kaki: paha dan betis terpisah di lutut ----------
    def kaki(s, b, y0, lipat=None, lebar=.94):
        w, d, P = s.u['w'], s.u['d'], s.u['P']; yl = P * .53; h = w * .5 * lebar
        for S, q in (('L', 1), ('R', -1)):
            x = q * w * .5; dp = d * .86
            s.blok('paha', 'paha.' + S, (x, (yl - .045 + P + .02) / 2, 0), (w * .5 - .002, (P + .02 - yl + .045) / 2, dp), .040, b, res=.006)
            s.blok('betis', 'lutut.' + S, (x, (y0 + yl + .045) / 2, 0), (h, (yl + .045 - y0) / 2, dp * .97), .038, b, res=.006)
            if lipat: s.blok('lipatan', 'lutut.' + S, (x, y0 + .018, 0), (h + .004, .022, dp * .97 + .005), .013, lipat, res=.0045)
    def alas(s, jenis, b, sol, y0, warna2=None):
        w, d = s.u['w'], s.u['d']
        for S, q in (('L', 1), ('R', -1)):
            x, n = q * w * .5, 'kaki.' + S; f = min(w * .42, .078); g = f * 1.62; z0 = .030
            s.blok('pergelangan', 'lutut.' + S, (x, y0 * .6 + .03, -.008), (f * .60, y0 * .5 + .03, f * .66), f * .45, s.kl, res=.005)
            if jenis in ('sandal', 'jepit'):
                s.bagian('sol', n, lambda p, v, k: smax(kotak2(p - x - q * .002, k - z0, f + .006, g + .008, f * .85), np.abs(v - .012) - .011, .006), (x, .012, z0), (f + .01, .014, g + .012), sol, .004)
                jr = [(-.66 + i * .33) for i in range(5)]
                def tel(p, v, k):
                    o = smin(kotak((x, .042, z0 - g * .16), (f * .90, .020, g * .74), .020)(p, v, k), kotak((x, .058, z0 - g * .45), (f * .66, .034, g * .42), .030)(p, v, k), .03)
                    for i, j in enumerate(jr): rr = f * (.27 if i == 0 else .20); o = smin(o, ell(p, v, k, (x + q * f * j, .034, z0 + g * (.70 - .035 * i * i * .5)), (rr, rr * .85, rr * 1.35)), .008)
                    return o
                s.bagian('telapak kaki', n, tel, (x, .05, z0), (f + .01, .05, g + .012), s.kl, .0042)
                if jenis == 'sandal': s.bagian('tali', n, lambda p, v, k: np.maximum(np.maximum(tel(p, v, k) - .0075, -(tel(p, v, k) - .0005)), np.maximum(np.abs(k - z0 - g * .16) - g * .33, .018 - v)), (x, .055, z0 + g * .16), (f + .02, .05, g * .4), b, .004)
                else: s.bagian('tali', n, lambda p, v, k: smin(smin(kap(p, v, k, (x - q * f * .40, .052, z0 + g * .60), (x - q * f * .55, .068, z0 + g * .20), .0105), kap(p, v, k, (x - q * f * .55, .068, z0 + g * .20), (x - q * f * .98, .030, z0 - g * .12), .0095), .006), smin(kap(p, v, k, (x - q * f * .40, .052, z0 + g * .60), (x + q * f * .25, .070, z0 + g * .25), .0105), kap(p, v, k, (x + q * f * .25, .070, z0 + g * .25), (x + q * f * .98, .028, z0 - g * .12), .0095), .006), .004), (x, .05, z0 + g * .2), (f + .015, .05, g * .75), b, .004)
            else:
                s.bagian('sepatu', n, lambda p, v, k: smax(smin(ell(p, v, k, (x, .030, z0 + g * .28), (f * 1.0, .048, g * .74)), kotak((x, .046, z0 - g * .42), (f * .86, .042, g * .52), .038)(p, v, k), .035), .012 - v, .006), (x, .046, z0), (f + .01, .055, g + .012), b, .0042)
                s.bagian('sol', n, lambda p, v, k: smax(kotak2(p - x, k - z0, f + .005, g + .006, f * .82), np.abs(v - (.014 if s.id == 'cici' else .009)) - (.014 if s.id == 'cici' else .008), .005), (x, .014, z0), (f + .01, .018, g + .012), sol, .004)
                if s.id == 'cici':
                    s.bagian('ujung', n, lambda p, v, k: smax(ell(p, v, k, (x, .028, z0 + g * .28), (f * 1.03, .046, g * .765)), (z0 + g * .52) - k, .004), (x, .035, z0 + g * .75), (f + .01, .05, g * .4), sol, .004)
                    for i in range(3): s.bagian('tali', n, lambda p, v, k: kap(p, v, k, (x - f * .46, .079 - i * .0085 + .006, z0 + g * (.02 + i * .19)), (x + f * .46, .079 - i * .0085 + .006, z0 + g * (.02 + i * .19)), .0055), (x, .08 - i * .008, z0 + g * (.02 + i * .19)), (f * .6, .015, .012), sol, .003)
                else: s.bagian('lidah', n, lambda p, v, k: smax(ell(p, v, k, (x, .036, z0 + g * .22), (f * .99, .052, g * .68)), np.abs(k - z0 - g * .10) - g * .13, .006), (x, .06, z0 + g * .1), (f + .01, .05, g * .25), b, .004)
    # ---------- hijab menurut foto: bukaan meruncing di dahi, lipatan di leher, ujung depan segitiga ----------
    def jilbab(s, b, dalam, panjang=.17):
        K, y0, w, d, B = np.array(s.u['K']), s.Hc, s.u['w'], s.u['d'], s.u['B']; t = .021
        luar = kotak((0, y0 + .004, -.012), K + (t * .8, t, t), .118)
        def buka(x, y, k=1.):
            X, Y = np.abs(x), y - y0; a = (K[0] - .013) * k; atas, bw = (K[1] - .012) * k, (K[1] + .004) * k
            u = np.where(Y > -.01, np.clip((Y + .01) / (atas + .01), 0, 1.5), np.clip(-(Y + .01) / (bw - .01), 0, 1.5)); tepi = np.where(Y > -.01, a * np.maximum(1 - u ** 1.9, 0) ** .74, a * np.sqrt(np.maximum(1 - u ** 2.6, 0)))
            return np.where(u < 1, (X - tepi) * .75, np.maximum((X - tepi) * .75, (u - 1) * .1))
        lip = lambda x, y, z: .0032 * np.sin((y * 1.0 - .55 * np.abs(x) + .20 * z) * 95 + 2.2 * np.sin(x * 9)) * ss(y0 - K[1] * .25, y0 - K[1] * .95, y)
        s.bagian('jilbab', 'kepala', lambda x, y, z: smax(luar(x, y, z) + lip(x, y, z), -np.maximum(buka(x, y), .02 - z), .016), (0, y0, 0), K + t + .02, b, .0055)
        s.bagian('ciput', 'kepala', lambda x, y, z: np.maximum(np.maximum(kotak((0, y0, 0), K + .006, .1)(x, y, z), -buka(x, y + .010, .955)), y0 + K[1] * .38 - y), (0, y0, 0), K + .01, dalam, .0055)
        # kain leher dan dada: badan melebar ke bahu, bagian depan turun meruncing
        def dada(x, y, z):
            v = np.clip((B + .055 - y) / (panjang + .055), 0, 1); rx = K[0] * .92 + (w + .044 - K[0] * .92) * ss(0, .75, v); rz = K[2] * .92 + (d + .042 - K[2] * .92) * ss(0, .8, v); o = kotak2(x, z - .004, rx, rz, np.minimum(rx, rz) * .5)
            ujung = B - panjang * .42 - panjang * .58 * ss(.95, .0, np.abs(x) / (w + .03)) ** 1.2 * np.where(z > 0, 1, .55); lp = .0058 * np.sin((y * 1.15 - .75 * np.abs(x)) * 82 + 1.6 * np.sin(z * 14) + 1.2) * ss(B - panjang, B - panjang * .3, y)
            return smax(smax(o + lp, ujung - y, .016), y - B - .050, .03)
        s.bagian('kain dada', 'badan', dada, (0, B - panjang * .4, 0), (w + .05, panjang * .75, d + .05), b, .0055)
    # ---------- rambut ----------
    def helai(s, daftar, dasar, nama='rambut', res=.0052, k=.010, luas=.10):
        K, y0 = np.array(s.u['K']), s.Hc
        def f(x, y, z):
            v = dasar(x, y - y0, z)
            for T, R in daftar:
                for i in range(len(T) - 1): v = smin(v, kap(x, y - y0, z, T[i], T[i + 1], R[i], R[i + 1]), k)
            return v
        s.bagian(nama, 'kepala', f, (0, y0 + .03, 0), K + luas, s.ram, res)
    def gumpal(s, A, B, r, lengkung=.02, arah=(0, 1, 0), n=5):
        """Segumpal rambut runcing dari A ke B, melengkung ke arah tertentu."""
        A, B, c = np.array(A, float), np.array(B, float), np.array(arah, float) * lengkung; t = np.linspace(0, 1, n); return [tuple(A + (B - A) * i + c * math.sin(math.pi * i)) for i in t], [r * (1 - i ** 1.7) + .0022 for i in t]
    # ---------- tokoh ----------
    def darto(s):
        u = s.u; w, d, P, B, K = u['w'], u['d'], u['P'], u['B'], np.array(u['K']); sr = kain('sarung', motif=lambda a, b: _sarung(a, b) * .62, ukuran=.105, tekstur='rough_linen', skala=4, kuat=.35, kilau=.1); cok = kulit_kerut('sandal cokelat', '#4b2b1d')
        c, h = (0, (P + B) / 2, 0), np.array((w, (B - P) / 2 + .012, d)); perut = lambda x, y, z: smin(kotak(c, h, .085)(x, y, z), ell(x, y, z, (0, P + .15, .040), (w * .98, .185, d + .035)), .06)
        s.bagian('badan', 'badan', lambda x, y, z: perut(x, y, z) + .007, c, (w, h[1], d + .07), s.kl, .0065); ribs = lambda x: .0010 * np.sin(x * 520)
        s.bagian('singlet', 'badan', lambda x, y, z: smax(smax(perut(x, y, z) + ribs(x), -elips(x, y - B - .010, .092, .105), .010), -elips(np.abs(x) - w - .012, y - B + .070, .070, .155), .010), c, (w, h[1], d + .07), kain('singlet', '#eee9df', skala=6), .0052)
        # handuk kecil di bahu kanan, seperti di foto
        s.bagian('handuk', 'badan', lambda x, y, z: smax(np.abs(perut(x, y, z) - .014) - .0085, np.maximum(np.abs(x + w * .60) - .050, B - .150 - .05 * (z < 0) - y), .008), (-w * .6, B - .06, 0), (.06, .13, d + .05), kain('handuk', '#f4f0e8', 'terry_cloth', 5, .9), .0055)
        s.lengan(s.kl, s.kl); s.poros('rok', (0, P, 0), 'badan'); y1 = .115
        def rok(x, y, z):
            t = (P + .05 - y) / (P - y1); X = w + .010 - .004 * t; Z = d + .038 - .022 * ss(0, .5, t); v = smax(kotak2(x, z - .010, X, Z, .085) + .0030 * np.sin(np.arctan2(x, z) * 9 + 1.) * ss(.15, 1, t), np.maximum(y1 - y, y - P - .062), .012)
            return v - .0085 * ss(-.052, -.046, x) * ss(.075, .069, x) * (z > 0)     # lipatan kain di depan
        s.bagian('sarung', 'rok', rok, (0, (y1 + P + .06) / 2, .006), (w + .03, (P + .06 - y1) / 2 + .01, d + .06), sr, .0062)
        s.bagian('gulungan', 'rok', lambda x, y, z: smax(kotak2(x, z - .012, w + .018, d + .047, .09), np.abs(y - P - .040) - .021, .016), (0, P + .04, .01), (w + .03, .03, d + .06), sr, .0055)
        s.alas('jepit', cok, cok, .13); y, z = s.Hc - .062, s.zm
        G = [s.gumpal((q * .004, y + .003, z + .012), (q * (.034 + .046 * i), y - .004 - .013 * math.sin(i * 2.2) + .012 * i**3, z + .010 - .006 * i), .0175 - .004 * i, .008) for q in (1, -1) for i in (0, .35, .7, 1)]
        def kumis(a, b, c):
            v = np.full_like(a, 9.)
            for T, R in G:
                for i in range(len(T) - 1): v = smin(v, kap(a, b, c, T[i], T[i + 1], R[i], R[i + 1]), .006)
            return v
        s.bagian('kumis', 'kepala', kumis, (0, y - .004, z + .008), (.10, .034, .034), s.ram, .0034)
        # rambut tipis: dahi tinggi, samping dan belakang tebal
        gr = lambda x, z: -.050 + .075 * ss(-.10, -.03, z) + (.150 - .085 * ss(.055, .172, np.abs(x)) + .032 * np.exp(-((np.abs(x) - .088) / .024) ** 2) - .012) * ss(-.02, .13, z)
        G = [s.gumpal((q * (.01 + .022 * i), .186, .030 - .006 * i), (q * (.05 + .030 * i), .168 - .008 * i, .148 - .012 * i), .014, .012) for q in (1, -1) for i in range(4)] + [s.gumpal((q * .160, .085, -.02 + .03 * i), (q * .183, .012 - .01 * i, .020 + .028 * i), .017, .006, (q, 0, 0)) for q in (1, -1) for i in range(-3, 3)]
        s.helai(G, lambda x, y, z: smax(kotak((0, .003, -.006), K + .011, .10)(x, y, z), (gr(x, z) - y) * .8, .012))
    def rok(s, b, y1, lebar, gel=10, ampl=.006):
        u = s.u; w, d, P = u['w'], u['d'], u['P']; s.poros('rok', (0, P, 0), 'badan')
        def f(x, y, z):
            t = np.clip((P + .10 - y) / (P + .10 - y1), 0, 1); X = w + .004 + lebar * t; Z = d + .004 + lebar * .9 * t; return smax(kotak2(x, z, X, Z, .085) + ampl * np.sin(np.arctan2(x, z) * gel) * t ** 1.5, np.maximum(y1 - y, y - P - .10), .012)
        s.bagian('rok', 'rok', f, (0, (y1 + P + .1) / 2, 0), (w + lebar + .02, (P + .1 - y1) / 2 + .01, d + lebar + .02), b, .0065)
    def yati(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; g = kain('gamis', motif=lambda a, b: _bunga(a, b) * .78, ukuran=.20, tekstur='rough_linen', skala=4, kuat=.3); s.blok('badan', 'badan', (0, (P + B) / 2, 0), (w, (B - P) / 2 + .012, d), .075, g, res=.006)
        s.rok(g, .105, .052); s.lengan(g, g); cok = kulit_kerut('sandal cokelat', '#4b2b1d'); s.alas('sandal', cok, cok, .12); s.jilbab(kain('hijab kuning', '#c98d17', 'cotton_jersey', 5, .3), kain('ciput kuning', '#8a5d10'), .20)
    def rini(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; k = kain('kardigan', '#5f6b50', 'knitted_fleece', 4.5, .9, ragam=.55); s.blok('kaus', 'badan', (0, (P + B) / 2 + .01, 0), (w - .004, (B - P) / 2 + .005, d - .002), .06, kain('kaus putih', '#efe9de', skala=6), res=.006)
        c, h = (0, (P + B) / 2 - .02, 0), (w + .012, (B - P) / 2 + .035, d + .014); yb = P - .055
        def kar(x, y, z):
            v = kotak(c, h, .062)(x, y, z); rus = .0016 * np.sin(np.where(np.abs(z) > d * .8, x, z) * 480) * ss(yb + .048, yb + .040, y); buka = np.abs(x) - .042 - .018 * ss(B - .30, B, y)
            return smax(v + rus, -np.maximum(buka, -z), .010) - .004 * ss(.030, .022, buka) * (z > 0)
        s.bagian('kardigan', 'badan', kar, c, (w + .03, h[1] + .01, d + .03), k, .0052); bn = bahan('kancing hijau', '#50694a', .4)
        for i in range(4): s.bola('kancing', 'badan', (.054, P - .02 + i * .085, d + .0195), (.0085, .0085, .0035), bn)
        s.lengan(k, k, k); s.kaki(kain('celana krem', '#bfa684', 'rough_linen', 5, .3), .100, lebar=1.0); s.alas('sepatu', kulit_kerut('sepatu putih', '#ece5d8', .45), kulit_kerut('sol cokelat', '#8f6a4a'), .085); s.jilbab(kain('hijab hijau', '#586b5a', 'cotton_jersey', 5, .3), kain('ciput hijau', '#8b7a5c'), .13); s.kacamata()
    def kacamata(s, warna='#2a1c16'):
        b = bahan('bingkai ' + warna, warna, .3, spek=.6); y, z, m, k = s.Hc + .001, s.zm + .018, s.u['mata'], s.u['K'][1] / .156; R = .0425 * k
        s.bagian('kacamata', 'kepala', lambda x, v, w: np.minimum(np.hypot(np.hypot(np.abs(x) - m, v - y) - R, w - z) - .0024, kap(np.abs(x), v, w, (0, y + .012, z + .003), (m - R + .001, y + .008, z), .0022)), (0, y, z), (m + .055, .055, .007), b, .0018)
        for q in (1, -1): s.bagian('gagang', 'kepala', lambda x, v, w: kap(x, v, w, (q * (m + R), y + .006, z), (q * (s.u['K'][0] - .004), y + .010, z - .040), .0022), (q * (m + R + .02), y, z - .02), (.04, .02, .035), b, .0018)
    def bimo(s):
        u = s.u; w, d, P, B, K = u['w'], u['d'], u['P'], u['B'], np.array(u['K']); o = kain('hoodie', '#d8690f', 'cotton_jersey', 4.5, .55); rus = lambda x, z: .0014 * np.sin(np.where(np.abs(z) > d * .8, x, z) * 460)
        s.bagian('hoodie', 'badan', lambda x, y, z: smin(kotak((0, (P + B) / 2 + .01, 0), (w + .004, (B - P) / 2 + .002, d + .004), .070)(x, y, z), kotak((0, P + .06, 0), (w + .012, .070, d + .014), .055)(x, y, z), .05), (0, (P + B) / 2, 0), (w + .02, (B - P) / 2 + .02, d + .02), o, .006)
        s.bagian('karet', 'badan', lambda x, y, z: kotak((0, P - .012, 0), (w + .003, .024, d + .004), .014)(x, y, z) + rus(x, z), (0, P - .012, 0), (w + .01, .028, d + .012), o, .0042)
        zs = d + .012; s.bagian('saku', 'badan', lambda x, y, z: smax(kotak((0, P + .105, zs), (.105, .062, .010), .008)(x, y, z), (np.abs(x) + .62 * np.maximum(y - P - .085, 0) - .095), .006), (0, P + .105, zs), (.11, .07, .016), o, .004)
        # tudung terlipat di belakang leher dan bertemu di depan dada
        def tud(x, y, z):
            tg = B + .026 - .040 * ss(-.02, d, z); cincin = np.hypot((np.hypot(x / .118, (z + .006) / (d + .004)) - 1) * .115, (y - tg) * .62) - .030; blk = ell(x, y, z, (0, B - .035, -d - .012), (w * .66, .085, .046))
            return smin(cincin, blk, .035) - .004 * np.sin(np.arctan2(x, z) * 7) * (z < 0)
        s.bagian('tudung', 'badan', tud, (0, B, -.01), (w, .125, d + .055), o, .0055)
        for q in (1, -1): s.bagian('tali', 'badan', lambda x, y, z: smin(kap(x, y, z, (q * .030, B - .035, d + .010), (q * .034, B - .175, d + .013), .0052), kap(x, y, z, (q * .034, B - .172, d + .013), (q * .034, B - .188, d + .013), .0085), .003), (q * .032, B - .11, d + .012), (.016, .095, .014), kain('tali hoodie', '#e6842c'), .0033)
        s.lengan(o, o, o); s.kaki(kain('celana navy', '#2c3550', 'denim_fabric', 4, .35), .095, kain('celana navy', '#2c3550')); hj = kulit_kerut('sandal hijau', '#3c5f3a', .6); s.alas('sandal', hj, hj, .08); rng = np.random.default_rng(11); G = []
        # poni menyapu ke kiri foto, samping acak, jambul di puncak
        for i in range(9):
            t = i / 8; x0 = .105 - .150 * t; x1 = x0 - .050 - .035 * t + (.055 if i < 2 else 0); y1 = .062 + .020 * abs(t - .45) + rng.uniform(-.008, .008) - (.02 if i in (0, 8) else 0); G.append(s.gumpal((x0, .160, .095), (x1, y1, .158 - .022 * abs(t - .4)), .026, .020, (.2, .5, 1)))
        for q in (1, -1):
            for i in range(7): z0 = .105 - i * .038; G.append(s.gumpal((q * .115, .135, z0 * .8), (q * rng.uniform(.176, .200), rng.uniform(.000, .045) - .012 * (i > 3), z0 + rng.uniform(-.012, .012)), .030, .020, (q, .6, 0)))
            for i in range(4): G.append(s.gumpal((q * .10, .160, .05 - i * .055), (q * rng.uniform(.180, .205), rng.uniform(.105, .145), .05 - i * .055 + rng.uniform(-.02, .02)), .028, .014, (0, 1, 0)))
        for i in range(8): a = 2 * math.pi * i / 8 + .3; G.append(s.gumpal((.02 * math.cos(a), .165, .02 * math.sin(a) - .01), (.095 * math.cos(a), .182 + rng.uniform(-.004, .012), .095 * math.sin(a) - .005), .030, .018))
        for i in range(8): x = -.12 + .24 * i / 7; G.append(s.gumpal((x * .8, .11, -.120), (x * 1.05, -.075 + rng.uniform(-.015, .015), -.160), .032, .018, (0, 0, -1)))
        G += [s.gumpal((.030, .170, .000), (.046, .262, .020), .021, .016, (1, 0, 0), 7), s.gumpal((.012, .172, .000), (-.050, .238, .030), .018, .022, (0, 1, 0), 7), s.gumpal((.050, .168, -.01), (.112, .222, .005), .017, .012, (0, 1, 0), 6)]
        gr = lambda x, z: -.085 + .100 * ss(-.11, -.03, z) + (.095) * ss(.02, .13, z); s.helai(G, lambda x, y, z: smax(kotak((0, .006, -.006), K + .014, .10)(x, y, z), (gr(x, z) - y) * .8, .014), luas=.12, k=.005, res=.0048)
    def cici(s):
        u = s.u; w, d, P, B = u['w'], u['d'], u['P'], u['B']; g = kain('kaus garis', motif=_garis, ukuran=.050, w=8, h=256, skala=6, kuat=.3); m = kain('denim', '#2d5580', 'denim_fabric', 5, .7, ragam=.6); bn = kain('benang', '#cf9a52'); s.blok('kaus', 'badan', (0, (P + B) / 2, 0), (w, (B - P) / 2 + .006, d), .055, g, res=.005)
        s.blok('pinggang', 'badan', (0, P + .030, 0), (w + .007, .060, d + .007), .036, m, res=.005); s.blok('ban', 'badan', (0, P + .078, 0), (w + .010, .013, d + .010), .010, m, res=.004)
        s.blok('dada', 'badan', (0, P + .155, d * .55), (w * .68, .078, d * .45 + .011), .018, m, res=.0045); s.blok('saku', 'badan', (0, P + .140, d + .011), (.046, .036, .005), .005, m, res=.0032)
        for y in (P + .171, P + .165): s.blok('jahitan', 'badan', (0, y, d + .0160), (.042, .0010, .0010), .0009, bn, res=.0009)
        for q in (1, -1):
            s.blok('tali', 'badan', (q * w * .56, B - .050, 0), (.018, .066, d + .010), .010, m, res=.0045); s.bola('kancing', 'badan', (q * w * .56, P + .208, d + .0135), (.0135, .0135, .005), bahan('kancing kuningan', '#b8793a', .3, spek=.7))
        s.lengan(g, g); s.kaki(m, .080, m, lebar=.98); s.alas('sepatu', kain('sepatu merah', '#bf2f2b', 'cotton_jersey', 6, .3), kulit_kerut('sol putih', '#f1ebe0'), .06); s.jilbab(kain('hijab merah muda', '#cf5f76', 'cotton_jersey', 5, .3), kain('ciput merah muda', '#963e4f'), .115)
    def ijah(s):
        """Baju menurut foto kebaya-depan dan kebaya-jarik: leher V, tertutup di dada, terbuka ke bawah dengan dua ujung runcing, tepi renda, jarik batik gelap.
        Rambut menurut foto: belah tengah, disisir ke belakang, sanggul rendah. Warna kebaya dari desain tokoh/nenek-ijah.png karena fotonya hitam putih."""
        u = s.u; w, d, P, B, K = u['w'], u['d'], u['P'], u['B'], np.array(u['K']); g = kain('kebaya', motif=lambda a, b: _bunga_warna(a, b, '#86a981'), ukuran=.15, tekstur='rough_linen', skala=4, kuat=.3)
        jr = kain('jarik', motif=_batik, ukuran=.21, tekstur='rough_linen', skala=4, kuat=.3); rd = kain('renda', '#e9e2cf', 'terry_cloth', 9, .9)
        s.blok('badan', 'badan', (0, (P + B) / 2, 0), (w, (B - P) / 2 + .012, d), .075, s.kl, res=.006); s.blok('kemben', 'badan', (0, (P + B) / 2 - .075, 0), (w + .003, (B - P) / 2 - .055, d + .003), .06, jr, res=.006)
        s.rok(jr, .11, .012, 7, .002); tutup, bawah = B - .125, P - .085
        def buka(x, y): return np.abs(x) - np.where(y > tutup, (y - tutup) * .60, (tutup - y) * .17) - .001     # < 0 = celah depan
        def luar(x, y, z):
            t = np.clip((B - y) / (B - bawah), 0, 1); return smax(kotak2(x, z, w + .010 + .020 * t, d + .012 + .020 * t, .085), np.maximum(y - B - .017 + .10 * np.maximum(0, np.abs(x) / w - .55) ** 2, bawah - .045 * np.exp(-(x / .060) ** 2) * (z > 0) - y), .014)
        c, h = (0, (B + bawah) / 2 - .01, 0), (w + .034, (B - bawah) / 2 + .05, d + .036); leher = lambda x, y, z: elips(x, z - .010, .078, .078) + (B - .03 - y) * 2 * (y < B - .03)
        s.bagian('kebaya', 'badan', lambda x, y, z: smax(smax(luar(x, y, z), -np.maximum(buka(x, y), -z), .004), -leher(x, y, z), .006), c, h, g, .0048)
        s.bagian('renda', 'badan', lambda x, y, z: smax(smax(luar(x, y, z) - .0035, np.maximum(np.maximum(np.abs(buka(x, y) - .010) - .010 - .002 * np.sin(y * 420), -z), y - B - .004), .003), -leher(x, y, z), .003), c, h, rd, .0036)
        s.bola('bros', 'badan', (0, tutup + .004, d + .020), (.010, .010, .006), bahan('emas', '#c9962e', .25, spek=.6)); s.lengan(g, g); hj = kulit_kerut('sandal cokelat', '#4b2b1d'); s.alas('sandal', hj, hj, .12)
        gr = lambda x, z: -.06 + .09 * ss(-.10, -.02, z) + (.100 - .062 * ss(.02, .152, np.abs(x))) * ss(.0, .13, z); G = [s.gumpal((q * .008, .152, .125 - i * .034), (q * .158, .050 - i * .014, .092 - i * .050), .015, .024, (0, 1, .3), 6) for q in (1, -1) for i in range(5)]
        s.helai(G, lambda x, y, z: smax(smin(kotak((0, .003, -.006), K + .009, .10)(x, y, z), ell(x, y, z, (0, -.012, -K[2] - .050), (.074, .064, .052)), .010), (np.where(z < -K[2] * .8, -.085, gr(x, z)) - y) * .8, .012) + .0012 * np.sin(np.arctan2(y - .02, np.abs(x) + .02) * 46) * (z > -K[2]), luas=.13)
        # keriput halus di pipi dan dahi
        kr = bahan('keriput', '#b9744a', .7); y0 = s.Hc
        for q in (1, -1): s.bagian('keriput', 'kepala', lambda x, y, z: np.minimum(kap(x, y, z, (q * .046, y0 - .040, s.zm), (q * .058, y0 - .066, s.zm), .0013, .0008), kap(x, y, z, (q * .090, y0 + .012, s.zm - .004), (q * .102, y0 + .018, s.zm - .009), .0012, .0008)), (q * .07, y0 - .025, s.zm), (.04, .055, .012), kr, .0012)
    # ---------- gerak ----------
    def kunci_rok(s):
        """Kunci bentuk kain bawah: tiap sisi bisa terdorong ke depan atau belakang oleh kaki, terpisah kiri dan kanan. Nilai 1 = 10 cm di tepi bawah."""
        o = max(s.p['rok'].children, key=lambda o: len(o.data.vertices)); V = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); x, y, z = V.T
        o.shape_key_add(name='Basis'); s.kain_rok = o; s.tepi = (-z.min(), -y.min(), y.max()); t = np.clip(z / z.min(), 0, 1) * (z < 0)
        for S, q in (('L', 1), ('R', -1)):
            for n, r in (('depan', -1), ('belakang', 1)):
                W = V.copy(); W[:, 1] += r * .1 * t * ss(-.07, .07, q * x) * ss(-.10, .04, r * y); k = o.shape_key_add(name=f'{n}.{S}'); k.slider_max = 5; k.data.foreach_set('co', W.ravel())
    def ikut_rok(s):
        """Kain mengikuti kaki. Panggil setiap kali paha atau lutut tokoh berkain digerakkan."""
        if 'rok' not in s.p: return
        if not hasattr(s, 'kain_rok'): s.kunci_rok()
        H, dp, bl = s.tepi; K = s.kain_rok.data.shape_keys.key_blocks
        for S in 'LR':
            a, k = -s.p['paha.' + S].rotation_euler.x, -s.p['lutut.' + S].rotation_euler.x; A = s.pos['paha.' + S][1] - s.pos['lutut.' + S][1]; D = B = 0.
            for y in (.05, .12, .20):     # titik di betis, tinggi saat berdiri
                b = s.pos['lutut.' + S][1] - y; z = A * math.sin(a) + b * math.sin(a + k); h = min(1, max(.3, (A * math.cos(a) + b * math.cos(a + k)) / H)); D = max(D, (z + .075) / h - dp); B = max(B, (.075 - z) / h - bl)
            K['depan.' + S].value = D / .1; K['belakang.' + S].value = B / .1
    def jalan(s, f, besar=1.):
        """Langkah: f fase (radian). Paha, lutut, kaki, dan lengan bergerak sendiri-sendiri."""
        if 'rok' in s.p: besar *= .62     # langkah pendek: sarung dan gamis menahan kaki
        for S, q in (('L', 0), ('R', math.pi)):
            a = math.sin(f + q); s.gerak('paha.' + S, 26 * a * besar); s.gerak('lutut.' + S, -max(0, math.cos(f + q)) * 42 * besar - 4 * besar); s.gerak('kaki.' + S, (10 * a) * besar); s.ayun(S, -24 * a * besar, 4, 12 * besar)
        s.ikut_rok()
        s.p['badan'].location.z = s.u['P'] + .012 * abs(math.cos(f)) * besar; s.gerak('badan', 0, 0, 4 * math.sin(f) * besar)
def _bunga_warna(u, v, dasar):
    c = _bunga(u, v); a, p = lin('#87506f'), lin('#f3dfc0'); m = np.clip(1 - np.linalg.norm(c - a, axis=-1) / np.linalg.norm(p - a), 0, 1)[..., None]; return c * .92 + (lin(dasar) - a * .92) * m
def _batik(u, v):
    """Dasar cokelat gelap dengan daun, burung, dan titik isen yang tersebar, seperti kain di foto kebaya-jarik."""
    c = np.zeros(u.shape + (3,)) + lin('#2c170d'); t = np.hypot((u * 14 + np.floor(v * 14) * .5) % 1 - .5, (v * 14) % 1 - .5); c = c + (lin('#7a4c26') - c) * (1 - ss(.12, .20, t))[..., None]
    for x0, y0, a, r, q in [(.24, .26, .5, .150, '#d9b98a'), (.20, .36, -.6, .090, '#c98f45'), (.74, .20, 2.4, .080, '#d9b98a'), (.72, .74, -.5, .160, '#d9b98a'), (.80, .64, 1.1, .095, '#c98f45'), (.24, .80, 1.9, .090, '#d9b98a'), (.50, .52, .1, .060, '#c98f45')]:
        x, y = (u - x0 + .5) % 1 - .5, (v - y0 + .5) % 1 - .5; p, k = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); k = k - 1.6 * p * p / r * .5
        e = np.hypot(p / r, k / (r * .34)); c = c + (lin(q) - c) * (1 - ss(.86, 1., e))[..., None]; c = c + (lin('#5a3018') - c) * ((1 - ss(.006, .011, np.abs(k))) * (e < .8))[..., None]
    return c
def buat(id): return Tokoh(id)
