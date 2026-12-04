# Tutorial skill NER Pabrik Frame

Skill ini membuat Claude bekerja seperti "pabrik video" NER Pabrik Frame. Claude akan mengikuti aturan,
alur, dan gaya yang sudah teruji di video-video kita, mulai dari diskusi cerita sampai file MP4 vertikal untuk TikTok.

**Isi skill (versi 1.2):**
- Aturan brand: area aman TikTok, frame 0 berisi judul, caption, batas 90 detik, alur persetujuan.
- **8 gaya siap pakai** (pratinjau: `templates/<gaya>/contoh.jpg`):
  - **Siluet & bayangan pelita**, untuk horor dan cerita rakyat. Contohnya *Petak Umpet*.
  - **Ukiran kuno**, untuk sejarah dan kisah tokoh. Contohnya kisah *Fouquet*.
  - **6 gaya promosi/klien**: kertas sobek, papan tulis, kartun datar, tipografi kinetik, komik, krayon. Semuanya
    lengkap dengan **pita logo klien** dan **penutup** (logo, slogan, foto, nama dan jabatan pimpinan). Gaya-gaya ini
    sudah teruji di seri video UPT Puskesmas, jadi tidak perlu uji coba gaya lagi.
- Pembuat suara latar dengan kode: jangkrik, hujan, senandung anak, derit, detak jantung, dentuman, hening, dan lain-lain.
- Alat render per potongan 10 detik yang bisa dilanjutkan, plus pemeriksa hasil (QA).
- **Tiga pilihan tempat render**: semua di Claude, di laptop/PC (klik `RENDER.bat`), atau di GitHub (unggah zip).

---

## A. Memasang skill (sekali saja)

1. Buka **claude.ai**, lalu **Settings → Capabilities**. Pastikan **Code execution and file creation**
   (atau "Create and edit files") **aktif**. Skill tidak jalan tanpa fitur ini.
2. Buka **Customize → Skills**, pilih unggah skill, lalu pilih file `ner-pabrik-frame.zip`.
3. Pastikan sakelar skill **NER Pabrik Frame** menyala.

Skill bersifat pribadi, hanya muncul di akun Anda. Skill tersedia juga di paket gratis, asal eksekusi kode aktif.

---

## B. Membuat video, langkah demi langkah

### 1. Mulai percakapan baru
Ketik misalnya:
> Pakai skill NER Pabrik Frame. Saya mau video horor 60 detik gaya siluet tentang …

atau
> /ner-pabrik-frame buat video sejarah gaya ukiran tentang …

Claude akan bertanya seperlunya (penonton, durasi, episode) dan mengusulkan ide. **Diskusikan sampai cocok.**

Untuk **video promosi**, siapkan juga: logo (PNG), foto pimpinan (opsional), nama + gelar + jabatan yang persis,
slogan, dan kontak resmi. Claude tidak akan mengarang nomor atau alamat.

### 2. Setujui naskah
Claude menulis naskah per adegan. Periksa kata-katanya, karena setelah suara dibuat, mengubah naskah berarti mengulang suara.

### 3. Buat suara di Google AI Studio
Claude memberi **teks siap tempel**: nama suara (misalnya Charon atau Kore), petunjuk gaya bicara, dan naskah.
1. Buka **aistudio.google.com**, lalu menu pembuatan suara (text-to-speech).
2. Pilih suara yang disebut Claude, lalu tempel petunjuk dan naskahnya.
3. **Dengarkan dulu.** Kalau ada kata yang salah ucap, ulangi atau ganti ejaannya.
4. Unduh file suaranya (WAV).

### 4. Lampirkan suara ke Claude
Kirim file WAV di chat yang sama, cukup dengan menulis "ini suaranya". Claude akan:
- mengukur waktu setiap frasa,
- menambahkan jeda hening di momen penting,
- membuat suara latar (musik gelap, efek, senandung),
- membuat **storyboard**, yaitu satu gambar berisi semua adegan beserta detiknya.

### 5. Setujui storyboard
Periksa storyboard di HP. Minta perubahan di tahap ini, karena paling murah. Kalau sudah oke, balas "**setuju, render**".

### 6. Render: pilih tempatnya
Saat storyboard disetujui, Claude akan bertanya mau render di mana. Pilih yang paling cocok:

| Pilihan | Kapan dipakai | Yang Anda lakukan |
|---|---|---|
| **1. Semua di Claude** | Video pendek, atau sedang tidak di depan laptop | Balas "**lanjut**" kalau diminta, lalu unduh MP4 |
| **2. Laptop/PC sendiri** (paling hemat) | Video panjang atau banyak video | Unduh **paket render** (zip kecil ±1–3 MB), ekstrak, klik **RENDER.bat** |
| **3. GitHub** (tanpa laptop) | Saat hanya pegang HP | Unggah zip paket ke folder `antrian/` repo Community, lalu unduh MP4 dari `hasil/` |

Langkah 1–5 selalu dikerjakan di Claude karena ringan. Hanya render, bagian paling berat, yang bisa dipindah.

---

## C. Persiapan pilihan 2: render di laptop/PC Windows (sekali saja)
1. Pastikan **Python** terpasang. Kalau belum, unduh dari python.org dan centang *Add python.exe to PATH*.
2. Ekstrak paket render ke folder mana saja, misalnya `D:\NER\nama-video`.
3. Klik dua kali **PASANG.bat**. File ini memasang alat render (±150 MB) ke `%LOCALAPPDATA%\NER-Render`.
   **Tidak butuh admin dan tidak mengubah pengaturan Windows**, jadi aman untuk laptop kantor/sekolah.
   Untuk menghapusnya nanti, cukup hapus folder itu.
