# Gaya PROMOSI / KLIEN (6 gaya teruji dari seri video UPT Puskesmas)

Cocok untuk promosi layanan, penyuluhan kesehatan, sosialisasi instansi, kampanye usaha. Setiap gaya adalah
**film contoh lengkap** (±55–60 dtk) di `templates/<gaya>/`:
`film.html` (mesin), `contoh-data.json` (data contoh), `rakit-contoh.py` (cara menghitung waktu T/S dari narasi —
**dibaca sebagai contoh, tidak dijalankan**), `musik.py` (musik + efek dari kode), `contoh.jpg` (pratinjau 3 frame).
Film baru = salin pola halaman/adegan yang cocok, ganti teks & gambar adegan, isi waktu dari narasi baru.

| Gaya | Tampilan | Huruf | Cocok untuk |
|---|---|---|---|
| `kertas` | potongan kertas sobek bertekstur, ikon tebal, hijau-kuning | Fredoka | penyuluhan umum, langkah-langkah ("3M Plus") |
| `papan` | papan tulis putih, gambar spidol tangan (Rough.js) digoreskan | Kalam | edukasi/penjelasan, gejala, "ingat singkatan" |
| `kartun` | kartun 2D datar, langit biru, rumput, tokoh lucu (kuman) | Fredoka | promosi ramah keluarga, langkah praktis |
| `tipo` | tipografi kinetik besar di latar hijau, kartu bernomor | Fredoka | daftar "5 kebiasaan…", fakta cepat, ajakan |
| `komik` | panel komik, balon kata, halftone, Bangers | Bangers + Comic Neue | cerita sosial, anti-perundungan, kisah singkat |
| `krayon` | gambar krayon anak (Rough.js bergetar 8 fps), kertas | Patrick Hand | layanan keluarga/ibu-anak, pesan hangat |

## Kerangka yang SAMA di keenam gaya (sudah jadi, cukup isi data)
- **Pita logo klien** kiri atas (x 112–672, y 240–368): `logo-1.png`, `logo-2.png` + teks `KLIEN.instansi1` / `KLIEN.instansi2`.
  Tampil sepanjang video, naik keluar saat penutup.
- **Caption** di y ±1342–1490, maks 2 baris; kata di `TEKAN` (huruf kecil, tanpa tanda baca) diberi warna aksen.
- **Penutup gabungan ±9,5 dtk** setelah narasi: kartu dua logo → pil slogan (`KLIEN.slogan`) → foto berbingkai
  (`foto-penutup.png`, potret ±3:4, latar transparan lebih baik) → nama (`KLIEN.nama`) → jabatan (`KLIEN.jabatan`) → bintang/konfeti.
  Waktu penutup ada di `T`: `kartuLogo = T_END+0.5`, `sehat = +0.9`, `foto = +1.5`, `nama = +2.2`, `jabatan = +2.7`,
  `bintang = +3.3`; `S.Z = T_END` (gaya yang punya S). `DUR = T_END + 9.5`.
- **Frame 0** sudah berisi judul adegan pertama.

## Data (semua gaya)
```json
{ "W": [[mulai, selesai], ...],            // per kalimat narasi
  "CAP": [{"a": 0.5, "b": 2.3, "baris": ["teks baris 1", "baris 2"]}],
  "T": {...}, "S": {...},                   // waktu momen & halaman khusus gaya (lihat rakit-contoh.py)
  "T_END": 48.3, "DUR": 57.8, "TEKAN": ["banjir", "sabun"],
  "KLIEN": {"instansi1": "UPT Puskesmas", "instansi2": "Sei Hanyo", "slogan": "Sehat di Musim Hujan",
            "nama": "Nama, Gelar", "jabatan": "Jabatan Lengkap"} }
```
`kertas` memakai kunci lain (ADEGAN, BENDA, PLUS, KARTU_C, NYAMUK, EMBER_TUMPAH) — lihat contoh-data & rakit-contoh.

### Kunci waktu yang dipakai tiap film contoh
- `papan`: T (55 kunci: judulB…E, gejala gBatuk/gDemam/…, panah, l1–l3, penutup), HAPUS, MULAI.
- `kartun`: S = A,B,C,D,E,E2,F,Z; T = banjir, kotor, kuman, awas, item[3], mendidih, tutup, baris[5], oralit, zinc, bahaya[3], keluarga, perisai, usir, + penutup.
- `tipo`: T = kata, naik, turun, jatuh, ubah, cek, baris1/2, akhir, Z, + penutup.
- `komik`: S = P2…P8, Z; T = p1b, p1balon, p2judul, p3hati, p4bukan, p5lapor, p6sepele, p7telp/p7wa/p7layar, p8stop, + penutup.
- `krayon`: S = P2…P7, Z; T = p1hati, p1kal, p2bidan, p2dokter, p2pkm, p2wajib, p4jalan, p4pkm, p6segera, p7kutip, + penutup.
Untuk cerita baru, ganti teks/gambar di halaman (cari `// ===== P…` atau bagian adegan di film.html) dan pakai ulang
pola gerak + kunci waktunya. Tambah halaman baru dengan meniru halaman yang ada.

## Alur gaya klien
```bash
python $S/scripts/timing.py suara.wav naskah.txt kerja/ --jeda s2.0=1.0,s4.0=1.0      # jeda 1 dtk di pergantian adegan
python $S/scripts/data_klien.py kerja/timing.json naskah.txt kerja/data-dasar.json    # W, CAP, KATA, T_END, DUR
#   -> tulis kerja/data.json: data-dasar + T/S (pakai saat() dari KATA) + TEKAN + KLIEN asli
python $S/templates/<gaya>/musik.py kerja/data.json kerja/musik.wav                     # musik ceria + efek, redam saat narasi
python $S/scripts/susun.py --gaya <gaya> --data kerja/data.json --audio kerja/narasi-siap.wav --musik kerja/musik.wav \
       --logo1 logo-klien-1.png --logo2 logo-klien-2.png --foto foto-pimpinan.png --out proyek/
python $S/scripts/render.py proyek/ --still ... --lembar storyboard.jpg               # lalu render sesuai pilihan
```
`musik.py` membaca `W`, `T`, `S`, `DUR` dari data; bila kunci T berubah, sesuaikan daftar efek di bagian bawah musik.py
(efek "pop", denting, desir memakai waktu T). Tanpa logo/foto: placeholder "LOGO 1/2" dan "FOTO" tampil — selalu minta file asli.

## Aturan klien
- Minta: logo (PNG transparan bila ada), foto pimpinan (opsional), nama + gelar + jabatan persis, slogan, kontak resmi.
- **Jangan mengarang** nomor telepon, alamat, jam layanan, atau klaim (kesehatan/harga). Cek fakta kesehatan dari sumber resmi.
- Durasi klien biasanya "lebih dari 50 detik" → target 55–60 dtk (narasi ±45–50 dtk + penutup 9,5 dtk).
- Logo klien tetap di pita atas; logo NER tidak dipakai di video klien kecuali diminta.
