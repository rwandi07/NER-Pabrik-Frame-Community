# Suara: rencana.json → campuran.wav (scripts/audio.py)

Semua bunyi dibuat dengan kode (bebas hak cipta). Narasi = `narasi-siap.wav` dari timing.py (gain tidak diubah).

```json   (komentar // hanya penjelasan — hapus di file asli)
{
 "dur": 89.9,                       // = durasi video
 "narasi": "narasi-siap.wav",       // relatif terhadap folder rencana.json; boleh kosong
 "suasana": [
   {"jenis": "jangkrik", "kurva": [[0, 1], [20, 0.3], [40, 1]]},   // malam luar
   {"jenis": "hujan", "level": 0.4},
   {"jenis": "dengung_lampu", "kurva": [[0, 0], [30, 1], [45, 0]]}, // lampu neon rumah sakit
   {"jenis": "ruang", "level": 1.2}                                 // nada ruang dalam
 ],
 "musik": [[0, 0.25], [30, 0.5], [60, 0.8], [88, 0]],              // dengung musik gelap (0 = mati)
 "hening": [[50.2, 51.4], [84.0, 85.6]],                            // GERBANG HENING: semua selain narasi turun ~0
 "efek": [ {"jenis": "senandung", "t": 11.1, "ulang": 2}, {"jenis": "dentum", "t": 88.0, "kuat": 0.55} ],
 "redam_db": 7                                                       // musik/suasana turun saat ada suara narasi
}
```
## Daftar efek (`efek[].jenis`) dan parameter
| jenis | bunyi | parameter |
|---|---|---|
| `senandung` | senandung anak-anak tanpa kata (3 suara, nina bobo minor) | `t, ulang, cepat (1 = normal, 1.9 = cepat), kuat` |
| `senandung_tua` | senandung satu suara rendah serak | `t, ulang, cepat, kuat` |
| `derit` | derit lantai/kayu | `t, kuat` |
| `kikik` | tawa kecil bukan manusia | `t, lama, kuat` |
| `cakar` | cakaran/merangkak | `t, lama, kuat` |
| `lari` | langkah anak-anak berlari di papan | `t, jumlah, jarak, kuat` |
| `langkah` | satu langkah bergema | `t, kuat, pan` |
| `detak` | detak jantung makin cepat | `t, sampai, bpm, bpm_akhir, kuat` |
| `dentum` | dentuman rendah + senar tinggi (penutup/klimaks) | `t, kuat, ekor, senar (true/false)` |
| `desis_naik` | desis membesar lalu PUTUS tepat di `t` | `t, lama, kuat` |
| `gedebuk`, `cipratan`, `gelas`, `kedip_lampu`, `napas` | benturan, air, denting gelas, lampu berkedip, tarikan napas | `t, kuat` |
| `jam` | detak jam dinding | `t, sampai, kuat` |

## Prinsip
- **Hening dulu, lalu sesuatu.** Awal video cukup suasana; musik masuk saat cerita mulai gelap.
- Gerbang hening tepat sebelum kalimat terpenting; bisikan/kalimat kunci terdengar kering tanpa musik.
- Hal kecil yang berhenti (jam berhenti berdetak) lebih seram dari dentuman.
- Hindari bunyi berirama tetap terus-menerus (telinga terbiasa).
- Cek akhir: qa.py → loudness ±-16 LUFS, puncak ≤ -1 dB.
