# Gaya UKIRAN KUNO di atas perkamen (template: templates/ukiran/)

Contoh: "Jangan Pernah Terlihat Lebih Baik dari Atasanmu" (kisah Fouquet, Hukum 1 *48 Laws of Power*).
Cocok: sejarah, kisah tokoh, pelajaran hidup. Ciri: perkamen krem, tinta cokelat tua #1e130a, arsiran (pola
hatch), garis yang "digoreskan" (stroke muncul bertahap), emas #b8892e untuk sinar, merah #7a2a14 untuk kata
penting di caption, huruf IM Fell English (SC untuk judul). Halaman berganti dengan larut silang.

## Struktur data (contoh-data.json)
- `W`: [mulai, selesai] tiap kalimat narasi. `CAP`: caption `{a, b, baris: [..]}`. `TEKAN`: kata yang diwarnai merah.
- `S`: detik mulai tiap halaman (`P1, P3, P5, P6, P7, P8`), `T`: detik momen (mis. `tangkap`, `jam1`), `T_END`, `DUR`.
Template ini **spesifik cerita** (medali "Kamu/Atasanmu", istana, kembang api, penjara, dua jam, matahari).
Untuk cerita baru: salin `film.html`, pertahankan alat umumnya (`bentuk()` goresan, `bingkai()`, `tulis()`, pita,
caption, larut silang halaman di `renderAt`), lalu ganti isi tiap halaman Pn dan kunci `T` yang dipakai.

## Alat umum di film.html
- `bentuk(parent, tag, attrs, mulai, lama, isi)` → bentuk yang digoreskan (stroke-dashoffset) lalu diisi arsiran.
- `bingkai(parent, x, y, w, h)` bingkai ornamen; `tulis(parent, x, y, teks, ukuran, {cls:"sc"|"fe", it, fill})`.
- Pola arsiran: `url(#uk-h1)` … `url(#uk-h4)`, `uk-hlangit`, `uk-hv`; filter goyang tinta `uk-tinta`.
- `muncul(g, t, a, d)` fade-in; `seg`, `outC`, `inOut` untuk easing.
Caption: kotak bingkai kertas di y ±1342, kata di `TEKAN` merah.
