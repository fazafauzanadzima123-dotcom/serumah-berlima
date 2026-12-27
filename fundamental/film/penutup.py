"""Penutup semua video: gambar jelas memudar pelan (buram dan agak gelap), musik berhenti, lalu ayat Al-Qur'an muncul: Arab, arti, surah.
python3 penutup.py masuk.mp4 keluar.mp4 49:6 [detik gambar terakhir yang ikut memudar, bawaan 1.5]
Ayat diambil dari ayat.json (teks dan terjemahan Kemenag). Jangan mengetik ayat dengan tangan. Butuh ffmpeg, internet untuk huruf, dan pip install pillow fonttools (Pillow dengan raqm supaya huruf Arab bersambung)."""
import json, os, re, subprocess, sys, tempfile, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features
SINI = os.path.dirname(os.path.abspath(__file__)); HURUF = os.path.join(SINI, 'aset', 'huruf'); G = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
PUDAR = 2.2  # detik dari jelas sampai buram

def dasar(s):
    """Huruf Arab tanpa harakat dan tanda, untuk membandingkan dua cara penulisan mushaf."""
    return re.sub('[اأإآءؤئويـ]', '', ''.join(c for c in s.replace('ى', 'ي').replace('ٱ', 'ا') if 'ء' <= c <= 'ي'))

def periksa(kunci, a):
    u = f'https://api.quran.com/api/v4/verses/by_key/{kunci}?fields=text_imlaei'
    q = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40))['verse']['text_imlaei']
    assert dasar(a['arab']) == dasar(q), f'Teks Arab {kunci} berbeda dari quran.com'

