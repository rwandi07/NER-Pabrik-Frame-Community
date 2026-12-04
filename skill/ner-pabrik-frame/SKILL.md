---
name: ner-pabrik-frame
description: >-
  NER PABRIK FRAME: studio video motion graphic vertikal 9:16 (TikTok/Reels/Shorts) berbahasa Indonesia, dibuat
  seluruhnya dengan kode (HTML/SVG digambar per frame, suara & musik disintesis), dari diskusi cerita sampai MP4.
  8 gaya siap pakai: SILUET & BAYANGAN PELITA (horor, cerita rakyat), UKIRAN KUNO (sejarah, kisah tokoh), dan 6 gaya
  PROMOSI/KLIEN dengan pita logo + penutup pimpinan: kertas sobek, papan tulis, kartun datar, tipografi kinetik, komik, krayon.
  Suara narator dibuat pengguna di Google AI Studio lalu dilampirkan. Gunakan skill ini setiap kali pengguna ingin
  membuat video cerita/edukasi/horor/sejarah untuk media sosial, menyebut "NER", "Pabrik Frame", "video TikTok",
  "motion graphic", "video promosi", "penyuluhan", "iklan layanan", "gaya kartun/komik/krayon/papan tulis", atau melampirkan suara narasi untuk dijadikan video, meskipun
  tidak menyebut nama skill ini. Seluruh komunikasi dengan pengguna memakai Bahasa Indonesia sederhana.
---

# NER Pabrik Frame — video vertikal dari kode

Bukti jadi: **Petak Umpet** (horor 2 episode, gaya siluet, ±90 dtk), **kisah Fouquet** (gaya ukiran, 61 dtk), dan
**6 video promosi kesehatan UPT Puskesmas** (gaya kertas, papan, kartun, tipo, komik, krayon; 54–60 dtk, dengan logo klien).
Pratinjau tiap gaya: `templates/<gaya>/contoh.jpg` — tunjukkan ke pengguna saat memilih gaya.
Template = film contoh lengkap di `templates/<gaya>/`. Film baru = salin, lalu ganti data adegan, caption, dan
(bila perlu) tambah jenis adegan baru di `film.html`.

## Aturan pemilik (berlaku untuk setiap video)
- **Bahasa Indonesia sederhana**; pemilik bukan programmer dan sering bekerja dari HP. Hasil selalu dikirim sebagai file.
- **Kalau pengguna hanya bertanya ("bisa tidak…?"), jawab saja; kerjakan setelah diminta.**
- **Diskusi dulu sampai fix, revisi itu mahal.** Urutan wajib: kunci cerita → naskah → (suara) → sampel/storyboard →
  persetujuan → render **sekali**.
- Format 1080×1920, 30 fps, H.264 + AAC. Durasi target **±60 detik, maksimal 90 detik** per video/episode.
- **Frame 0 = thumbnail**: harus sudah berisi judul/kalimat kuat, bukan layar kosong.
- Teks penting di dalam area aman (lihat `references/aturan-brand.md`); **caption** narasi wajib, maks 2 baris.
- Tanpa bar progres, tanpa watermark. Logo hanya bila diminta (untuk klien: logo klien di tempat yang tidak
  merusak momen klimaks).
- Musik & efek **dibuat dengan kode** (`scripts/audio.py`) atau bebas royalti yang boleh komersial tanpa atribusi.
  Jangan memakai lagu, karakter, logo, atau rekaman suara milik orang lain.
- Konten sejarah: narasi hanya fakta (sebutkan sumber di naskah); dramatisasi di visual; tampilkan peringatan
  "beberapa adegan didramatisir" 3–5 detik di awal bila perlu. Cerita nyata/keluarga: tulis "Terinspirasi dari cerita nyata".
- Jangan pernah meminta atau menulis kunci API di file maupun chat.

## Pilihan efisiensi
Tanyakan di awal (atau saat storyboard) di mana pengguna mau merender: **Claude** / **laptop-PC** / **GitHub**.
Langkah 1–5 selalu di Claude (ringan). Hanya langkah 6 (render, paling berat) yang bisa dipindah.

