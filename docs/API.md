# API contract — /api/v1

Same origin. JSON request and response except QR PNG, vCard, static files and JSON attachment. Authentication uses `qr_session` HttpOnly cookie. Every POST requires `Content-Type: application/json` and `X-QR-Request: 1`; if Origin is present it must equal `QR_PUBLIC_URL`. No CORS. Date format `YYYY-MM-DD`. For private endpoints a valid session is required. Example:

```bash
curl -c cookies.txt -H 'Content-Type: application/json' -H 'X-QR-Request: 1' \
  -d '{"name":"Alex","email":"alex@example.test","password":"TestPass123!"}' \
  http://127.0.0.1:8000/api/v1/register
curl -b cookies.txt http://127.0.0.1:8000/api/v1/state
```

Delete the local cookie jar after testing; never commit it.

| Method | Route (prefix `/api/v1`) | Access | Payload / output |
|---|---|---|---|
| GET | `/health` | public | status and version |
| GET | `/config` | public | demo flag |
| POST | `/register` | public | name, email, password; sets session |
| POST | `/login` | public | email, password; sets session |
| POST | `/logout` | private | `{}`; revokes session |
| GET | `/state` | private | workspace snapshot |
| GET | `/export` | private | same snapshot, downloadable JSON |
| POST | `/profile` | private | full profile fields, design, sharing and publication |
| POST | `/contact` | private | optional id; name, job, company, email, phone, website, location, bio, tag; linked contact may edit tag only |
| POST | `/connect` | private | token; save published profile, idempotent by linked user |
| POST | `/event` | private | optional id, name, day, location, notes |
| POST | `/meeting` | private | optional id, cid, optional eid, day, location, notes |
| POST | `/delete` | private | type (`contact`, `event`, `meeting`), id |
| POST | `/rotate-link` | private | `{}`; generates a new public token |
| POST | `/delete-account` | private | password; deletes own account and shared profile |
| GET | `/public/{token}` | public | selected published fields, design and token |
| GET | `/qr/{token}` | public | PNG encoding canonical public profile URL |
| GET | `/vcard/{token}` | public | downloadable vCard 3.0 snapshot |

Mutations except auth/logout/deletion return the refreshed workspace snapshot: `{profile,token,shareUrl,contacts,events,meetings}`. Profile fields `name,job,company,email,phone,website,location,bio`; `color` and `accent` are hex RGB; `layout` one of classic/minimal/bold; `shared` array of field names; `published` boolean. `name` is always shared when a card is published. Full profile save replaces previous profile, so send the entire desired profile. Contact entries include `id,details,tag,created,linked,live`. Events and meetings include owner ID and private record fields.

Errors: `{ "error": "human-readable message" }`; 400 invalid request, 401 unauthenticated/invalid credentials, 403 rejected origin/password, 404 missing/inaccessible resource, 409 duplicate registration, 413 invalid body length, 415 wrong content type, 429 auth rate limit, 500 storage error. Requests are capped at 100 KB. Not a fully generated OpenAPI SDK yet; schema validation and REST resource/pagination redesign are planned before public API release.
