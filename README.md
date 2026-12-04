# NER Pabrik Frame — Community

Skill Claude untuk membuat **video motion graphic vertikal (TikTok/Reels/Shorts)** berbahasa Indonesia, seluruhnya
dari kode, ditambah **mesin render gratis di GitHub**.

## Unduh skill
- **[`unduh/ner-pabrik-frame.zip`](unduh/ner-pabrik-frame.zip)**: unggah ke claude.ai lewat **Customize → Skills**
  (aktifkan dulu *Code execution / Create and edit files* di Settings).
- Isi lengkap dan tutorial: [`skill/ner-pabrik-frame/README.md`](skill/ner-pabrik-frame/README.md)

8 gaya siap pakai: **siluet & bayangan pelita** (horor, cerita rakyat), **ukiran kuno** (sejarah, kisah tokoh), dan
**6 gaya promosi/klien** dengan pita logo + penutup pimpinan: kertas sobek, papan tulis, kartun datar, tipografi kinetik,
komik, krayon. Pratinjau: `skill/ner-pabrik-frame/templates/<gaya>/contoh.jpg`.
Suara narasi dibuat sendiri di Google AI Studio; musik dan efek dibuat dengan kode (bebas hak cipta).

## Tiga cara render
| Cara | Untuk siapa |
|---|---|
| **Semua di Claude** | Praktis; balas "lanjut" bila render dipecah |
| **Laptop/PC** | Paling hemat: ekstrak paket render → `PASANG.bat` (sekali) → `RENDER.bat` |
| **GitHub (repo ini)** | Tanpa laptop: unggah zip paket render ke [`antrian/`](antrian/) → unduh MP4 dari [`hasil/`](hasil/) |

### Render lewat GitHub, langkah demi langkah
1. Minta Claude membuat **paket render**. Hasilnya file `nama-video-paket-render.zip`, sekitar 1–3 MB.
2. Di repo ini buka folder **antrian**, pilih **Add file → Upload files**, unggah zip **utuh**, lalu klik **Commit changes**.
3. Tunggu 5–15 menit. Progresnya bisa dilihat di tab **Actions** (workflow "Render antrian video").
4. Buka folder **hasil** dan unduh `nama-video.mp4` (TikTok) dan `nama-video-wa.mp4` (WhatsApp).

> ⚠️ Repo ini **publik**: video di `hasil/` bisa dilihat siapa pun. Untuk video klien atau yang rahasia, render di
> laptop/PC, atau salin `.github/workflows/render-antrian.yml` dan `alat/render.py` ke repo pribadi Anda.
> Hanya pemilik repo (dan kolaborator) yang bisa mengunggah ke antrian. Untuk mengirim karya, ajukan *issue*.

## Isi repo
```
unduh/ner-pabrik-frame.zip        skill siap unggah ke Claude
skill/ner-pabrik-frame/           sumber skill (SKILL.md, referensi, skrip, template, tutorial)
alat/render.py                    mesin render yang dipakai GitHub Actions
antrian/                          tempat mengunggah paket render
hasil/                            video jadi
.github/workflows/render-antrian.yml
```

Huruf di template: IM Fell English (SIL Open Font License). Semua kode lain: bebas dipakai dan diubah.