4. Klik dua kali **RENDER.bat**. Video 60–90 detik biasanya selesai dalam 5–10 menit, dan laptop tetap bisa dipakai.
   Setelah selesai, folder `hasil` terbuka: `nama.mp4` (TikTok) dan `nama-wa.mp4` (WhatsApp).
5. Untuk video berikutnya cukup langkah 2 dan 4. PASANG.bat tidak perlu diulang.

Kalau terputus, klik RENDER.bat lagi. Potongan yang sudah jadi tidak diulang.
Render memakai **Microsoft Edge** bawaan Windows, jadi tidak perlu mengunduh browser lain.
Pengguna Mac/Linux: `bash render.sh`.

## D. Persiapan pilihan 3: render di GitHub
Repo **rwandi07/NER-Pabrik-Frame-Community** sudah berisi mesin render otomatis (GitHub Actions).
1. Buka repo itu di aplikasi atau web GitHub, lalu masuk folder **antrian**.
2. Pilih **Add file → Upload files**, unggah **zip paket render apa adanya (jangan diekstrak)**, lalu **Commit**.
3. Tunggu 5–15 menit. Progresnya bisa dilihat di tab **Actions**.
4. Buka folder **hasil** dan unduh `nama.mp4` / `nama-wa.mp4`.

⚠️ Repo Community **publik**, jadi video di `hasil/` bisa dilihat siapa pun. Untuk video klien atau yang belum
boleh tersebar, pakai pilihan 2, atau salin workflow `render-antrian.yml` ke repo pribadi Anda.
Repo pribadi memakai kuota menit GitHub Actions gratis setiap bulan, sedangkan repo publik tidak dibatasi menit.

---

## E. Tips supaya hasilnya bagus
- **Durasi**: 60 detik itu sekitar 130–150 kata. Batas keras 90 detik.
- **Horor**: minta jeda hening sebelum kalimat seram. Jangan minta hantu yang terlihat jelas, karena bayangan lebih menakutkan.
- **Lagu atau syair**: suara AI tidak bisa bernyanyi dengan baik. Syair tampilkan sebagai tulisan dengan senandung tanpa kata, atau rekam sendiri lewat HP.
- **Sejarah**: minta Claude mencantumkan sumber, lalu tambahkan peringatan "beberapa adegan didramatisir".
- **Memilih gaya**: minta Claude menunjukkan pratinjau gaya, karena setiap gaya punya gambar contoh. Gaya baru di luar 8 gaya itu perlu sampel 5 detik dulu.

## F. Kalau ada masalah
| Masalah | Solusi |
|---|---|
| Claude bilang browser tidak bisa jalan di sana | Minta **paket render**, lalu pakai pilihan 2 atau 3. |
| RENDER.bat bilang browser tidak bisa jalan | Pastikan Microsoft Edge terpasang, atau jalankan perintah yang ditulis PASANG.bat (memasang Chromium). |
| PASANG.bat bilang Python belum terpasang | Pasang Python dari python.org (centang *Add to PATH*), lalu ulangi. |
| Video tidak muncul di `hasil/` GitHub | Buka tab Actions; kalau merah, salin pesan errornya ke Claude. |
| Batas pesan paket gratis habis di tengah render | Potongan yang sudah jadi tetap tersimpan selama percakapan masih sama. Lanjutkan saat batas pulih dengan "lanjut". |
| Kata diucapkan salah oleh AI | Perbaiki ejaan di AI Studio (misalnya dipisah per suku kata), lalu buat ulang suaranya. |
| Caption tidak pas dengan suara | Pastikan naskah yang ditempel ke AI Studio sama persis dengan naskah final dari Claude. |
| Video terlalu besar untuk WhatsApp | Minta "buatkan versi -wa". |

## G. Batasan
- Setiap gaya adalah "film contoh": isi adegan tetap disesuaikan Claude untuk cerita baru, tapi tampilan, penutup, dan musiknya sudah jadi.
- Claude tidak membuat suara narasi sendiri. Suara dibuat di Google AI Studio, gratis.
- Di paket gratis, video panjang bisa butuh beberapa kali "lanjut", tergantung batas pemakaian.

## H. Isi folder skill
```
SKILL.md                  petunjuk utama untuk Claude
README.md                 tutorial ini
references/               aturan brand, panduan AI Studio, gaya siluet & ukiran, audio, cek tampilan, jebakan
scripts/timing.py         waktu narasi + jeda
scripts/audio.py          suara latar & efek dari kode
scripts/susun.py          menyusun proyek dari template
scripts/render.py         storyboard, render per potongan, gabung
scripts/qa.py             pemeriksa hasil
scripts/paket.py          membuat paket render (zip) untuk laptop/GitHub
render-lokal/             PASANG.bat, RENDER.bat, render.sh, BACA-DULU.txt (ikut masuk paket render)
templates/siluet/         mesin gaya siluet + contoh data Petak Umpet
templates/ukiran/         mesin gaya ukiran + contoh data Fouquet + perkamen
templates/kertas|papan|kartun|tipo|komik|krayon/   6 gaya promosi (mesin, contoh data, musik, pratinjau)
templates/klien-img/      logo & foto contoh (diganti file asli klien)
scripts/data_klien.py     data dasar gaya promosi dari waktu narasi
templates/fonts/          huruf IM Fell, Fredoka, Kalam, Bangers, Comic Neue, Patrick Hand (semua OFL)
```
