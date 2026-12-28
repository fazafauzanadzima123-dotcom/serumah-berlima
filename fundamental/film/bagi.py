"""Pembagian render: python3 bagi.py <cerita> <part> <mesin> <langkah> -> daftar "adegan;awal:akhir:langkah". Tiap mesin memegang potongan berurutan dari satu adegan."""
import sys, json, importlib
c, p, m, l = sys.argv[1:]; sys.path.insert(0, c); W = importlib.import_module('waktu' + p); m, l = int(m), int(l); F = {n: (round(a * W.FPS), round(z * W.FPS)) for n, (a, z) in W.ADEGAN.items()}; B = getattr(W, 'BOBOT', {}); S = sum((z - a) * B.get(n, 1) for n, (a, z) in F.items()); D = []
for n, (a, z) in F.items():
    k = max(1, round(m * (z - a) * B.get(n, 1) / S)); b = [a + round((z - a) * i / k / l) * l for i in range(k)] + [z]; D += [f'{n};{x}:{y}:{l}' for x, y in zip(b, b[1:])]
print(json.dumps(D))
