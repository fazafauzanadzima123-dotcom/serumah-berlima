"""Waktu Part 2 (detik), dipakai gambar (part2.py) dan suara (suara2.py)."""
import json, os
SINI = os.path.dirname(os.path.abspath(__file__)); FPS = 24
UCAP = {'21-bimo': 5.0, '22-yati': 11.0, '23-bimo': 19.2, '24-yati': 22.0, '25-bimo': 34.8, '26-darto': 41.6, '27-bimo': 43.9, '28-darto': 45.9, '29-darto': 53.4, '30-cici': 72.2, '31-darto': 75.2, '32-darto': 82.2, '33-bimo': 84.3, '34-bimo': 101.0, '35-darto': 103.2, '36-bimo': 107.0, '37-darto': 112.8, '38-bimo': 117.6, '39-darto': 119.6}
ADEGAN = {'subuh': (0., 30.), 'bengkel': (30., 60.), 'kampung': (60., 90.), 'jahit': (90., 128.)}
SELESAI = 128.
BOBOT = {'subuh': 1.7}     # lama render per gambar dibanding adegan lain
KATA = json.load(open(os.path.join(SINI, 'kata2.json'), encoding='utf-8'))
# "Di... la... rang... ken... cing.": tiap suku diukur dari suaranya
KATA['31-darto']['kata'] = [['Di...', .06, .74], ['la...', 1.00, 1.67], ['rang...', 1.88, 2.56], ['ken...', 2.87, 3.20], ['cing.', 3.43, 3.70]]
