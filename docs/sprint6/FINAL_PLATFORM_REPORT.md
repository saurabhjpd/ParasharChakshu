# ParasharChakshu — Sprints 3–6 Final Platform Report

**Branch:** `feat/sprints-3-to-6-platform` (branched from `43a3a4a`)  
**Date:** 2026-12-08

---

## 1. Architecture Overview

```text
parashar.api (FastAPI thin routes, PDF, LibraryStore, UI)
  ├── parashar.decision_intelligence (intent, evidence_planner, evaluator, response_builder, conversation)
  ├── parashar.services (PlatformService: clients, consultations, share_links, access_audit_logs)
  ├── parashar.knowledge (schema, corpus, ranker, judgement, specialist_engine, 513 rules, sources.json)
  └── parashar.astrocore (kundali, strength, evidence, graha/bhava/dasha/varga_concordance, domain_judgement, evidence_graph, prasna, varshaphal)
        └── parashar.timeephem (Skyfield DE440s, geocoding, timeconv)
              └── parashar.contracts (ports, models, zodiac, panchang)
```

- **Import-Linter Contract:** `parashar.api -> parashar.knowledge | parashar.astrocore -> parashar.timeephem -> parashar.contracts` (`0 broken`).

---

## 2. API Endpoints Summary

- **Decision Intelligence (Sprint 5):** `POST /v1/decision/investigate` (`simple | detailed | scholar`), `POST /v1/decision/chat` (session-based grounded assistant).
- **Client & Consultation Platform (Sprint 6):** `GET/POST /v1/clients`, `GET/PATCH /v1/clients/{cid}`, `GET/POST /v1/consultations`, `GET/PATCH /v1/consultations/{con_id}`, `POST /v1/reports/{rid}/share`, `GET /v1/share/{token}`, `POST /v1/share/{token}/revoke`, `GET /v1/workspace/dashboard`.
- **Kundali & Report Library:** `GET/POST /v1/library/kundalis`, `GET/PATCH/DELETE /v1/library/kundalis/{kid}`, `POST /v1/library/kundalis/{kid}/duplicate`, `POST /v1/library/kundalis/compare`, `GET/POST /v1/library/reports`, `POST /v1/library/reports/{rid}/edit-editorial`, `POST /v1/library/reports/{rid}/regenerate`, `GET /v1/library/reports/{rid}/pdf`, `GET /v1/reports/verify/{rid}`, `GET/POST /v1/library/presets`.

---

## 3. Data Model & Migration Plan

- **SQLite (`PARASHAR_DB_PATH`, default `/tmp/parashar_library.db`):**
  - `kundalis`, `reports`, `report_versions`, `pdf_presets` (`LibraryStore`)
  - `clients`, `consultations`, `share_links`, `access_audit_logs` (`PlatformService`)
- **Migration:** `CREATE TABLE IF NOT EXISTS` initializes all 8 tables idempotently on startup; migrating to PostgreSQL requires swapping the `sqlite3.connect` wrapper in `library.py` / `platform.py` for SQLAlchemy/psycopg.

---

## 4. Security & Privacy Report

- **Client-Data Isolation:** `X-Actor-Id` & `X-Actor-Role` headers enforce ownership checks (`created_by` / `assigned_astrologer`) on `clients` and `consultations` (`403 ACCESS_DENIED` on unauthorized access).
- **Audit Logging:** Every read/access attempt is logged in `access_audit_logs` without storing sensitive birth coordinates or PII in application logs.
- **Share Links:** Time-limited (`expires_at`) and revocable (`410 SHARE_UNAVAILABLE` when expired or revoked).
- **R-03 Guardrails:** Medical, mortality/lifespan, and pregnancy questions are intercepted by `intent_classifier.py` and redirected safely.

---

## 5. Deployment Instructions & Remaining Limitations

- **Deploy:** `docker compose up -d --build` (set `PARASHAR_DB_PATH=/app/data/parashar.db` with a persistent Docker volume in production).
- **Remaining External/Human Limitations:**
  1. **Human SME Blind Labels (`T12`):** 30-chart Golden Benchmark awaits 3 human astrologer blind reviews (`PENDING_HUMAN_EXPERT_LABELS`); P/C/A/T calibration weights are uncalibrated baseline until real labels arrive.
  2. **Ecliptic Latitude in `Graha Yuddha`:** `kundali.py` currently uses Surya Siddhanta brightness order fallback when ecliptic latitude is absent.
  3. **Uncommitted External UI Redesign:** `src/parashar/api/ui.py` has uncommitted local changes from another contributor and was preserved untouched.
