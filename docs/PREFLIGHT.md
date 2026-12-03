# Preflight release gate — v0.2.1

Status: **local regression checks passed; external Preflight and release readiness NOT certified.**
The owner's separate Preflight app/rubric was not available to this project. The following is an interim checklist, not a reproduction of its scoring algorithm. Replace or extend it when the actual rubric is supplied.

## Evidence for this release

| Gate | Result | Evidence |
|---|---|---|
| Core API/auth/ownership/privacy regressions | PASS | `python -m pytest -q`: 6 passed |
| UI rendering, escaping and search | PASS | Node suite: 8 tests passed in total |
| Custom card foreground contrast | PASS (algorithm only) | 4,096 sampled RGB backgrounds; selected black or white >= 4.5:1; light background and dark accent regression |
| PWA manifest and icon dimensions | PASS (static) | Node suite validates assets, icon dimensions and static cache entries |
| JS syntax | PASS | `npm run check` checks all frontend JS files |
| Responsive layouts and overflow | PENDING | Playwright viewport checks at 320, 390, 768 and 1440 px added; not executed successfully |
| Actual browser workflows and service worker | BLOCKED locally | Playwright-managed Chromium missing; separate system Chromium navigation probe returned ERR_BLOCKED_BY_ADMINISTRATOR |
| Design distinctiveness and visual polish | PENDING | Human review of screenshots from actual build |
| WCAG accessibility | PENDING | Automated axe scan plus manual keyboard and screen reader tests; contrast algorithm test is not WCAG conformance |
| Performance | PENDING | Lighthouse on HTTPS staging; target >=90 performance, accessibility, best practices; measure actual mobile LCP <=2.5s, INP <=200ms, CLS <=0.1 at p75 when field data exists |
| Mobile install / offline / updates | PENDING | Test Android Chrome and iOS Safari home screen; confirm no private API responses in Cache Storage |
| Security and privacy review | PENDING | Verify production HTTPS, session lifecycle, rate limits, auth recovery, database backups, dependency scans and Australian privacy obligations |
| External Preflight result | PENDING | Run the owner's tool against staging or an accepted source artifact; save genuine report and fix findings |

## Design review rubric (interim)

- Intentional brand: restrained colour palette, typography, consistent controls and iconography; avoid decorative gradients, generic marketing copy, unnecessary card grids and placeholder statistics.
- Task-first UX: first-time account creation, create/publish card, share QR/link, save a contact, find by meeting context, record a meeting, edit privacy and delete/export account.
- Consistent states: no-data, loading, validation, expired sessions, offline, inaccessible public card and destructive actions. Do not expose seeded demo accounts in production.
- Responsive layout: no horizontal overflow or obstructed controls; readable long names, email addresses and private tags; real mobile Safari/Chrome and desktop checks.
- Accessibility: WCAG 2.2 AA as a target, semantic headings/labels, keyboard focus, screen reader names, contrast, reduced motion, accessible error feedback. No conformance claim until audited.
- Trust: no invented testimonials, fake usage numbers or misleading controls; clear private/public boundaries and accurate functionality descriptions.

## Release process

1. Run `python -m pytest -q`, `npm test`, `npm run check`.
2. Install browser runner: `python -m pip install playwright==1.57.0`, `python -m playwright install chromium`, then `python tests/browser_smoke.py`. CI is configured to run this workflow; CI has not yet run remotely.
3. Deploy a private HTTPS staging instance using synthetic accounts only. The current development server is not production-ready; do not expose it directly to the internet.
4. Run accessibility, security, visual and performance checks; test actual devices. Save screenshots and reports by release tag.
5. Run actual Preflight using its supported input. Record score, findings, tool version, tested URL/build commit, date, and proof of retest. Do not represent self-assessment as an external pass.
6. Resolve blocking findings before release; retain evidence with the tagged build. Treat missing evidence as pending, never as a pass.

## Design changes in this patch

Retained the existing brand palette, removed decorative card ornament/shadow, strengthened typographic hierarchy and muted colour, added clear empty-state actions, mobile touch targets, wrapping, focus handling, reduced-motion styles and login progress. The digital-card designer computes black/white foreground contrast; minimal cards fall back to dark text if the selected colour is too light. Real visual/browser verification remains necessary.

## React alpha migration gate (v0.3.0-alpha.1)
Use `npm run test:react-model`, `npm run build --prefix frontend` and `python tests/react_smoke.py` (after installing Playwright and Chromium). Review the actual built React UI on 320, 390, 768 and 1440 px widths. Audit public card, auth, workspace, card studio, contact/event dialogs, keyboard and screen-reader flow. Check that service-worker caches contain no private API responses, and that offline navigation and update installation work. Obtain the actual Preflight assessment after restricted staging is available; no pass or score is claimed for this alpha. Dependency installation, typecheck and full browser/device validation are blocked in the preparation environment. Do not release publicly until the remaining gates pass.
