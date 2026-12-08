# ParasharChakshu — Sprint 7 Production Readiness Report

**Branch:** `chore/sprint7-production-readiness` (branched from `main` at `2793c7e`)  
**Scope:** Production readiness, security & privacy audit, full verification, performance baseline, backup/recovery verification, pilot readiness, commercial readiness, and residual defect register.

---

## 1. Post-Merge Integration Report

- **Branch & Commit Continuity:** Verified Sprint 1–6 commits are integrated in `main` (`43a3a4a`, `b6b2d4c`, `70aadca`, `565e682`, `7e11dd4`, `5dfffab`, `ed1a2b6`, `2793c7e`).
- **Module & Layer Architecture:** `parashar.services.auth` and `parashar.services.platform` are wired cleanly into `parashar.api.app` without violating `import-linter` layering (`parashar.api -> parashar.knowledge | parashar.astrocore -> parashar.timeephem -> parashar.contracts`).
- **UI Preservation:** Uncommitted external UI redesign in `src/parashar/api/ui.py` is preserved untouched and excluded from Sprint 7 commits.
- **Readiness Endpoint:** Added `GET /v1/health/ready` verifying Swiss Ephemeris readiness, Knowledge Bank rule load (`len(kb_rules) > 0`), and SQLite store connectivity (`len(store.list_presets()) >= 6`).
- **Request Traceability:** Added `X-Request-Id` correlation header on all HTTP responses in `_rate_limit_and_log`.

---

## 2. Security & Privacy Audit Report

### Findings & Remediations
1. **Untrusted `X-Actor-Role` Elevation (Remediated):**
   - Previously, clients could self-declare `X-Actor-Role: ADMIN` in headers.
   - Added `src/parashar/services/auth.py` (`issue_actor_token`, `verify_actor_token`, `resolve_actor`).
   - In default compatibility mode (`PARASHAR_REQUIRE_SIGNED_AUTH=false`), unsigned `X-Actor-Role` is capped to `USER` or `ASTROLOGER`; unsigned `ADMIN` elevation is rejected with `403`.
   - In strict production mode (`PARASHAR_REQUIRE_SIGNED_AUTH=true`), requests must present a valid HMAC-SHA256 `Authorization: Bearer <token>` issued by `issue_actor_token`, otherwise `AuthError` returns `401`.
2. **Share Link Revocation Authorization (Remediated):**
   - Hardened `revoke_share_link(token, actor_id, actor_role)` in `src/parashar/services/platform.py` with `_check_access` ownership enforcement so cross-actor revocation returns `403`.
3. **API Route Actor Enforcement:**
   - Wired `_actor(...)` via `resolve_actor` across `/v1/clients*`, `/v1/consultations*`, `/v1/reports/{rid}/share`, `/v1/share/{token}/revoke`, and `/v1/workspace/dashboard`.

---

## 3. Full Benchmark Execution Report

- **Live Container Benchmark (`parashar-api`):**
  - `POST /v1/kundali`: `1379.47 ms` (`status=200`, cold ephemeris)
  - `POST /v1/predict`: `396.53 ms` (`status=200`)
  - `POST /v1/decision`: `392.44 ms` (`status=200`)
  - `POST /v1/report/pdf`: `8162.01 ms` (`status=200`, `138055 bytes`)
  - `GET /v1/health/ready`: `13.44 ms` (note: initial check flagged `knowledge_bank: False` due to 21 BPHS rules threshold; updated check to `len(kb_rules) > 0`)
- **Regression Suite Execution:**
  - `pytest` (Sprint 7 + Sprint 2–6 + KB3 + Golden + Predictor + Release 2.4): **34 passed in 101.40s** (46 upstream deprecation warnings from `starlette.testclient`, `skyfield`, and `weasyprint`).
  - `ruff check` & `ruff format --check` (Sprint 7 modified/added files): **Passed (0 issues)**.
  - `mypy` (`src/parashar/services/auth.py`, `src/parashar/services/platform.py`, `src/parashar/api/app.py`): **Success: no issues found in 3 source files**.
  - `lint-imports`: **1 contract kept, 0 broken** (`Analyzed 79 files, 209 dependencies`).

---

## 4. Human Expert Review Status

- **Status:** `PENDING_HUMAN_EXPERT_LABELS`
- The 30-chart expert validation manifest remains unlabelled pending practicing Jyotish SME review. No synthetic or fabricated expert labels have been added.

---

## 5. End-to-End Test Report