def isi(kunci):
    a = json.load(open(os.path.join(SINI, 'ayat.json'), encoding='utf-8'))[kunci]; periksa(kunci, a); kata, p = a['arab'].split(), a.get('potongan')
    if p:
        assert p['arti'] in a['arti'], 'Potongan arti tidak sama dengan terjemahan lengkap'
        i, j = p['kata']; arti = ('' if a['arti'].startswith(p['arti']) else '… ') + p['arti'] + ('' if a['arti'].endswith(p['arti']) else ' …'); w = kata[i:j]; n = p['baris']; assert sum(n) == len(w)
        w[0], w[-1] = ('… ' if i else '') + w[0], w[-1] + (' …' if j < len(kata) else '')
    else:
        assert len(kata) <= 22, 'Ayat panjang: tentukan potongan yang utuh maknanya di ayat.json'; arti, w, n = a['arti'], kata, [4] * (len(kata) // 4) + [len(kata) % 4] * (len(kata) % 4 > 0)
    baris = [' '.join(w[sum(n[:k]):sum(n[:k + 1])]) for k in range(len(n))]; s, no = kunci.split(':')
    return baris, arti, f"QS. {a['surah']} [{s}]: {no}" + (' (potongan ayat)' if p else '')

def lipat(t, n=34):
    L = ['']
    for k in t.split():
        if len(L[-1]) + len(k) >= n: L.append('')
        L[-1] = (L[-1] + ' ' + k).strip()
    return L

def huruf(nama, ukuran, isi):
    """Huruf dari satu berkas pasti, tanpa huruf pengganti: berhenti bila ada tanda yang tidak dimiliki."""
    from fontTools.ttLib import TTFont
    p = os.path.join(HURUF, nama); punya = TTFont(p).getBestCmap(); hilang = {hex(ord(c)) for c in isi if ord(c) not in punya}
    assert not hilang, f'{nama} tidak punya {hilang}'
    return ImageFont.truetype(p, ukuran, layout_engine=ImageFont.Layout.RAQM)

def teks(kunci, K):
    """Tiga gambar tembus: 0 Arab, 1 arti, 2 surah. Tiap gambar muncul bergantian."""
    assert features.check('raqm'), 'Pillow tanpa raqm: huruf Arab tidak akan bersambung'
    arab, arti, surah = isi(kunci); arti = lipat(arti); ta, tb = 172, 70; y = 880 - (len(arab) * ta + 60 + len(arti) * tb + 100) / 2; n = 0
    A = huruf('ScheherazadeNew-Regular.ttf', 104, ''.join(arab)); I, Q = (huruf('PT_Serif-Web-Regular.ttf', u, ''.join(arti) + surah) for u in (50, 38))
    for baris, f, tinggi, warna, o in ((arab, A, ta, '#fffaf0', dict(direction='rtl', language='ar')), (arti, I, tb, '#faf6ee', {}), ([surah], Q, 44, '#f2d08a', {})):
        g = Image.new('RGBA', (1080, 1920)); b = Image.new('RGBA', g.size); d, e = ImageDraw.Draw(g), ImageDraw.Draw(b); y += (0, 60, 56)[n]
        for t in baris:
            assert d.textlength(t, font=f, **o) <= 960, 'Baris terlalu lebar: ' + t
            for q, w in ((e, (0, 0, 0, 200)), (d, warna)): q.text((540, y + tinggi / 2), t, font=f, fill=w, anchor='mm', **o)
            y += tinggi
        Image.alpha_composite(b.filter(ImageFilter.GaussianBlur(7)), g).save(os.path.join(K, f'{n}.png')); n += 1

def lama_baca(kunci): return PUDAR + 1.5 + max(6., len(isi(kunci)[1].split()) * .42)

def buat(masuk, keluar, kunci, ikut=1.5):
    os.makedirs(HURUF, exist_ok=True)
    for u in ('scheherazadenew/ScheherazadeNew-Regular.ttf', 'ptserif/PT_Serif-Web-Regular.ttf'):
        p = os.path.join(HURUF, os.path.basename(u))
        if not os.path.exists(p): urllib.request.urlretrieve(G + u, p)
    q = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration:format=duration', '-of', 'json', masuk])); d = float(next(s for s in q['streams'] if s['codec_type'] == 'video').get('duration') or q['format']['duration']); suara = any(s['codec_type'] == 'audio' for s in q['streams'])
    t0 = max(0, d - ikut); akhir = t0 + lama_baca(kunci) + 1.2
    with tempfile.TemporaryDirectory() as K:
        teks(kunci, K)
        v = (f"[0:v]scale=1080:1920,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration={akhir - d + 1:.2f},trim=0:{akhir:.2f},split[a][b];"
             f"[b]trim=start={t0:.2f},scale=540:960,gblur=sigma=13,scale=1080:1920,eq=brightness=-.24:saturation=.65:contrast=.55,format=yuva420p,fade=t=in:st={t0:.2f}:d={PUDAR}:alpha=1[k];"
             f"[a][k]overlay=eof_action=pass[u0];"
             + ''.join(f"[{i + 1}:v]format=rgba,fade=t=in:st={t0 + PUDAR + m:.2f}:d=1.1:alpha=1[t{i}];[u{i}][t{i}]overlay[u{i + 1}];" for i, m in enumerate((-.5, .7, 1.5))) +
             f"[u3]fade=t=out:st={akhir - 1.1:.2f}:d=1.1[v];")
        # suasana malam yang sangat pelan: angin lembut dan jangkrik jauh
        s = (f"anoisesrc=color=brown:amplitude=.5:sample_rate=44100:duration={akhir:.2f}:seed=5,lowpass=f=420,volume=.05[n];aevalsrc='.006*sin(2*PI*4150*t)*pow(max(0,sin(2*PI*14*t)),2)*gt(sin(2*PI*.62*t),.2)':s=44100:d={akhir:.2f}[j];"
             f"[n][j]amix=2:normalize=0,afade=t=in:st={t0:.2f}:d=2,afade=t=out:st={akhir - 1.4:.2f}:d=1.4,aformat=channel_layouts=stereo[w];")
        s += f"[0:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st={t0:.2f}:d={ikut:.2f},apad,atrim=0:{akhir:.2f}[m];[m][w]amix=2:normalize=0[s]" if suara else '[w]anull[s]'
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', os.path.abspath(masuk), *[x for i in range(3) for x in ('-loop', '1', '-framerate', '24', '-t', f'{akhir:.2f}', '-i', f'{i}.png')], '-filter_complex', v + s, '-map', '[v]', '-map', '[s]', '-t', f'{akhir:.2f}', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', os.path.abspath(keluar)], cwd=K)
    print('PENUTUP', kunci, 'mulai', round(t0, 2), 'selesai', round(akhir, 2))

if __name__ == '__main__': buat(*sys.argv[1:4], *map(float, sys.argv[4:5]))
