# Jebakan yang pernah terjadi (baca sebelum mulai)

## Cerita & naskah
- Naskah terlalu panjang: target 60 dtk ≈ 130–150 kata; 90 dtk adalah batas keras. Hitung sebelum membuat suara.
- Horor terasa datar bila narasi cepat dan musik nonstop. Perbaikan yang berhasil (Sang Skeptis revisi 2): jeda
  1–2 dtk di kalimat seram, musik baru masuk di tengah, gerbang hening sebelum momen puncak, bisikan kering.
- Logo yang muncul tepat saat klimaks merusak ketegangan → pindahkan ke momen tenang/akhir.
- "Narator" yang tidak pernah melihat hantu: jangan menulis kalimat yang seolah narator melihatnya.
- Untuk sejarah: tulis fakta saja di narasi, tampilkan peringatan dramatisasi di awal.

## Suara
- TTS tidak bisa bernyanyi dengan andal (terlalu panjang, menambah kata, salah ucap). Lagu/syair: tampilkan sebagai
  tulisan + senandung buatan kode, atau minta pengguna merekam sendiri.
- Kata daerah/asing bisa salah ucap ("Idarudup" → "Arsyad"). Selalu minta pengguna mendengarkan dulu.
- Suara tokoh lain (bisikan tokoh laki-laki) sebaiknya suara berbeda dari narator, supaya tidak membingungkan.

## Render
- Halaman harus deterministik: semua gerak dihitung dari waktu t; jangan pakai Math.random tanpa benih atau jam.
- Tunggu huruf termuat sebelum frame pertama (render.py sudah menunggu document.fonts).
- Render panjang: pakai potongan 10 dtk + `--semua --batas-waktu`; file sementara ber-awalan `tmp-` agar potongan
  yang terputus tidak dianggap jadi.
- Bila browser gagal jalan di lingkungan ini: storyboard dan audio tetap dikirim; render di komputer pengguna/GitHub.
- File > 50 MB sulit dikirim lewat WhatsApp → buat versi `-wa` 720×1280.
