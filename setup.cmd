@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || exit /b 1
)
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt || exit /b 1
call npm install --prefix frontend || exit /b 1
.venv\Scripts\python.exe -m pytest -q || exit /b 1
call npm run test:react-model || exit /b 1
call npm run build --prefix frontend || exit /b 1
echo Setup and build completed. Run start-backend.cmd and start-frontend.cmd in separate terminals.
