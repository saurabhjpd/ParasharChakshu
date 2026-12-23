# Rule Wiring Audit — ParasharChakshu

## 1. Runtime Execution Paths

| Module / Endpoint | Corpus Loaded | Used For | Scoring Gate Enforced |
|---|---|---|---|
| `knowledge/corpus.py::evaluate_knowledge_bank()` | 12 classical files (`bhavesh`, `graha_bhava`, `yogas`, `timing`, `jaimini`, `varga`, `brihat_jataka`, `jataka_parijata`, `sarvartha_chintamani`, `hora_sara`, `subjects`, `synthesis`) — **426 rules** | Fact-based chart evaluation + `rank_statements()` (`RULE_RANKER_V1`) | `evaluate_scoring_eligible_rules()` filters via `schema.is_scoring_eligible()` (currently `0` rules) |
| `knowledge/corpus.py::evaluate_patrika_profile()` | `rules_patrika.json` — **66 rules** | Patrika profile insights | Display/profile only |
| `knowledge/corpus.py::load_corpus()` | `rules_bphs.json` — **21 rules** | BPHS core fact evaluation | Display/tests |
| `knowledge/specialist_engine.py::load_connective_rules()` | `connective_rules_*.json` — **1,923 rules** | `/v1/knowledge/connective` advisory lookup & `dasha_phala` pair index | Not used for numerical domain scoring |
| `knowledge/compiler.py::load_compiled_kb()` | `compiled_kb_bundle.json.gz` — **8,082 rules** | `/v1/knowledge/compiled` indexed O(1) lookup (`lookup_by_id`, `lookup_by_bank`, `lookup_by_group`) | Read-only index; not a scoring engine |
| `decision_intelligence/dasha_phala.py::dasha_reading()` | `knowledge/dasha_phala.py` (`PASSAGES`) | Active MD/AD/PD conditional passage matching in `/v1/kundali` & PDF | Exposes matched/unmatched/unknown condition trace; no fake weights |
| `knowledge/bphs_waves/*.json` | 10 wave files — **819 rules** | Reference & compiled bundle | **UNWIRED** to runtime prediction |
| `knowledge/legacy_imported_corpus.json.gz` | 4,819 extracted rows (from 7,744) | Compiled bundle only (`/v1/knowledge/legacy` returns `410 Gone`) | **UNWIRED** (prose only, `0` conditions) |

## 2. Wiring Gaps Identified

1. `dasha_phala.py` only wired `RA-RA` and `RA-JU` (`2 / 81` MD–AD pairs); the remaining `7` Antardasha lords raised `ValueError`.
2. `bphs_waves/*.json` (`819` rules) are indexed in `compiled_kb_bundle.json.gz` but not evaluated against live chart facts.
3. No unified Predictive Matching Matrix API/export existed to inspect every evaluated condition (`MATCHED` / `UNMATCHED` / `UNKNOWN`) and conflicting outcome across all 81 MD–AD pairs and classical rules.
