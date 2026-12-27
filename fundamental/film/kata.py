"""Waktu tiap kata dari suara dialog: python kata.py <folder cerita> <part>. Membaca dialogN.json dan suara/*.mp3, menulis kataN.json.

Kata diambil dari naskah; waktunya dari faster-whisper. "dengar" di hasil = apa yang terdengar, untuk memeriksa ucapan.
"""
import json, sys, difflib, re, subprocess, numpy as np
from faster_whisper import WhisperModel
D, n = sys.argv[1:]; J = json.load(open(f'{D}/dialog{n}.json', encoding='utf-8')); m = WhisperModel('medium', device='cpu', compute_type='int8'); H = {}
buka = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
b = lambda s: re.sub(r'\W', '', s.lower())
for k, teks in J.items():
    s, info = m.transcribe(buka(f'{D}/suara/{k}.mp3'), language='id', word_timestamps=True, beam_size=5); W = [w for q in s for w in q.words]
    A, X = teks.split(), [None] * len(teks.split()); a, z = (W[0].start, W[-1].end) if W else (0, info.duration)
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [b(i) for i in A], [b(w.word) for w in W], False).get_opcodes():
        if t == 'equal':
            for i, j in zip(range(i1, i2), range(j1, j2)): X[i] = (W[j].start, W[j].end)
    i = 0
    while i < len(A):     # kata yang tidak cocok: bagi rata di antara tetangganya
        if X[i]: i += 1; continue
        j = i
        while j < len(A) and not X[j]: j += 1
        p, q = X[i - 1][1] if i else a, X[j][0] if j < len(A) else z; q = max(q, p + .08 * (j - i)); T = sum(len(c) for c in A[i:j]); u = p
        for c in range(i, j): v = u + (q - p) * len(A[c]) / T; X[c] = (u, v); u = v
        i = j
    H[k] = dict(panjang=round(info.duration, 3), dengar=' '.join(w.word.strip() for w in W), kata=[[c, round(x[0], 3), round(x[1], 3)] for c, x in zip(A, X)]); print(k, '|', teks, '|', H[k]['dengar'])
json.dump(H, open(f'{D}/kata{n}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