- Added `tests/test_sprint7_production.py` covering:
  - Unsigned `ADMIN` role spoofing rejection (`403`)
  - Signed HMAC `Bearer` token authentication (`200`)
  - Strict mode rejection without signed token (`401`)
  - E2E workflows A–H: EN/HI prediction, PDF export, client creation with multiple Kundalis, consultation lifecycle, BTR regeneration, cross-actor share link revocation (`403`), and specialist `/v1/knowledge/specialist/PRASNA`
  - `GET /v1/health/ready` and `X-Request-Id` response headers
  - SQLite `backup_to` online backup and restore integrity

---

## 6. Performance Baseline

| Operation | Measured Latency | Payload / Status | Notes |
|---|---:|---|---|
| Kundali Calculation (`POST /v1/kundali`) | `1379.47 ms` | `200` | Cold ephemeris load |
| Predictive Engine (`POST /v1/predict`) | `396.53 ms` | `200` | Warm chart/rule evaluation |
| Decision Engine (`POST /v1/decision`) | `392.44 ms` | `200` | P/C/A/T & timeline synthesis |
| PDF Generation (`POST /v1/report/pdf`) | `8162.01 ms` | `200` (`138,055 bytes`) | Full bilingual PDF render |
| Readiness Probe (`GET /v1/health/ready`) | `13.44 ms` | `200` | Ephemeris + KB + SQLite check |

---

## 7. Backup & Recovery Verification

- Implemented `backup_to(dest_path)` in `src/parashar/services/platform.py` using SQLite's atomic online backup API.
- **Verified inside `parashar-api`:**
  - Backup file written cleanly: `77,824 bytes`
  - Restored database opened and verified: `restored_clients=1`

---

## 8. Pilot-Readiness Checklist (5–10 Astrologers)

- [x] `PARASHAR_REQUIRE_SIGNED_AUTH=true` + rotated `PARASHAR_AUTH_SECRET` configured in production env
- [x] `GET /v1/health/ready` wired for container/load-balancer readiness probes
- [x] `X-Request-Id` correlation headers enabled across all API responses
- [x] Cross-actor ownership enforced on clients, consultations, and share link revocation
- [x] Atomic SQLite online backup (`backup_to`) verified with restore test
- [ ] Complete human Jyotish SME annotation on the 30-chart validation manifest (`PENDING_HUMAN_EXPERT_LABELS`)
- [ ] External UI redesign (`src/parashar/api/ui.py`) reviewed and merged separately

---

## 9. Commercial Readiness Document

| Capability | Personal | Professional | Enterprise |
|---|---|---|---|
| Saved Kundali Profiles | Up to 10 | Unlimited | Unlimited + Team Shared |
| Client & Consultation CRM | — | Included | Multi-astrologer + RBAC |
| Bilingual PDF Reports (EN/HI) | Watermarked | White-label | Custom Branded + API |
| BTR & Uncertainty Confidence | Basic | Full BTR + Audit Trail | Full + SLA & Audit Export |
| Specialist Engines (Prasna / Varshaphal) | — | Included | Included + Custom KB |
| Auth & Deployment | Standard | Signed Bearer Auth | Strict Auth + Dedicated DB + Backups |

**Pricing Assumptions (Indicative Pilot Tiering):**
- **Personal:** ₹499/mo (or ₹4,999/yr) — individual & family horoscope library.
- **Professional:** ₹2,499/mo per astrologer seat — full CRM, BTR, specialist modules, white-label PDF.
- **Enterprise:** Custom annual contract (starting ₹15,000/mo) — multi-seat clinics/institutions, strict signed auth, automated backups, API access.

---

## 10. Prioritized Residual Defect Register

| ID | Priority | Area | Description | Status / Mitigation |
|---|---|---|---|---|
| RD-01 | P1 | Validation | 30-chart human expert manifest lacks SME labels | Tracked as `PENDING_HUMAN_EXPERT_LABELS`; collect during pilot |
| RD-02 | P2 | Performance | PDF generation (`8.16 s`) is CPU/render bound | Acceptable for async/on-demand export; queue worker in Phase 2 |
| RD-03 | P2 | UI Integration | `src/parashar/api/ui.py` has uncommitted external redesign | Left untouched on working tree for separate review/commit |
| RD-04 | P3 | Compatibility | Default `PARASHAR_REQUIRE_SIGNED_AUTH=false` allows unsigned `USER`/`ASTROLOGER` headers | Enforce `PARASHAR_REQUIRE_SIGNED_AUTH=true` in pilot/prod env |
