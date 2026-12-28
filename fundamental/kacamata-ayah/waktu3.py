"""Waktu Part 3 (detik), dipakai gambar (part3.py) dan suara (suara3.py). Ayat ditambahkan setelahnya oleh film/penutup.py."""
import json, os
SINI = os.path.dirname(os.path.abspath(__file__)); FPS = 24
UCAP = {'40-darto': 8.6, '41-darto': 21.0, '42-darto': 30.4, '43-darto': 49.6, '44-rini': 52.5, '45-darto': 55.4, '46-rini': 57.9, '47-darto': 65.2, '48-rini': 69.6, '49-darto': 84.5, '50-cici': 92.8, '51-rini': 100.4, '52-darto': 106.8}
ADEGAN = {'teras': (0., 79.), 'kasur': (79., 119.)}
SELESAI = 119.
AYAT = '17:24'     # penutup setelah gambar terakhir
KATA = json.load(open(os.path.join(SINI, 'kata3.json'), encoding='utf-8'))
def eja(k, s): KATA[k] = {**KATA.get(k, {}), 'kata': [[w, a, z] for w, a, z in s]}
# kalimat yang dieja pelan: batas kata dari pembuat suaranya, lebih tepat daripada hasil pendengaran
eja('40-darto', [('Un...', .16, .80), ('tuk...', 1.08, 1.90), ('A...', 2.32, 2.90), ('yah.', 3.20, 3.75)])
eja('41-darto', [('A...', .16, .85), ('ku', 1.16, 1.30), ('tahu...', 1.36, 2.40), ('Ayah...', 2.80, 3.45), ('nggak', 3.56, 3.80), ('bisa...', 3.84, 4.60), ('baca.', 4.90, 5.45)])
eja('42-darto', [('Nggak...', .16, .70), ('apa-apa.', .88, 1.75), ('Nanti...', 2.16, 2.80), ('aku...', 3.12, 3.65), ('yang', 3.84, 3.95), ('bacain.', 4.00, 4.65)])
eja('47-darto', [('Kenapa', .99, 1.29), ('nggak', 1.32, 1.55), ('bilang?', 1.60, 2.30)])
eja('49-darto', [('Kan...', .16, .85), ('cil...', 1.20, 1.95), ('mencuri...', 2.40, 3.50), ('timun.', 3.84, 4.50), ('Selesai.', 5.04, 5.75)])
# tiga kalimat terakhir belum bersuara (kredit ElevenLabs habis, 28 Desember 2026): waktu perkiraan sampai kata.py mengukur suaranya
for k, s in {'50-cici': [('Kok', .05, .30), ('ceritanya', .32, .90), ('jelek?', .95, 1.45)], '51-rini': [('Versi', .05, .45), ('Ayah', .50, .85), ('saja.', .90, 1.40)],
             '52-darto': [('Dulu,', .05, .60), ('ada', .95, 1.15), ('satu', 1.18, 1.50), ('keluarga.', 1.55, 2.25), ('Rumahnya', 2.70, 3.25), ('kecil.', 3.30, 3.85), ('Isinya', 4.40, 4.90), ('lima...', 4.95, 5.80)]}.items():
    if k not in KATA: eja(k, s)
