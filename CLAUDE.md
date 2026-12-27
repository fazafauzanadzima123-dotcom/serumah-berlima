# Serumah Berlima

Kanal YouTube animasi 3D keluarga. Balas pengguna dalam bahasa Indonesia.

## Alat

Semua model, animasi, dan render 3D dibuat di **Blender 5.3** lewat skrip Python (`bpy`), dijalankan tanpa jendela di server:

    blender -b --factory-startup --gpu-backend vulkan -P skrip.py -- argumen

Jangan membuat model atau animasi baru dengan Three.js. Kode Three.js di `fundamental/sumber-3d` hanya sumber lama. Bentuknya boleh dipindahkan ke Blender lewat GLB.

Pendukung yang dipakai bila cocok:

- **ElevenLabs**: suara dialog. Voice ID tiap tokoh ada di `fundamental/suara/suara.json`; jangan diganti. Minta izin sebelum memakai kredit di luar batas yang sudah disetujui.
- **ffmpeg**: nada suara, campuran audio, teks dialog, dan video akhir.
- **faster-whisper** (Python): waktu tiap kata, untuk teks dialog dan gerak mulut.
- **Python + numpy**: musik dan efek suara buatan sendiri, bebas hak cipta.

Kalau ada teknologi lain yang lebih baik untuk suatu tahap, uji dulu di server, lalu usulkan ke pengguna. Kalau alat yang dipakai berbeda dari rencana, beri tahu pengguna sebelum mengerjakan.

## Gaya video (keputusan pengguna, 28 Desember 2026)

Part 1 versi balok halus dinilai jelek dan diganti.

- Tokoh berbadan kotak khas Roblox, tetapi baju, rambut, hijab, dan wajah desain sendiri. Jangan memakai aset, nama, atau logo Roblox.
- Tempat, bahan, dan cahaya realistis seperti film.
- Tempo santai, bercerita lewat dialog dengan suara di `suara.json`.
- Tiap cerita terdiri dari 3 part, masing-masing 2-3 menit (keputusan pengguna, 28 Desember 2026; menggantikan satu video utuh).
- Cerita berwarna, lucu, dan menyentuh, tetapi tidak kekanak-kanakan.
- Penutup wajib di akhir cerita, yaitu akhir Part 3 (keputusan pengguna, 28 Desember 2026): gambar terakhir yang jelas memudar pelan, musik berhenti dan tersisa suasana lembut, lalu muncul ayat Al-Qur'an yang sesuai hikmah cerita: tulisan Arab, arti terjemahan Kemenag, nama surah dan nomor ayat. Buat dengan `python3 fundamental/film/penutup.py masuk.mp4 keluar.mp4 49:6` di server. Teks ayat hanya dari `fundamental/film/ayat.json`, jangan diketik tangan. Potongan ayat harus utuh maknanya. Selalu lihat hasil gambarnya: huruf Arab harus bersambung dan harakatnya lengkap. Jangan memakai suara AI untuk membaca ayat Arab. Uji: `gh workflow run penutup.yml -f ayat=49:6`.
- Acuan utama: `artemnovitckii/claude-animation-skills` (MIT), bagian `skills/roblox`: bentuk badan, wajah, pose, dan perlengkapan tokoh. Kodenya Three.js, jadi bentuk dan posenya dipindahkan ke Blender. Tidak berisi aset Roblox.
- `EL4CTEO/blender-skills` (MIT): bahan, cahaya realistis, dan pemeriksaan render di Blender 5.3.
- Pelengkap: `CocajolaOffical/town-story-engine` (MIT) untuk cara kamera, gerak jalan, dan efek suara. Aset Roblox di dalamnya tidak dipakai.

## Server cloud

Render dan kode dikerjakan di server, bukan di laptop pengguna. Folder `C:\no name` di laptop berisi video jadi (`video/`), file ini, dan salinan `fundamental/` yang ingin disimpan pengguna: jangan dihapus. Versi utama tetap yang di repo.

