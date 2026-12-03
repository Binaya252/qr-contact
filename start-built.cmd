@echo off
setlocal
cd /d "%~dp0"
set "QR_PUBLIC_URL=http://127.0.0.1:8000"
set "QR_HOST=127.0.0.1"
set "PORT=8000"
set "QR_SECURE_COOKIE=0"
set "QR_REACT_BUILD=1"
set "QR_DEMO=0"
.venv\Scripts\python.exe server.py
