# Predictive Engine Architecture — ParasharChakshu

## 1. End-to-End Flow

```text
Birth Details (Local Time + Coordinates + IANA Zone)
      ↓
Astronomical Core (Swiss Ephemeris / DE440s, Lahiri / user ayanamsa, True/Mean node)
      ↓
Active Instant (as_of_utc) + Birth-Time Stability Gate (calculate_stability)
      ↓
Vimshottari MD → AD → PD (81 MD–AD pairs + 729 MD–AD–PD timing paths)
      ↓
Universal 9-Graha Condition Evaluator (_checks: 30+ Jyotish conditions, UNKNOWN preserved)
      ↓
Unified Predictive Matching Matrix (matrix.py: Dasha-Phala + Classical + BPHS Waves)
      ↓
Conflict-Preserving 15-Domain Synthesis (domain_judgement.py)
      ↓
Bilingual EN/HI Output (Web API / JSON / CSV / XLSX / PDF)
```

## 2. Core Modules

| Layer | File | Responsibility |
|---|---|---|
| Knowledge Data | `src/parashar/knowledge/dasha_phala.py` | 81 MD–AD pairs (`2` `BOOK_PASSAGE_UNVERIFIED` + `79` `DERIVED_CLASSICAL`) + `729` MD–AD–PD paths |
| Condition Evaluator | `src/parashar/decision_intelligence/dasha_phala.py` | Universal 9-graha `_checks()`, `match_passages(..., pd=...)`, `dasha_reading()` |
| Matrix Engine | `src/parashar/decision_intelligence/matrix.py` | Evaluates `all`/`any`/`not`/`in`/`between` trees, builds `build_predictive_matrix()`, exports CSV |
| 15-Domain Synthesis | `src/parashar/decision_intelligence/domain_judgement.py` | Conflict-preserving judgement across 15 domains with separated practical & traditional remedies |
| API Endpoints | `src/parashar/api/app.py` | `/v1/knowledge/dasha-coverage`, `/v1/knowledge/predictive-dashboard`, `/v1/kundali/dasha-reading`, `/v1/kundali/predictive-matrix` |