- Repo publik GitHub `serumah-berlima` (dibuka atas keputusan pengguna; jangan menaruh rahasia atau data pribadi) menyimpan semua kode, tokoh, rumah, dan suara. Ubah kode di klon sementara, lalu push.
- Render: `gh workflow run render.yml -f part=1`. Pilihan: `sampel`, `lebar`, `tinggi`, `pembagian` (daftar mesin paralel), `cadangan` (tag rilis berisi `frame.tar` dengan frame yang sudah jadi).
- Ambil hasil: `gh run download <id> -n video`. Periksa videonya, lalu salin ke `C:\no name\video`.
- Mesin render EEVEE dengan `--gpu-backend vulkan` di prosesor server. Terukur 540x960, 8 sampel: sekitar 13 sampai 21 detik per frame per mesin.
- Repo publik: mesin standar GitHub Actions tidak dibatasi menitnya. Jangan memakai mesin besar karena berbayar.
- Uji beberapa gambar diam sebelum render panjang.
- Gambar uji: `gh workflow run uji.yml -f skrip=studio_tokoh.py -f 'daftar=["bimo"]' -f "argumen=640 960 40 foto,wajah,urai"`. Mesin gambarnya Cycles dengan prosesor.

## Folder (di repo)

- `fundamental/film/`: model untuk video yang realistis. Pakai ini, bukan model lama di `fundamental/blender/`.
  - `keluarga.py`: enam tokoh kotak menurut foto asli (`buat(id)`). Mata, alis, lengan, siku, telapak, jari, jempol, paha, lutut, dan kaki terpisah dengan poros sendiri.
  - `benda.py`: kipas, kompor, gayung, keran, bak mandi, jam, wajan, pintu. Tiap bagian yang bergerak adalah objek sendiri pada poros aslinya.
  - `foto/`: foto acuan benda dari Wikimedia Commons; lisensi dan pembuatnya di `sumber.json`.
  - `ambil.py`: mengunduh aset CC0 Poly Haven ke `aset/` (tidak disimpan di repo).
  - `studio_benda.py`, `studio_tokoh.py`: foto studio untuk dibandingkan dengan foto asli.
- Model baru: cari foto aslinya dulu, buat sesuai foto, pisahkan semua bagian yang bergerak, lalu bandingkan hasil render dengan fotonya.
- `fundamental/`: foto acuan dan file kerja. Jangan menaruh dokumen aturan atau rencana di sini.
- `fundamental/tokoh/`: gambar tiap tokoh gaya balok halus (27 Desember 2026), akan diganti ke gaya kotak Roblox. Desain sendiri: jangan memakai nama, logo, atau aset Roblox.
- `fundamental/rumah/rumah-3d.glb`: rumah 3D untuk semua adegan rumah.
- `fundamental/kacamata-ayah/naskah.md`: naskah "Kacamata Ayah Ketinggalan", 3 part, topik pilihan pengguna. Cerita di `video-01` tidak dilanjutkan.
- `fundamental/video-01/naskah.md`: naskah lama, tidak dilanjutkan.
- `fundamental/blender/balok.py`: pembuat lima anggota keluarga gaya balok (badan, rambut, ekspresi, bentuk mulut, poros gerak). Ubah tokoh di sini, bukan di file `.blend`.
- `fundamental/blender/panggung.py`: panggung rumah, kamera, lampu, dan gerak tokoh (`Panggung`, `Pemain`).
- `fundamental/video-01/partN.py`, `partN.json`, `suaraN.py`: animasi, waktu, serta suara dan teks tiap part.
- `fundamental/blender/warga.py`: dua belas warga kampung gaya balok beserta barang bawaannya. `buat(id)` membuat tokoh mana pun.
- `fundamental/blender/studio_balok.py`: foto studio (mode `tegak`, `pose`, `ekspresi`, `dekat`, `putar`, `warga`, `potret`).
- `fundamental/blender/tokoh.py`: fungsi bentuk, bahan, dan motif yang dipakai `balok.py`. Kelas `Tokoh` di dalamnya adalah gaya lama; jangan dipakai.
- `fundamental/tokoh-3d/keluarga-balok.blend`: hasil jadi keluarga, dibuat ulang oleh `studio_balok.py` mode `pose`.
