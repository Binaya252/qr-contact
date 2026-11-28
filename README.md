# QR Contact — working MVP

Mobile-first web application with a Python/SQLite backend. Local prototype, not a hosted SaaS.

## Start locally
1. Install Python 3.10+ if needed.
2. Extract the ZIP and open a terminal inside the `qr-contact-mvp` folder.
3. Run `python -m pip install -r requirements.txt` (use `python3` if necessary).
4. Run `python server.py`.
5. Visit http://127.0.0.1:8000 in your browser. Choose **Enter Alex’s demo**, or create an account.

The SQLite database is created automatically in this folder. Stop the server with Ctrl+C. To reset data, stop the server and delete `contacts.sqlite3` (this deletes any data you entered).

## Demo accounts
- Alex: `demo@qrcontact.test` / `Demo1234!`
- Jordan: `jordan@qrcontact.test` / `Demo1234!`

All sample contacts are fictional. Do not enter sensitive real data into this prototype.

## Test the living contact workflow
1. Open Alex’s demo in your main browser. In Contacts, Jordan Lee is already a linked contact.
2. Open a separate browser profile or incognito window at the same address. Sign in as Jordan.
3. Under My card, change Jordan’s job title, company or website. Ensure the relevant field-sharing permission and Publish are enabled, then save.
4. Back in Alex’s browser, open Contacts and press Refresh. Jordan’s changed details appear on retrieval. Private meeting notes and tags stay intact.
5. Link another account by publishing its profile, opening Share QR, copying its URL and pasting into Connect by link in Alex’s Contacts. A recipient may also visit the public card, download a vCard, or sign in and save the live contact.

## Included
- Account registration, login/logout, persistent SQLite storage.
- Editable digital card, 3 layouts, card/accent colours, professional and personal details.
- Selective field sharing and publish/unpublish; random public profile URL.
- Actual QR PNG for published URL and downloadable vCard.
- Manual and one-way linked live contacts, private tags and search across meeting details.
- Private event groups, multiple meeting records per contact, date, manually entered location and notes.
- Responsive mobile and desktop UI. Refresh/focus fetches latest shared profile; no push updates.

## Local limitations and production work
- QR to 127.0.0.1 works only on server device. For trusted LAN testing set `QR_HOST=0.0.0.0` and `QR_PUBLIC_URL=http://YOUR-LAN-IP:8000`, and use the LAN URL on all devices. Firewall/network settings may be required. Do not expose this development server to the internet. Production needs HTTPS, hardened server, domain, production database and monitoring.
- New accounts start unpublished with restricted shared fields. Publishing enables anyone with the random link to see selected fields. Live contacts are one-way; no mutual approval. Revoking publication hides linked details, not downloaded copies. Events are private folders, not shared attendee spaces.
- Password hashes use PBKDF2; session cookies are HttpOnly/SameSite, and user-owned queries are scoped by account. This is not a security audit. Production requires rate limiting, email verification, recovery, session cleanup, stronger CSRF/security headers, abuse prevention, backups, data deletion/export, privacy review and removal of demo credentials.
- No camera OCR, in-app camera QR scanning, NFC, native apps, payments, AI, GPS capture, drag-and-drop editor, image uploads, CRM integration or public event registration. Phone cameras can scan the QR; meeting locations are typed manually.
- Australian launch requires privacy/compliance and hosting decisions, usability testing, pricing validation and accessibility testing. No claim of regulatory compliance is made.

## Configuration
`PORT` (default 8000), `QR_HOST` (default 127.0.0.1), `QR_DB` (default contacts.sqlite3), `QR_PUBLIC_URL` (canonical QR URL), `QR_SECURE_COOKIE=1` (only with HTTPS). On Windows PowerShell use `$env:PORT='8000'`; on macOS/Linux use `PORT=8000 python server.py`.
