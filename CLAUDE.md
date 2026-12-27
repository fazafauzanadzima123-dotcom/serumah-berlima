# Serumah Berlima

Kanal YouTube animasi 3D keluarga. Balas pengguna dalam bahasa Indonesia.

## Alat

Semua model, animasi, dan render 3D dibuat di **Blender 5.3** lewat skrip Python (`bpy`), dijalankan tanpa jendela:

    "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P skrip.py -- argumen

Jangan membuat model atau animasi baru dengan Three.js. Kode Three.js di `fundamental/sumber-3d` hanya sumber lama. Bentuknya boleh dipindahkan ke Blender lewat GLB.

Pendukung yang dipakai bila cocok:

- **ElevenLabs**: suara dialog. Voice ID tiap tokoh ada di `fundamental/suara/suara.json`; jangan diganti. Minta izin sebelum memakai kredit di luar batas yang sudah disetujui.
- **ffmpeg**: nada suara, campuran audio, teks dialog, dan video akhir.
- **faster-whisper** (Python): waktu tiap kata, untuk teks dialog dan gerak mulut.
- **Python + numpy**: musik dan efek suara buatan sendiri, bebas hak cipta.

Kalau ada teknologi lain yang lebih baik untuk suatu tahap, uji dulu di laptop ini, lalu usulkan ke pengguna. Kalau alat yang dipakai berbeda dari rencana, beri tahu pengguna sebelum mengerjakan.

## Batas laptop

Intel N100, RAM 7,7 GB, GPU Intel UHD, tanpa kartu grafis terpisah.

- Pakai mesin render **EEVEE**.
- Terukur pada adegan rumah lengkap, 720x1280: 16 sampel 6,4 detik per frame, 32 sampel 14,4 detik. Frame pertama sekitar 50 detik.
- Jalankan satu render saja dalam satu waktu. Render ke urutan PNG supaya bisa dilanjutkan kalau terputus, baru gabungkan dengan ffmpeg.
- Uji satu gambar diam dan potongan pendek sebelum render panjang.

## Folder

- `fundamental/`: foto acuan dan file kerja. Jangan menaruh dokumen aturan atau rencana di sini.
- `fundamental/tokoh/`: gambar tiap tokoh gaya **balok halus**, tampilan tetap kanal sejak 27 Desember 2026. Desain sendiri: jangan memakai nama, logo, atau aset Roblox.
- `fundamental/rumah/rumah-3d.glb`: rumah 3D untuk semua adegan rumah.
- `fundamental/video-01/naskah.md`: naskah video pertama, sudah disetujui.
- `fundamental/blender/balok.py`: pembuat lima anggota keluarga gaya balok (badan, rambut, ekspresi, bentuk mulut, poros gerak). Ubah tokoh di sini, bukan di file `.blend`.
- `fundamental/blender/warga.py`: dua belas warga kampung gaya balok beserta barang bawaannya. `buat(id)` membuat tokoh mana pun.
- `fundamental/blender/studio_balok.py`: foto studio (mode `tegak`, `pose`, `ekspresi`, `dekat`, `putar`, `warga`, `potret`).
- `fundamental/blender/tokoh.py`: fungsi bentuk, bahan, dan motif yang dipakai `balok.py`. Kelas `Tokoh` di dalamnya adalah gaya lama; jangan dipakai.
- `fundamental/tokoh-3d/keluarga-balok.blend`: hasil jadi keluarga, dibuat ulang oleh `studio_balok.py` mode `pose`.
