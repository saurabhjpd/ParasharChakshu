# V36.2–V43 Remaining Gaps (Honest Inventory)

1. **Sanskrit-to-Executable Rule Conversion (V38):** `3,076` Sanskrit verses (`SC 1,942`, `PH 851`, `UK 283`) are stored, audited, and dispositioned in PostgreSQL & XLSX, but semantic conversion into executable conditional rules requires classical Jyotish SME review.
2. **Human Expert Approval (Governance):** `0 / 10,632` rules are SME-approved; `0 / 10,632` are scoring-eligible.
3. **Empirical Predictive Accuracy (V43):** `NOT_MEASURED` (`0` documented historical subjects; 100+ required).
4. **Legacy Specialist Engine (`specialist_engine.py`):** Still reads `rules_prasna.json`, `rules_muhurta.json`, `rules_tajika.json`, `rules_samhita.json`, `experimental/rules_kp_nadi.json`, `connective_rules_*.json`, and `legacy_imported_corpus.json.gz` directly. Core `9/9` predictive loaders run with `0` JSON reads in `KNOWLEDGE_BACKEND=postgres`.
5. **Visual UI Screenshots:** Fresh post-calculation Hindi & English UI screenshots against the running Postgres-backed web app remain pending manual/browser verification.
6. **Successor Release `v37.0.0`:** After SME sign-off on `ad.nature` and functional-nature policies, resolve the 30 `UNSUPPORTED_LEGACY` rules into `v37.0.0` without mutating `v36.0.0`.
