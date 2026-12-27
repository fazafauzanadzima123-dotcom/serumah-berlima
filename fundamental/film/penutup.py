"""Penutup semua video: gambar jelas memudar pelan (buram dan agak gelap), musik berhenti, lalu ayat Al-Qur'an muncul: Arab, arti, surah.
python3 penutup.py masuk.mp4 keluar.mp4 49:6 [detik gambar terakhir yang ikut memudar, bawaan 1.5]
Ayat diambil dari ayat.json (teks dan terjemahan Kemenag). Jangan mengetik ayat dengan tangan. Butuh ffmpeg dengan libass dan internet untuk huruf."""
import json, os, re, subprocess, sys, tempfile, urllib.request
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

def jam(t): return f'{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}'

def teks(kunci, t0, akhir, berkas):
    arab, arti, surah = isi(kunci); arti = lipat(arti); ta, tb = 142, 62; tinggi = len(arab) * ta + 70 + len(arti) * tb + 60 + 44; y = 900 - tinggi / 2; out = []
    def tulis(gaya, s, y, m): out.append(f'Dialogue: 0,{jam(t0 + m)},{jam(akhir)},{gaya},,0,0,0,,{{\\an8\\pos(540,{y:.0f})\\fad(1100,0)}}{s}')
    for b in arab: tulis('Arab', b, y, PUDAR - .5); y += ta
    y += 70
    for b in arti: tulis('Arti', b, y, PUDAR + .7); y += tb
    tulis('Surah', surah, y + 60, PUDAR + 1.5)
    g = lambda n, f, s, w: f'Style: {n},{f},{s},{w},{w},&H00101018,&H80000000,0,0,0,0,100,100,0,0,1,1.2,2,8,60,60,0,1\n'
    open(berkas, 'w', encoding='utf-8').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'
        + g('Arab', 'Scheherazade New', 118, '&H00F4FBFF') + g('Arti', 'PT Serif', 50, '&H00F0F6FA') + g('Surah', 'PT Serif', 38, '&H008FD0F0') + '\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n' + '\n'.join(out) + '\n')

def lama_baca(kunci): return PUDAR + 1.5 + max(6., len(isi(kunci)[1].split()) * .42)

def buat(masuk, keluar, kunci, ikut=1.5):
    os.makedirs(HURUF, exist_ok=True)
    for u in ('scheherazadenew/ScheherazadeNew-Regular.ttf', 'ptserif/PT_Serif-Web-Regular.ttf'):
        p = os.path.join(HURUF, os.path.basename(u))
        if not os.path.exists(p): urllib.request.urlretrieve(G + u, p)
    q = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration:format=duration', '-of', 'json', masuk])); d = float(next(s for s in q['streams'] if s['codec_type'] == 'video').get('duration') or q['format']['duration']); suara = any(s['codec_type'] == 'audio' for s in q['streams'])
    t0 = max(0, d - ikut); akhir = t0 + lama_baca(kunci) + 1.2
    with tempfile.TemporaryDirectory() as K:
        teks(kunci, t0, akhir, os.path.join(K, 'ayat.ass')); os.symlink(HURUF, os.path.join(K, 'huruf'))
        v = (f"[0:v]scale=1080:1920,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration={akhir - d + 1:.2f},trim=0:{akhir:.2f},split[a][b];"
             f"[b]trim=start={t0:.2f},scale=540:960,gblur=sigma=13,scale=1080:1920,eq=brightness=-.13:saturation=.8:contrast=.72,format=yuva420p,fade=t=in:st={t0:.2f}:d={PUDAR}:alpha=1[k];"
             f"[a][k]overlay=eof_action=pass,subtitles=ayat.ass:fontsdir=huruf,fade=t=out:st={akhir - 1.1:.2f}:d=1.1[v];")
        # suasana malam yang sangat pelan: angin lembut dan jangkrik jauh
        s = (f"anoisesrc=color=brown:amplitude=.5:sample_rate=44100:duration={akhir:.2f}:seed=5,lowpass=f=420,volume=.05[n];aevalsrc='.006*sin(2*PI*4150*t)*pow(max(0,sin(2*PI*14*t)),2)*gt(sin(2*PI*.62*t),.2)':s=44100:d={akhir:.2f}[j];"
             f"[n][j]amix=2:normalize=0,afade=t=in:st={t0:.2f}:d=2,afade=t=out:st={akhir - 1.4:.2f}:d=1.4,aformat=channel_layouts=stereo[w];")
        s += f"[0:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st={t0:.2f}:d={ikut:.2f},apad,atrim=0:{akhir:.2f}[m];[m][w]amix=2:normalize=0[s]" if suara else '[w]anull[s]'
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', os.path.abspath(masuk), '-filter_complex', v + s, '-map', '[v]', '-map', '[s]', '-t', f'{akhir:.2f}', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', os.path.abspath(keluar)], cwd=K)
    print('PENUTUP', kunci, 'mulai', round(t0, 2), 'selesai', round(akhir, 2))

if __name__ == '__main__': buat(*sys.argv[1:4], *map(float, sys.argv[4:5]))