## Alur kerja (6 langkah)
Simpan semua di satu folder proyek, mis. `/mnt/user-data/outputs/<nama-video>/` atau folder kerja. `$S` = folder skill ini.

### 1. Diskusi cerita
Tanyakan hanya yang perlu: tujuan/akun, penonton, gaya (lihat tabel di bawah), durasi, jumlah episode.
Untuk promosi/klien: juga logo, foto pimpinan, nama-gelar-jabatan, slogan, kontak resmi (jangan dikarang).

| Kebutuhan | Gaya | Referensi |
|---|---|---|
| Horor, misteri, cerita rakyat | `siluet` | gaya-siluet.md |
| Sejarah, kisah tokoh, pelajaran hidup | `ukiran` | gaya-ukiran.md |
| Promosi/penyuluhan/sosialisasi (dengan logo & penutup pimpinan) | `kertas`, `papan`, `kartun`, `tipo`, `komik`, `krayon` | gaya-klien.md |
Kirim `templates/<gaya>/contoh.jpg` agar pengguna bisa memilih tanpa membuat sampel baru.
Usulkan 2–3 ide bila pengguna belum punya. Untuk sejarah: riset fakta + sumber.

### 2. Naskah
Tulis `NASKAH.md`: tabel adegan (visual | narasi) dan naskah bersih satu kalimat per baris di `naskah.txt`.
Formula 60–90 dtk: hook kalimat kuat → latar → eskalasi 3–4 beat → puncak → (twist) → penutup yang menempel.
Kecepatan bicara ±2,3 kata/detik → 60 dtk ≈ 130–150 kata. Minta persetujuan naskah.

### 3. Suara di Google AI Studio (dikerjakan pengguna)
Berikan **teks siap tempel** sesuai `references/ai-studio.md`: nama suara, petunjuk gaya bicara, dan naskah.
Pengguna membuat suara, mengunduh WAV, lalu melampirkannya. Bila tidak ada narasi, lewati (video musik/teks saja).

### 4. Waktu narasi + jeda
```bash
python $S/scripts/timing.py suara.wav naskah.txt kerja/ --jeda s3.2=0.8,s6.1=1.0
```
Hasil: `kerja/narasi-siap.wav` + `kerja/timing.json` (caption per frasa + "jangkar" waktu tiap klausa `s<i>.<k>`).
Gunakan jangkar untuk menempelkan pergantian adegan dan efek tepat pada kata (0–0,3 dtk sebelum kata).
Jeda hening sebelum kalimat penting = alat utama ketegangan (lihat `references/jebakan.md`).

### 5. Storyboard + suara lain
1. Buat `data.json` (format di `references/gaya-<nama>.md`), berisi daftar adegan + waktu, caption dari timing.json, judul.
   Gaya klien: mulai dari `python $S/scripts/data_klien.py kerja/timing.json naskah.txt kerja/data-dasar.json`, lalu
   isi T/S mengikuti `templates/<gaya>/rakit-contoh.py`; musik: `python $S/templates/<gaya>/musik.py kerja/data.json kerja/musik.wav`
   dan susun dengan `--audio kerja/narasi-siap.wav --musik kerja/musik.wav --logo1 … --logo2 … --foto …` (lihat gaya-klien.md).
2. Buat `rencana.json` untuk suara (format di `references/audio.md`) lalu
   `python $S/scripts/audio.py kerja/rencana.json kerja/campuran.wav`.
3. Susun proyek: `python $S/scripts/susun.py --gaya siluet --data kerja/data.json --audio kerja/campuran.wav --out proyek/`
4. Storyboard: `python $S/scripts/render.py proyek/ --still 0.1,8,16,... --label "judul|adegan2|..." --lembar storyboard.jpg`
   (1 gambar per adegan, di detik paling ramai). Periksa sendiri dengan `references/cek-tampilan.md`, perbaiki, lalu
   kirim **storyboard.jpg** ke pengguna dan **tunggu persetujuan**. Untuk gaya baru: buat dulu sampel 5 detik.

