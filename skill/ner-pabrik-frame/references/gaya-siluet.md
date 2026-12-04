# Gaya SILUET & BAYANGAN PELITA (template: templates/siluet/)

Contoh: Petak Umpet ep 1 (`templates/siluet/contoh-data.json`). Cocok: horor, misteri, cerita rakyat, kisah kampung.
Ciri: tokoh siluet tanpa wajah, cahaya pelita jingga berkedip di interior papan kayu, malam biru dengan bulan dan
rumah panggung di luar, **bayangan raksasa di dinding** (bisa berbeda bentuk dari tubuhnya — alat horor utama),
butiran film, vinyet. Huruf IM Fell English. Tanpa darah/luka; wajah tidak pernah tampil.

## data.json
```json
{
 "dur": 89.9,
 "judul": {"teks": "Petak Umpet", "sub": "— bagian kedua —", "info": "Terinspirasi dari cerita nyata", "y": 500, "sampai": 2.4},
 "scenes": [ {"id": "kampung", "type": "kampung", "t0": 0, "t1": 9.5, "p": {}}, ... ],
 "caps": [[mulai, selesai, "teks caption"], ...]
}
```
- `scenes[].type` = nama fungsi adegan di `film.html` (objek `MAKE`). `t0/t1` detik; adegan berurutan tanpa celah.
- `p` = parameter adegan (waktu di `p` **relatif** terhadap awal adegan).
- `caps` diambil dari `timing.json → caps`.

## Jenis adegan yang tersedia (MAKE)
| type | isi | parameter p |
|---|---|---|
| `kampung` | rumah panggung tepi sungai, bulan, jendela menyala, kabut | – |
| `ayun` | anak berkerudung kain diayun 2 teman, bayangan raksasa, pelita | `syair: 1` (tulisan syair muncul lebih awal) |
| `syair` | tulisan syair di dinding, baris rahasia dicoret | `mode`: `larang` (api tertiup di akhir), `tingkit` (baris berulang bergetar), `lengkap` (coretan bergetar) |
| `kain` | kain dari dekat, diayun | – |
| `lari` | bayangan anak-anak berlari di dinding | `run` (detik mulai lari) |
| `bangun` | kain jatuh, anak merangkak, **bayangan monyet** | `crawl` (detik mulai merangkak) |
| `tiang` | memanjat tiang kolong rumah | – |
| `monyet` | jongkok di atap depan bulan besar, mata menyala | – |
| `temu` | anak-anak yang ditemukan muncul satu per satu | – |
| `kolong` | bersembunyi di kolong, cahaya bocor dari celah lantai | `ibu` (detik kamera mendekat) |
| `celah` | sudut pandang dari celah papan | `stop` (detik berhenti); `ep2: 1` (jongkok + kepala miring) |
| `pulang` | anak-anak berjalan pulang membawa obor | – |
| `pisang` | siluet makan pisang di depan jendela | `gigit` |
| `dahan` | tidur di dahan pohon, bulan | – |
| `panggil` | ibu memanggil di pintu terang, anak tak menoleh | – |
| `teras` | orang dewasa duduk di teras berpelita | – |
| `hitam` | layar hitam | `mata: 1` (sepasang mata), `teks` (mis. "Bersambung…") |
| `tubuh` | anak diam, bayangannya berjongkok seperti monyet | – |
| `tua` | orang tua berjongkok di teras rumah panggung | – |
| `lewat` | orang lewat membawa obor, melambat | – |
Teks syair dan kata khusus Petak Umpet tertulis di dalam fungsi adegan (`syair`, `ayun`): ganti untuk cerita baru.

## Pustaka untuk adegan baru (di film.html)
- `figure(parent, skala, warna, {tail, ears, eyes})` → tokoh siluet "tulang tebal"; `.set(POSE.x(...), x, y, arah)`.
- `POSE`: `stand(ph)`, `walk(ph)`, `run(ph)`, `crawl(ph, panjangLengan, endus)`, `climb(ph)`, `crouch(miring, lengan)`,
  `sit(ph)`, `lie(ayun)`. `ph` = fase gerak (mis. `u * 5`). Kaki di (x, y).
- Latar: `walls(g)` dinding papan + lantai, `lamp(g, x, y)` → fungsi kedip `L(u, kuat, condong)`,
  `darkness(g, x, y, r)` gradasi gelap dari sumber cahaya, `sky(g, [bx, by], r)` langit malam + bulan,
  `stilt(g, x, dasar, lebar, tinggi, warna, [posisiJendela])` rumah panggung, `banana(g, x, y, s)` pohon pisang.
- Teks: `txt(g, x, y, teks, ukuran)`, `reveal(el, k)` (muncul huruf demi huruf), `bars(g, y)` coretan rahasia.
- Bayangan di dinding: gambar figur lain dengan `filter: url(#sil)` (hitam kabur) dan skala lebih besar.
Pola satu adegan: `nama(g, p) { ...bangun elemen sekali...; return (u, d) => { ...ubah per frame dari waktu u... } }`.
Semua gerak harus fungsi waktu murni (tanpa Math.random tanpa benih) supaya frame mana pun bisa dirender sendiri.
