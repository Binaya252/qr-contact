# QR Contact — React PWA v0.3.0-alpha.1

Clean onboarding package: React + TypeScript + Vite frontend, existing Python REST API and SQLite development database. This alpha is intended for local evaluation. No previous local version is needed.

**Verification:** npm registry access was blocked during preparation. The new TS/TSX source passed syntax transpilation, React model tests and backend integration tests; the actual dependency install, TypeScript typecheck, Vite build, browser smoke, device install and actual Preflight tool approval remain release gates. No npm lockfile exists until first successful `npm install`. Do not publish an unverified alpha or expose the development server publicly.

## Windows setup (Command Prompt in VS Code)

Install Git for Windows, Node.js 22 LTS (22.12 or later; use newest patch of 22), Python 3.13 and VS Code. Close and reopen VS Code. Verify `git --version`, `node --version`, `npm --version`, `python --version`. Use Command Prompt, not PowerShell. In VS Code open the repository folder (contains this README and `server.py`).

Run from the repository root:

```cmd
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm install --prefix frontend
npm run build --prefix frontend
```

Or run `setup.cmd` which installs dependencies, runs the backend and React model tests, and builds the frontend. If a command fails, stop and inspect its error. No `npm init`, `npm create vite`, new project scaffolding or Python activation required.

Start two Command Prompt terminals, both in the repository root:

Terminal 1: `start-backend.cmd` (API on 127.0.0.1:8000)

Terminal 2: `start-frontend.cmd` (Vite on 127.0.0.1:5173)

Open http://127.0.0.1:5173 in Chrome/Edge. The Vite proxy forwards `/api` requests to Python; the backend's canonical origin matches port 5173 for CSRF and QR generation. Use 127.0.0.1, not localhost or another port. Register your own test account. Card sharing requires publishing the card. QR codes generated locally are not accessible on another phone.

The scripts set local-only configuration. Do not use them for cloud deployment. For manual start of the backend in CMD, `set "QR_PUBLIC_URL=http://127.0.0.1:5173"` then `.venv\Scripts\python.exe server.py`; use `npm run dev --prefix frontend` in a second terminal.

SQLite automatically creates `data/contacts.sqlite3`. It contains private test account data; never commit it. Use fictional test data. The built and dev modes share this local DB. To enable demo accounts use a separate `QR_DB` and `QR_DEMO=1` in a manually configured local server, not in public staging.

## Tests and PWA installation

From root:

```cmd
.venv\Scripts\python.exe -m pytest -q
npm test
npm run test:react-model
npm run build --prefix frontend
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe tests\react_smoke.py
```

`npm test` runs retained baseline JS tests, not React component/browser tests. The model tests exercise new TS logic. `react_smoke.py` starts an isolated server against a temporary demo database. It needs the frontend build. For manual install/offline testing, stop both dev processes (Ctrl+C), then run `start-built.cmd` and open http://127.0.0.1:8000. Production build includes a generated service worker; dev server deliberately does not register one. Check manifest, service worker and Lighthouse in Chrome DevTools. Private API responses are not cached by the service worker. Offline navigation displays a reconnect screen; no offline private contact edits.

## Code organization

- `frontend/src/` React application (`components`, `features`, `lib`, styles).
- `frontend/public/` manifest, app icons and offline fallback.
- `frontend/scripts/` static-only service worker build generator.
- `backend/` retained API, migrations, database, authentication and security.
- `tests/` API and legacy frontend tests, React model tests, browser smoke.
- `docs/` architecture, security, API and Preflight criteria; older docs refer to retained baseline and are not the setup instructions for this alpha.
- `.github/workflows/ci.yml` CI builds and runs tests on GitHub.
- `frontend/legacy.html` and previous JS modules are retained for baseline regression tests only. Use React via Vite or explicit built mode, not the raw legacy backend page.

## GitHub

If cloned from the supplied bundle, the history and release tag are included. `git status`, `git log --oneline -5`. Create a new **empty private** GitHub repository named `qr-contact`. Do not initialize README, .gitignore or license. Replace `YOUR_USERNAME`:

```cmd
git remote set-url origin https://github.com/YOUR_USERNAME/qr-contact.git
git config user.name "Your Name"
git config user.email "your-email@example.com"
git add frontend/package-lock.json
git commit -m "build: lock React frontend dependencies"
git push -u origin main
git push origin --tags
```

If using the ZIP (without .git), initialize Git with `git init -b main`, configure your identity, `git add .`, `git commit -m "chore: initialize QR Contact React alpha"`, then `git remote add origin https://github.com/YOUR_USERNAME/qr-contact.git`. Do not add database, node_modules, build or .venv. Inspect `git status` before committing. After lockfile creation, use `npm ci --prefix frontend` for repeatable installations and update CI accordingly.

## Cloud hosting: not yet ready

Keep local while validating. Next release: FastAPI + SQLAlchemy + Alembic + PostgreSQL; migrate SQL, add production authentication and deployment configuration; then Supabase Sydney database, managed HTTPS application hosting and isolated staging. Current `server.py` is a development server; do not expose it directly. No cloud credentials or accounts are required now. See `docs/SECURITY.md` and `docs/PREFLIGHT.md` for release gates. The actual Preflight rubric was not available; its approval remains pending.