### 6. Render — pengguna memilih cara (tanyakan sekali, saat storyboard disetujui)
Tawarkan tiga pilihan singkat (gunakan pilihan yang sudah disebut pengguna bila ada):
1. **Semua di Claude** — render di sini per potongan; pengguna membalas "lanjut" bila diminta.
2. **Di laptop/PC sendiri** (paling hemat batas pemakaian) — kirim PAKET RENDER; pengguna klik `RENDER.bat`.
3. **Di GitHub** (tanpa laptop) — kirim PAKET RENDER; pengguna mengunggah zip utuh ke folder `antrian/` repo
   `rwandi07/NER-Pabrik-Frame-Community` (atau repo miliknya yang berisi workflow yang sama); MP4 muncul di `hasil/`.
   Ingatkan: repo publik → video hasil bisa dilihat orang lain; untuk video klien pakai repo pribadi.

**Opsi 1 (di Claude):**
```bash
python $S/scripts/render.py proyek/ --semua --batas-waktu 200   # ulangi perintah yang sama bila berhenti sementara
python $S/scripts/render.py proyek/ --gabung proyek/<nama>.mp4 --wa
python $S/scripts/qa.py proyek/<nama>.mp4 proyek/qa/
```
Render dipecah 10 detik per potongan (±40 dtk kerja per potongan) dan bisa dilanjutkan. Bila satu balasan tidak
cukup, katakan: "balas **lanjut** untuk meneruskan render", lalu jalankan perintah yang sama. Kirim MP4 + versi `-wa`.

**Opsi 2 & 3 (paket render):**
```bash
python $S/scripts/paket.py proyek/ "<nama-video>" keluar/      # -> keluar/<nama-video>-paket-render.zip (±1-3 MB)
```
Kirim zip itu + instruksi singkat:
- Laptop/PC Windows: ekstrak → klik dua kali `PASANG.bat` (hanya sekali per laptop; butuh Python & internet; tanpa
  admin, terpasang di `%LOCALAPPDATA%\NER-Render`) → klik dua kali `RENDER.bat` → folder `hasil` terbuka
  (`<nama>.mp4` + `<nama>-wa.mp4`). Mac/Linux: `bash render.sh`. Render memakai Microsoft Edge bawaan Windows.
- GitHub: unggah zip utuh ke `antrian/` (Add file → Upload files → Commit) → tunggu 5–15 menit → unduh dari `hasil/`.
Sebelum mengirim paket, render minimal storyboard (gambar diam) di sini untuk memastikan proyek tidak rusak.

## Persiapan lingkungan (sekali per percakapan)
```bash
pip install playwright imageio-ffmpeg numpy scipy pillow --break-system-packages -q
python -m playwright install chromium        # bila gagal: pakai Chrome/Chromium yang sudah ada (render.py mencarinya)
```
Uji cepat: `python $S/scripts/susun.py --gaya siluet --data $S/templates/siluet/contoh-data.json --out /tmp/uji`
lalu `python $S/scripts/render.py /tmp/uji --still 3,12 --lembar /tmp/uji/cek.jpg`.
Bila browser sama sekali tidak bisa dijalankan di sini: audio tetap dibuat, storyboard dibuat dengan cara lain
(atau dilewati dengan persetujuan pengguna), lalu kirim PAKET RENDER (opsi 2/3).

## Referensi
- `references/aturan-brand.md` — area aman, ukuran teks, warna, identitas, klien.
- `references/ai-studio.md` — teks siap tempel untuk Google AI Studio + pilihan suara + lafal sulit.
- `references/gaya-siluet.md` — mesin siluet: data adegan, jenis adegan, pustaka pose, cara menambah adegan.
- `references/gaya-ukiran.md` — mesin ukiran kuno: struktur halaman P1…P8 dan cara mengadaptasi.
- `references/gaya-klien.md` — 6 gaya promosi/klien: pita logo, penutup pimpinan, data T/S, musik ceria.
- `references/audio.md` — format rencana.json, daftar efek, tingkat suara.
- `references/cek-tampilan.md` — daftar cek storyboard/still sebelum render.
- `references/jebakan.md` — kesalahan yang pernah terjadi dan solusinya (baca sebelum mulai).
