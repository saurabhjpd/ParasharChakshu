# Rule Conflict Report — ParasharChakshu

## 1. Conflict Handling Design

ParasharChakshu **never** hides or silently overwrites conflicting Jyotish evidence:
1. **Dasha-Phala (`dasha_phala.py`):** Every passage is evaluated independently with `direction` (`SUPPORT` or `CAUTION`). When a domain receives both `SUPPORT` and `CAUTION` rule hits, `balance` becomes `"MIXED"` and the domain is listed in `conflicts`.
2. **Classical Knowledge Bank (`corpus.py` & `ranker.py`):** Uses `conflict_group` and `SCHOOL_PRECEDENCE` (`BPHS` → `BRIHAT_JATAKA` → `JATAKA_PARIJATA` → `SARVARTHA_CHINTAMANI` → `HORA_SARA` → `JAIMINI`) while preserving evidence traces (`matched_facts`, `independent_evidence_families`).
3. **15-Domain Synthesis (`domain_judgement.py`):** Separately lists `supporting_evidence`, `opposing_evidence`, `cancellations` (`neecha_bhanga`, `parivartana`), and `unknown_factors`, assigning `MIXED_EVIDENCE` whenever both sides fire.

## 2. Example Verified Conflict Case

- **Rahu–Jupiter (`RA-JU`) with exalted, retrograde Jupiter in House 10:**
  - `JDF-RA-JU-01` (`SUPPORT`): `exalted`, `kendra`, `exalted_d9` match → supports `career`, `wealth`, `reputation`.
  - `JDF-RA-JU-02` (`CAUTION`): `retrograde` matches → cautions `career`, `wealth`, `reputation`.
  - **Result:** `balance = "MIXED"`, `conflicts = ["career", "reputation", "wealth"]`. Both rules are preserved in the API and PDF reading.
