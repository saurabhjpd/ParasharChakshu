# V54–V60 Architecture

## Layered Runtime Pipeline

1. **PostgreSQL Knowledge Bank (`knowledge`, `sources`, `reference`, `astrology`, `prediction`, `evaluation`, `governance` — 7 schemas, 122 tables):**
   - Stores 7 immutable releases (`v36.0.0`, `v45_candidate_01`, `v45_candidate_02_complete`, `v51_candidate_03_verified`, `v52_research_01`, `v53_legacy_research_01`, `v60_integrated_research_01`).
   - Preserves `3,076` Sanskrit verses and `3,076` transcriptions, `374` source ambiguity rows, `13,542` original records, `819` rule equivalences, and `29` operator definitions.
   - `v60_integrated_research_01` is an immutable research-only release (`2,892` rules, `is_active=FALSE`, `scoring_eligibility=FALSE`, `expert_review_status=PENDING`).

2. **Astronomical & Canonical Fact Providers (`src/parashar/decision_intelligence/v54_v58_providers.py`):**
   - Placed in `parashar.decision_intelligence` to preserve the layered architecture contract (`parashar.knowledge` never imports `parashar.astrocore`; `lint-imports` clean).
   - Provides D60 Krura/Saumya, Dashavarga Vaisheshikamsha, Deeptadi Avastha, time-based Upagrahas (true ephemeris ascendant, following sunrise for night births, Gulika start vs Mandi midpoint), transit dignity (from transiting position), and SAV/BAV bindings.
   - Independent review (`60c11df`) removed unsupported heuristics (occupancy-count strength assumptions, alphabetical first planet selection, wide full Moon windows, generic Varga strength).

3. **Opt-in Candidate Research Runtime (`candidate_research.py` & `extended_research.py`):**
   - Exposed via `create_app(enable_candidate_research=True)` on `/v1/kundali/predict`.
   - Zero impact on production scoring (`affects_score=False`, `scoring_eligibility=False`).
   - Also evaluates the separate `30` legacy research rules (`v53_legacy_research_01`) to definite `MATCH`/`NO_MATCH` states.

4. **Acceptance Guard (`scripts/v54_v60/verify_master_acceptance.py`):**
   - Queries live PostgreSQL releases and runs 4 live API chart requests (`ranchi_1200`, `ranchi_1209`, `singapore`, `london`).
   - Asserts exact match against committed `REAL_CHART_RESULTS.json`, `UNKNOWN_TRANSITION_MATRIX.json`, and `REMAINING_UNKNOWN.json`, plus zero unapproved scoring rules.
