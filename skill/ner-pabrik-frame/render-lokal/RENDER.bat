@echo off
chcp 65001 >nul
title NER Pabrik Frame - Render video
cd /d "%~dp0"
set "VPY=%LOCALAPPDATA%\NER-Render\venv\Scripts\python.exe"
if not exist "%VPY%" (
  echo Alat render belum terpasang. Menjalankan PASANG.bat dulu...
  call "%~dp0PASANG.bat"
)
if not exist "%VPY%" ( echo [X] Alat render belum siap. & pause & exit /b 1 )
for /f "usebackq delims=" %%n in ("nama.txt") do set "NAMA=%%n"
if not defined NAMA set "NAMA=video"
echo Merender "%NAMA%" ... (video 60-90 detik biasanya 5-10 menit; laptop tetap bisa dipakai)
"%VPY%" render.py proyek --semua --batas-waktu 0 || ( echo [X] Render gagal. Lihat pesan di atas. & pause & exit /b 1 )
if not exist hasil mkdir hasil
"%VPY%" render.py proyek --gabung "hasil\%NAMA%.mp4" --wa || ( echo [X] Gagal menggabung. & pause & exit /b 1 )
echo.
echo [OK] Selesai! File ada di folder "hasil".
start "" explorer "%~dp0hasil"
pause
