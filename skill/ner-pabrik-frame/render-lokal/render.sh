#!/usr/bin/env bash
# NER Pabrik Frame - render di Mac/Linux.  Jalankan: bash render.sh
set -e
cd "$(dirname "$0")"
V="$HOME/.ner-render/venv"
if [ ! -x "$V/bin/python" ]; then
  python3 -m venv "$V"
  "$V/bin/python" -m pip install -q playwright imageio-ffmpeg numpy scipy pillow
  "$V/bin/python" -m playwright install chromium || true
fi
NAMA="$(cat nama.txt 2>/dev/null || echo video)"
"$V/bin/python" render.py proyek --semua --batas-waktu 0
mkdir -p hasil
"$V/bin/python" render.py proyek --gabung "hasil/$NAMA.mp4" --wa
echo "Selesai: hasil/$NAMA.mp4"
