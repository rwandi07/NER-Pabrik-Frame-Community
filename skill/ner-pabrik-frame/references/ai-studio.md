# Suara narasi lewat Google AI Studio (dikerjakan pengguna)

Skill ini **tidak** membuat suara narasi. Berikan pengguna teks siap tempel dan langkahnya:

1. Buka **aistudio.google.com** → menu pembuatan suara (Generate speech / text-to-speech), mode satu pembicara. Nama menu bisa sedikit berbeda.
2. Pilih suara. Yang sudah teruji untuk bahasa Indonesia:
   - **Kore** (perempuan, jernih, narator umum/edukasi/sejarah)
   - **Charon** (laki-laki, tenang, dalam — horor, dokumenter)
   - **Enceladus** (laki-laki, berbisik/berdesah — dialog tokoh yang berbisik)
   - **Leda** (perempuan muda) — **jangan dipakai untuk bernyanyi**; TTS tidak bisa bernyanyi dengan andal.
3. Tempel petunjuk gaya + naskah (format di bawah), klik Run, dengarkan. Ulangi bila ada salah ucap.
4. Unduh audio (WAV) dan lampirkan ke chat.

## Format teks siap tempel
```
Petunjuk gaya: <siapa yang bicara, kepada siapa, suasana, tempo, jeda, cara melafalkan nama>
---
<kalimat 1>
<kalimat 2>
...
```
Contoh horor: "Seorang laki-laki dewasa menceritakan kisah yang dulu diceritakan ibunya, bahasa Indonesia. Suara
rendah, tenang, sedikit berbisik, seperti bercerita di beranda rumah kayu pada malam hari. Tempo sedang. Jeda singkat
pada titik, sedikit lebih panjang pada elipsis. Ketakutannya tertahan, tidak dramatis berlebihan."

## Lafal & angka
- Angka dan singkatan ditulis seperti diucapkan di teks suara ("tahun delapan ratus enam puluh enam", "U-P-T-D"),
  tetapi di naskah.txt untuk caption boleh ditulis normal — **naskah.txt harus sama urutan kalimatnya** dengan yang dibacakan.
- Kata asing/daerah yang rawan salah ucap: tulis petunjuk di gaya ("Fouquet dibaca fu-ke"). Dengarkan hasilnya!
  Kasus nyata: kata syair "Idarudup" diucapkan AI seperti "Arsyad" → diputuskan syair hanya tampil sebagai tulisan.
- Naskah satu kalimat per baris. Hindari kalimat > 25 kata.

## Bila pengguna merekam sendiri
Rekaman HP juga bisa (WAV/M4A/MP3). Minta direkam di ruang sunyi, jarak HP sejengkal; timing.py tetap bekerja.
