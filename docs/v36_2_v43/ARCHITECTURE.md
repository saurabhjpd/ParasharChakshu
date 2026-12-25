# ParasharChakshu V36.2–V43 Architecture

## Overview
ParasharChakshu separates deterministic astronomical calculation (`astrocore`), classical source & executable rule storage (`knowledge` + PostgreSQL `parashar_knowledge`), evidence-based decision synthesis (`decision_intelligence`), and bilingual presentation (`reports`, `api`, `web`).

```text
Birth Input (local civil time, lat, lon, zone)
  └─> astrocore (Swiss-free ephemeris, D1-D60 Shodashvargas, Shadbala, 5-level Vimshottari)
        └─> pg_backend_bridge (KNOWLEDGE_BACKEND=json|postgres|shadow, release-pinned)
              ├─> bphs_dasha_loader (171 passages)
              ├─> dasha_clause_evaluator (262 clauses, 9 planets)
              ├─> classical_v9_v11 (583 bhava/house-lord/yoga/cancellation/strength/aspect/relationship clauses)
              ├─> classical_engine.loader (394 V29-V35 canonical rules, 30 unsupported preserved)
              └─> universal_condition_engine (3-valued ALL/ANY/NOT, Kahn topo sort)
                    └─> evidence_graph_v41 (9 conflict types, duplicate suppression)
                          └─> decision_intelligence (15 domains, 20 events)
                                └─> hindi_prediction_glossary (23 terms) + API + PDF
```

## Runtime Backend Modes
- `KNOWLEDGE_BACKEND=json`: file-based loaders (legacy default).
- `KNOWLEDGE_BACKEND=postgres`: exclusively reads PostgreSQL `parashar_knowledge` pinned to `PC_KNOWLEDGE_RELEASE_ID` (default `v36.0.0`). Fails loudly on DB/release errors; never silently falls back to JSON.
- `KNOWLEDGE_BACKEND=shadow`: executes JSON as authoritative response while recording diffs against PostgreSQL.

## Non-Negotiable Safety Properties
1. Scoring eligibility CHECK constraint `ck_rules_scoring_requires_approval` prevents any unapproved rule (`expert_review_status <> 'APPROVED'`) from affecting predictive scores.
2. All 30 `UNSUPPORTED_LEGACY` rules remain preserved verbatim and evaluate to `UNSUPPORTED` (never silently dropped or coerced to `MATCH`).
3. Canonical release `v36.0.0` is immutable; experimental/successor rules must be published as new release codes.
