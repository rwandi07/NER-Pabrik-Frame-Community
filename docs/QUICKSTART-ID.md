# Panduan awal (versi pengembangan)

1. Buat akun GitHub gratis dan gunakan ChatGPT, Claude atau Gemini gratis.
2. Berikan AGENTS.md dan WORKFLOW.md kepada AI. Jika AI tidak dapat mengakses GitHub, salin isi file secara manual.
3. Tentukan topik, durasi dan gaya visual. Setujui naskah terlebih dahulu.
4. Buat suara melalui Gemini TTS pada kuota gratis yang tersedia atau rekam sendiri. Unduh WAV dan ukur durasi sesungguhnya sebelum storyboard.
5. Minta AI membuat file HTML, animasi, caption dan kode musik. Periksa sebelum menjalankan.
6. Uji contoh 12 detik sesuai [panduan teknis](QUICKSTART.md). Rendering lokal membutuhkan Node.js 22+, Python 3, FFmpeg dan browser HyperFrames. Tidak memerlukan akun AI berbayar.
7. Periksa frame storyboard, lalu render dan tinjau MP4.

GitHub Actions dipakai untuk uji pengembangan contoh, sesuai ketentuannya. Bukan render farm gratis tanpa batas. Rendering lokal merupakan jalur produksi utama. Integrasi TTS otomatis, caption sinkron dan template 3D masih dalam pengembangan. Jangan masukkan API key ke chat, kode, atau repo publik.
