@echo off
chcp 65001 >nul
title NER Pabrik Frame - Pasang alat render (sekali saja)
echo ============================================================
echo  NER Pabrik Frame - memasang alat render (sekali saja)
echo  Semua dipasang di: %LOCALAPPDATA%\NER-Render
echo  Tidak butuh admin, tidak mengubah pengaturan Windows.
echo ============================================================
set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY ( where py >nul 2>nul && set "PY=py -3" )
if not defined PY (
  echo [X] Python belum terpasang. Pasang dari https://www.python.org/downloads/
  echo     ^(centang "Add python.exe to PATH" saat memasang^), lalu jalankan file ini lagi.
  pause & exit /b 1
)
set "VENV=%LOCALAPPDATA%\NER-Render\venv"
if not exist "%VENV%\Scripts\python.exe" (
  echo Membuat lingkungan Python di %VENV% ...
  %PY% -m venv "%VENV%" || ( echo [X] Gagal membuat venv & pause & exit /b 1 )
)
echo Memasang paket (sekitar 150 MB, butuh internet)...
"%VENV%\Scripts\python.exe" -m pip install --upgrade pip -q
"%VENV%\Scripts\python.exe" -m pip install playwright imageio-ffmpeg numpy scipy pillow -q || ( echo [X] Gagal memasang paket & pause & exit /b 1 )
echo.
echo [OK] Selesai. Render akan memakai Microsoft Edge yang sudah ada di Windows.
echo      Bila nanti RENDER.bat bilang browser tidak bisa jalan, jalankan:
echo      "%VENV%\Scripts\python.exe" -m playwright install chromium
pause
