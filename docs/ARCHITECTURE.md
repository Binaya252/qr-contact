# Architecture decisions — v0.2.0

## System boundary

```
Mobile / desktop browser, installed PWA, public card visitor
       | HTML + native ES modules / CSS
       | same-origin HTTPS (localhost HTTP in dev)
       v
 /api/v1/* -> HTTP handler -> profile / security / database modules
       |                    |
       |                    -> QR PNG / vCard
       v
 SQLite + SQL migrations (local development)
```

Frontend is dependency-free native ES modules. The existing MVP's design and data model were retained to minimize rewrite risk. Presentation is decomposed into feature views and reusable rendering functions; the controller handles event delegation, modal forms, state refresh and navigation. API responses are the source of truth. UI state is in memory, not local storage. The server resolves live profiles at read time, with no background sync or push notifications. Public cards are link-accessible with explicitly selected fields. Link rotation changes access tokens, not connected user IDs.

Data tables: `users` (account, password hash, profile JSON, public token), `sessions` (hashed token, owner, expiry), `contacts` (owner, optional linked user, manual details, tag), `events` (owner, date/location/notes), `meetings` (owner, contact, optional event, date/location/notes), `schema_migrations`. Unique owner/linked user prevents duplicate live contacts; foreign keys protect references. Ownership is checked on every private mutation. Migrations are ordered, transactional and tracked; use a backup for old MVP migration, and expect sessions to be invalidated by token hashing.

## PWA lifecycle

Manifest declares standalone display, icons, scope and start URL. Static shell is precached in versioned Cache Storage; `/api/` requests and non-GET requests bypass the worker. Navigation fetches network-first with an offline page fallback. An update is offered when a new worker is waiting; user confirmation triggers activation and reload. Bump the shell cache version for every release that changes any shell asset and include new asset paths. No sensitive API responses are intentionally cached. Browser memory and downloaded files are outside service-worker control.

## Production direction (not yet implemented)

Retain same-origin architecture and explicit API version. Migrate routing to an established ASGI/WSGI web framework, use a production HTTP server behind TLS and a managed PostgreSQL database, add durable sessions/rate limits, job queue for asynchronous work, secrets management and observability. Deploy to an Australian region if commercially appropriate after legal review; keep staging and production separate. Native PWA device support is sufficient for initial product-market validation. Evaluate offline encrypted records only after defining threat model, synchronization conflict rules, device revocation and UX.

## Decisions requiring confirmation

- PWA first; no native app-store distribution in this release.
- One card per account; three layouts, custom colours, no image uploads or drag-and-drop editor yet.
- Live contacts are one-way, based on published fields; mutual approval is a later feature.
- Event spaces and manually entered meeting locations are private. No GPS permission, public attendees or ticketing.
- Free-first product validation; no payments or advertising yet.
