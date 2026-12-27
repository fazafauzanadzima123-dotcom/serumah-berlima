"""Waktu Part 1 (detik), dipakai gambar (part1.py) dan suara (suara1.py)."""
import json, os
SINI = os.path.dirname(os.path.abspath(__file__)); FPS = 24
UCAP = {'01-bimo': 4.6, '02-darto': 11.2, '03-bimo': 20.4, '04-darto': 24.6, '05-yati': 40.6, '06-darto': 43.5, '07-bimo': 45.0, '08-cici': 45.12, '09-rini': 47.9, '10-darto': 49.6, '11-yati': 66.2, '12-darto': 70.0, '13-rini': 80.6, '14-cici': 89.0, '15-bimo': 104.6, '16-darto': 117.0}
ADEGAN = {'teras': (0., 37.5), 'makan': (37.5, 58.5), 'hajatan': (58.5, 92.5), 'malam': (92.5, 128.)}
SELESAI = 128.
KATA = json.load(open(os.path.join(SINI, 'kata1.json'), encoding='utf-8'))
