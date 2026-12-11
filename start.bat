@echo off
chcp 65001 >nul
title e-Hadir SMK Jugra - Server Ujian Tempatan
cd /d "%~dp0"

echo ============================================================
echo   e-Hadir SMK Jugra (BEA1066) - Server Ujian Tempatan
echo ============================================================
echo.

REM --- Semak Python ---
where python >nul 2>nul
if %errorlevel%==0 (
    set "PYEXE=python"
    goto :run_server
)
where py >nul 2>nul
if %errorlevel%==0 (
    set "PYEXE=py -3"
    goto :run_server
)

echo [RALAT] Python tidak ditemui dalam PATH.
echo Sila pasang Python 3 daripada https://www.python.org/downloads/
echo dan tandakan "Add python.exe to PATH" semasa pemasangan,
echo kemudian jalankan semula start.bat ini.
echo.
pause
exit /b 1

:run_server
echo Menggunakan: %PYEXE%
echo Browser akan dibuka automatik di http://127.0.0.1:8000/
echo Tekan Ctrl+C untuk berhenti.
echo.
%PYEXE% server.py %*

echo.
echo Server berhenti.
pause
