# QR Contact — PWA v0.2.1

**Development alpha.** Create a digital card, save live contacts, and remember where you met. This release refactors the previous MVP into an installable, mobile-first Progressive Web App (PWA). It is a working local application, not a deployed or audited production service.

## Start in five minutes

Requirements: Python 3.11+ (tested on 3.13), modern browser; Node.js 20+ only for frontend development/tests. There is no npm build step or frontend dependency install.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell alternative: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python server.py
```

Open **http://127.0.0.1:8000**. Create an account; new cards are private by default. The default database is `data/contacts.sqlite3`; migrations run at startup. Stop the server with Ctrl+C. Do not expose this server to the public internet.

### Optional sample workspace

Use a separate development database so real registrations are never mixed with sample data. On macOS/Linux:

```bash
QR_DEMO=1 QR_DB=data/demo.sqlite3 python server.py
```

On PowerShell:

```powershell
$env:QR_DEMO='1'; $env:QR_DB='data/demo.sqlite3'; python server.py
```

Demo mode is disabled by default. Use fictional Alex and Jordan profiles only. Alex: `demo@qrcontact.test`; Jordan: `jordan@qrcontact.test`; password for both: `Demo1234!`. Demo seeding happens only on an empty database. Never enable demo mode on an internet-facing environment; a seeded database remains seeded even if the flag is later switched off.

### Install the PWA

- Chrome/Edge desktop or Android: use the **Install app** prompt if offered, or the browser's install menu.
- iOS: open the HTTPS-hosted application in Safari, tap Share, then Add to Home Screen.
- Service workers require HTTPS or a browser-recognized loopback origin. Plain HTTP on a LAN IP does not provide the full PWA experience. QR links must resolve to a server reachable by the recipient, so the default localhost QR is for same-device testing only.
- Offline: the service worker caches application assets only. Offline navigation shows a dedicated reconnect screen. Existing open tabs may still display information already loaded in memory; API requests fail clearly. No account data, public card responses, QR images or writes are cached/queued. Reconnect to read or change records.

## Core workflows

1. Register, open My card, edit identity and design, choose shared fields and publish.
2. Share the actual QR code, URL or phone contact file; the public card requires no account. Native sharing is available where the browser supports it.
3. Sign in as another user and save the public card as a live contact (or paste its link under Contacts). The connection is one-way and follows fields published by the profile owner. The owner's updated job, phone, website etc. appear on refresh; notes remain private. A downloaded vCard is a snapshot, not a live sync.
4. Add manual contacts, private tags, events, meeting dates/locations and private notes. Search across people, companies, event names and notes. Events are private groups, not ticketing or public event spaces.
5. In Settings, export your data, rotate a public link, or confirm account deletion using your password. Rotating the link invalidates old QR codes but retains existing linked contacts. Deletion removes the account's own data and shared profile; other users' independent private meeting history is retained under a `Deleted profile` placeholder.

## Source layout

```
qr-contact-pwa/
  frontend/
    components/      reusable cards, fields, contact rows, primitives
    views/           overview, card studio, contacts, events, meetings, timeline
    assets/          PWA icons
    app.js           controller, UI state, dialogs and actions
    api.js           same-origin API client
    pwa.js           installation and update lifecycle
    sw.js            versioned static-only service worker
    manifest.webmanifest
    index.html / offline.html / style.css
  backend/
    config.py        runtime configuration
    database.py      connection lifecycle, migration runner, optional demo data
    profiles.py      profile filtering, vCard serialization
    security.py      hashing, cookie policy, bounded rate limiter
    api.py           HTTP routing and owner-scoped business operations
    migrations/      ordered SQL migrations
  tests/             HTTP integration, JS component and optional browser smoke
  docs/              API, architecture, security, product roadmap
  .github/workflows/ automated checks on push and pull request
  server.py          local development entrypoint
```

## Test and contribute

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
npm test
npm run check
```

Optional browser tests: `python -m pip install playwright`, `python -m playwright install chromium`, then `python tests/browser_smoke.py`. Uses a fresh temporary database and localhost. Browser navigation was blocked by the authoring environment, so this optional test has not been executed successfully there; see `docs/RELEASE.md`.

Git: the separate `.bundle` contains full commit history and release tag. Clone it with `git clone QR-Contact-PWA-v0.2.1.bundle qr-contact-pwa`. The ZIP is a plain source snapshot without `.git`. Create a feature branch (`git switch -c feat/example`), make small commits, run tests and open a pull request after connecting your own remote. No remote has been configured or pushed.

## Runtime configuration

| Variable | Default | Purpose |
|---|---|---|
| `QR_HOST` | `127.0.0.1` | Bind address (local development only) |
| `PORT` | `8000` | Local listening port |
| `QR_PUBLIC_URL` | `http://127.0.0.1:<PORT>` | Canonical public origin used for QR links and origin validation |
| `QR_DB` | `data/contacts.sqlite3` | SQLite file path |
| `QR_DEMO` | `0` | Explicit local demo seeding |
| `QR_SECURE_COOKIE` | Auto for HTTPS | Adds Secure cookie attribute; requires HTTPS |

## Before any public beta

Production HTTP server/hosting, HTTPS, PostgreSQL migration, rate limiting at ingress and account level, email verification/password recovery, operational monitoring, backup/restore drills, dependency scanning, security and privacy review, accessibility/device testing and data retention policies are required. See [security](docs/SECURITY.md), [architecture](docs/ARCHITECTURE.md), [API](docs/API.md) and [roadmap](docs/ROADMAP.md).

## Preflight quality gate

See [docs/PREFLIGHT.md](docs/PREFLIGHT.md) for the interim quality rubric, evidence and unresolved release gates. v0.2.1 passes local API and frontend regression tests; external Preflight, visual/browser, accessibility, production security and performance checks are not yet certified.
