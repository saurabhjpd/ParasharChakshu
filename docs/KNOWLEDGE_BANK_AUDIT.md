# Knowledge Bank Audit — ParasharChakshu

**Audit baseline:** `feat/predictive-intelligence-engine` (from `codex/dasha-conditions` `d74770e`)
**Compiled KB bundle:** `src/parashar/knowledge/compiled_kb_bundle.json.gz` (`8,082` rules, `8,082` unique IDs, `0` duplicate IDs)
**Dasha-Phala conditional module:** `src/parashar/knowledge/dasha_phala.py` (`81` MD–AD pairs indexed; `2` with conditions prior to Phase 2)

---

## 1. Corpus Inventory & Rule Classification

| Group | Source Files | Rule Count | % of 8,082 | Machine-Executable Conditions | Runtime Wiring Status | SME-Reviewed |
|---|---|---:|---:|---|---|---:|
| Classical (`rules_*.json`) | 14 files | 513 | 6.35% | Yes (`knowledge/engine.py` typed facts) | **WIRED** (426 via `evaluate_knowledge_bank`; 21 `rules_bphs` via `load_corpus`; 66 `rules_patrika` via `evaluate_patrika_profile`) | 0 (0.0%) |
| Connective (`connective_rules_*.json`) | 5 files | 1,923 | 23.79% | Partial (condition metadata; 44 `draft=True`) | **PARTIAL / ADVISORY** (`specialist_engine.py`, `/v1/knowledge/connective`; not numerical scoring) | 0 (0.0%) |
| BPHS Waves (`bphs_waves/*.json`) | 10 files | 819 | 10.13% | Structural (`condition` dict) | **UNWIRED** to prediction engine (indexed in `compiled_kb_bundle.json.gz` only) | 0 (0.0%) |
| Legacy Imported (`legacy_imported_corpus.json.gz`) | 1 archive (7,744 raw rows; 2,925 excluded) | 4,819 | 59.63% | **No** (`0` conditions; prose only) | **UNWIRED** (reference/audit only; `/v1/knowledge/legacy` disabled `410`) | 0 (0.0%) |
| Specialist (`specialist/*.json`) | 4 files | 6 | 0.07% | Yes | **PARTIAL** (`specialist_engine.py` standalone) | 0 (0.0%) |
| Experimental (`experimental/*.json`) | 1 file | 2 | 0.02% | Yes | **UNWIRED** (`enabled_by_default=False`) | 0 (0.0%) |
| **Total Compiled KB** | **35 rule sources** | **8,082** | **100.00%** | **3,263 (40.37%)** | **426 primary + 66 patrika + 21 bphs + 1,923 advisory** | **0 (0.0%)** |

### Separate Dasha-Phala Matrix (`dasha_phala.py`, baseline prior to Phase 2)

| Metric | Count | % | Status |
|---|---:|---:|---|
| Total MD × AD pairs | 81 | 100.00% | Reference IDs `MDAD-001`..`MDAD-081` |
| Pairs with executable conditions | 2 (`RA-RA`, `RA-JU`) | 2.47% | `UNVERIFIED` (`JDF` transcription) |
| Pairs with reference only (no conditions) | 79 | 97.53% | `UNWIRED` for conditional matching |

---

## 2. Audit Status Breakdown (Across 8,082 Compiled Rules)

| Audit Status | Count | % of 8,082 | Basis |
|---|---:|---:|---|
| `VERIFIED` (SME + exact chapter:verse + wired) | 0 | 0.00% | `sme_reviewed=False` across all 8,082 rules |
| `WIRED` (Connected to `evaluate_knowledge_bank` / `patrika` / `bphs`) | 513 | 6.35% | Classical `rules_*.json` (fail-closed for numerical scoring until SME-approved) |
| `PARTIAL` (Advisory/connective/specialist, not unified scoring) | 1,929 | 23.87% | `1,923` connective + `6` specialist |
| `UNWIRED` (Present in bundle, unused by prediction engine) | 5,640 | 69.78% | `4,819` legacy prose + `819` BPHS waves + `2` experimental |
| `DUPLICATE` (Exact normalized English text duplicates) | 78 | 0.97% | Extra copies of identical normalized EN text across bundle (`0` duplicate IDs) |
| `UNVERIFIED` (Lacks SME verification & exact verse locator) | 8,082 | 100.00% | `1,826` `GENERATED_UNCITED`, `819` `EDITION_DEPENDENT`, `53` `LOCATOR_UNVERIFIED`, `44` `NEEDS_SOURCE_VERIFICATION`, `5,340` unlabelled/legacy |

---

## 3. Key Findings

1. **Zero Silent Weighting of Unverified Rules:** `schema.is_scoring_eligible()` strictly enforces `sme_reviewed is True` + `provenance` + `chapter:verse` locator. Currently `0 / 513` classical rules pass, so numerical scoring fails closed rather than trusting unverified prose.
2. **Legacy Corpus Is Non-Executable:** `4,819` legacy `.dat`/`.mdb` rows (`59.63%` of compiled KB) contain prose without machine-executable conditions (`471` rows in KrutiDev encoding) and must **never** be used as numerical votes.
3. **BPHS Waves (`819` rules):** Encoded across 10 wave files covering the 97-chapter BPHS TOC (`bphs_toc_97.json`), marked `EDITION_DEPENDENT_NEEDS_VERSE_CHECK` and currently not wired into `evaluate_knowledge_bank()`.
4. **Dasha-Phala Gap (`79 / 81` pairs):** Prior to Phase 2, `_checks()` only handled `JU` and `RA`, raising `ValueError` for the other 7 grahas (`SU`, `MO`, `MA`, `ME`, `VE`, `SA`, `KE`).
