@echo off
title Sistema Rejistu Kompania
cd /d "C:\Users\MONEGULO\Documents\sistema"

if not exist "envi\Scripts\activate.bat" (
    echo Environment "envi" tidak ditemukan di:
    echo %cd%
    pause
    exit /b 1
)

call "envi\Scripts\activate.bat"

rem Buka browser 4 detik lagi, saat server sudah menyala
start "" cmd /c "timeout /t 4 /nobreak >nul && start http://127.0.0.1:8000/"

python manage.py runserver 127.0.0.1:8000

pause