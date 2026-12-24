# V11.1 — Predictive Wiring, Semantic Correction & Hardening Report

- **Branch:** `feature/v9-v11-bphs-predictive-intelligence`
- **Previous baseline:** `37b7bbc2a91d693ad5a96773178547f824e1e186`
- **Status:** `PARTIALLY_COMPLETE` (all 6 core Codex runtime defects fixed, verified by 241 green tests and upgraded hard completion guard; human SME review remains 0/553, empirical predictive lift remains 0%, and live UI/PDF screenshots/renders require the Docker/Playwright environment).

## Before vs After

| Measurement | Before (`37b7bbc`) | After (V11.1) |
| --- | ---: | ---: |
| Invalid Bhava clauses (`STRENGTH` type mismatch) | **15** (`16` leaves) | **0** |
| Unconditional strength / Baladi Avastha clauses | **59** (all 5 Baladi matched!) | **0** |
| Invalid `event_keys` (technical tags) | **119** (`58` distinct) | **0** (moved to `knowledge_tags`) |
| Valid canonical `event_keys` (`TWENTY_EVENTS`) | **0 / 627** | **35 / 627** (explicit only) |
| Normalized canonical domains | 31 raw domains | **Normalized** (326 mapped, `source_domain` preserved) |
| `event_models.py` includes `bphs_classical_v9_v11` | **NO** | **YES** (explicit `event_keys` only, `affects_score: False`) |
| `test_classical_integration.py` | **1 failed**, 86 passed | **87 / 87 passed** |
| Total targeted + regression tests | 137 + 86 (1 failed) | **241 / 241 passed** |
| `mypy` / `ruff` / `lint-imports` / `git diff --check` | green | **all green** |
| Hard completion guard `verify_v9_v11_completion.py` | structural only | **Behavioral + negative-tested (`READY_FOR_INDEPENDENT_REVIEW`)** |
| Expert-approved clauses | 0 | **0** |
| Scoring-eligible clauses | 0 | **0** |
| Empirical predictive improvement | 0% | **0%** |
