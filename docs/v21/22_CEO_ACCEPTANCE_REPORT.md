# V21 Independent Forensic Audit & CEO Acceptance Report

- **Branch:** `feature/v21-independent-predictive-audit`
- **Base commit (`c802150`):** `c802150c73bacbcafb84694be7f85f74b26b09d3`
- **Untouched branches:** `develop` / `main`
- **Engineering Status:** `PARTIALLY_COMPLETE` (all discovered V21 engineering defects are fixed, wired into API/UI/PDF, and verified; human SME approvals = `0` and empirical historical validation remains `NOT SUPPORTED` / incomplete)
- **Human Expert Approval Status:** `0` approved rules across all cohorts (`NOT_REVIEWED`)
- **Empirical Predictive Performance Status:** `NOT SUPPORTED` (`-2.56 pp` first marriage pilot `REJECT`; `+0.0425` hit-rate lift / `-0.01` score lift across 36 subjects / 156 events)

## 1. Mandatory BEFORE / AFTER / REMAINING Table (20 Metrics)

| # | Metric | Before V21 (`c802150`) | After V21 | Remaining |
|---:|---|---:|---:|---|
| 1 | Total raw rule records across files (`819` waves + `420` Dasha + `583` V9–V11 + `72` V12 + `513` static) | ~2,407 (8,082 legacy bundle) | Reconciled in `04_UNIFIED_KNOWLEDGE_REGISTER.xlsx` | Full text-level cross-corpus deduplication |
| 2 | Total BPHS chapters in scope | 97 | 97 | — |
| 3 | Fully SME-verified chapters | 0 | 0 | All chapters need Jyotish SME sign-off |
| 4 | Partially implemented chapters | 51 | 51 | Ch. 1–5, 9–10, 25, 29–33, 62–75, 76–97 verse prose |
| 5 | Missing prose-encoded chapters | ~46 | ~46 | Remaining chapters in `v15/REMAINING_BPHS_REGISTER.md` |
| 6 | Executable conditional rules (V9–V11 + V8 Dasha + V12) | 487 + 440 + 1 | 487 + 440 + 1 (`928`) | Ch. 6–8 definitions & Ch. 62+ |
| 7 | Correctly wired rules (active runtime path) | Disconnected (`pipeline_v20` had 0 API callers) | Wired through `app.py`, `ui.py`, `pdf.py` | — |
| 8 | Evidence/explanation-only contributors (V9–V11 12-class) | Misreported as 487 domain contributors | **101** (`100` `EXPLANATION_CHANGE` + `1` `MATCH_ONLY`) | — |
| 9 | Material domain confidence/capacity/event contributors | Claimed 487 (inflated) | **386 / 487** (`317` `CONFIDENCE` + `35` `CAPACITY` + `34` `EVENT_STATE`) | — |
| 10 | Material event-state contributors (`event_keys`) | 34 / 487 | **34 / 487** | Map additional source-verified events |
| 11 | Event-timing (active Dasha / Gochara) contributors | Transit disconnected from `pipeline_v20` | Real `transit_gate` JU/SA + BAV/SAV + Dasha wired | Empirical timing tuning |
| 12 | Unsupported calculations / silent defaults fixed | `varga_facts` 55.0 default + SadeSati >2053 crash | **Fixed** (`None` + clamped JDs) | Some remaining V9–V11 Ch. 25/29–33 features |
| 13 | Incorrect interpretations / Hindi leaks corrected | Raw `QUARTER`/`MINIMAL`/`SU=` in Hindi PDF & UI | **Fixed** (pure Hindi domain/Avastha/Baladi prose) | Live production container rebuild |
| 14 | Duplicate evidence handling | Deduplicated by `rule_id` in domains | Verified + tested (`dup` mutation tests) | Cross-book equivalence suppression |
| 15 | Genuine source-verified & immutable rules | Unchecked after edits | SHA-256 `content_fingerprint` auto-invalidates edits | Classical verse proofreading |
| 16 | Human expert-approved rules | **0** | **0** | Needs external Jyotish SME review |
| 17 | Production scoring-eligible rules | **0** | **0** | Blocked until SME approval |
| 18 | Independently evaluated historical individuals | 36 subjects (+16 marriage pilot) | 36 subjects (+16 marriage pilot) | Need +64+ lawful Rodden AA/A records |
| 19 | Predictive performance against baseline | `-2.56 pp` marriage / `-0.01` score lift | Unchanged (`NOT SUPPORTED` for 80%) | Positive out-of-sample lift unproven |
| 20 | Remaining engineering defects | 5 major (disconnected V20, PDF crash, V13 inflation, 55.0 default, Hindi leaks) | **0** verified blockers in tested paths | Complete 1,417-test single full-suite run + production deploy |

## 2. Plain-English CEO Answers (1–12)

1. **Was the previous V8–V20 completion claim accurate?** No. Five V14–V20 modules had zero API/UI/PDF callers, only 213 of 1,314 tests were run, `test_master_m4` failed on 2026 newborn PDFs, and V13 overstated rule contribution.
2. **Which phases were merely structural or partially wired?** V14, V16, V17, V18, V19, and V20 were standalone modules before V21; V15 and V17 contain partial inventories/rules without full book encoding. V21 wired V14–V20 into `/v1/kundali/predictive-matrix`, `/v1/kundali/report.pdf`, `ui.py`, and `pdf.py`.
3. **Were the reported 487/487 and 328/487 contribution figures genuinely meaningful?** Only partially — V13 counted ID lists (`cross_domain_context`) and summary counts. Our V21 12-class audit shows **`386 / 487`** materially changed domain confidence, planetary capacity, or event state (`317 + 35 + 34`), while `101` were explanation/match-only.
4. **Does every relevant rule use the correct chart facts?** Verified across `124/124` PyJHora/SwissEphemeris oracle checks and `100` mutation tests; `varga_facts.py` no longer coerces missing strength to `55.0` and `gochara.py` clamps Sade Sati inside DE440s bounds.
5. **Can two individuals with identical Dashas receive appropriately different predictions?** Yes. Verified live via `create_app()` for Singapore vs London (`2015-11-03T00:00:00Z`, both `RA/JU/VE`) — their matrix match summaries and interpretations differ because their natal chart positions differ.
6. **Does every event require appropriate timing evidence?** Yes. Natal classical rules produce `NATAL_POTENTIAL` (`TIMING_UNCONFIRMED`) and only active Dasha rules (`SU-MD-C01`, `SU-MA-C01`) trigger `ACTIVE_PERIOD_EVIDENCE`.
7. **Does the UI display the actual predictive engine output?** Yes. Verified via headless Chrome CDP on an isolated V21 server (`HAS_INSPECTOR_HI: वृद्ध · स्वप्न`, distinct Hindi/English post-calculation screenshots).
8. **Does the PDF agree with the API?** Yes. Both `/v1/kundali/report.pdf` (EN & HI) and `/v1/kundali/predictive-matrix` call `run_unified_predictive_pipeline()` (with `pred["varga_stability"] = stab_pdf` fixed).
9. **How much of the entire BPHS is genuinely implemented?** Calculations cover ~60/82 chapters; interpretive rules cover Ch. 6–8, 12–24, 26–28, 34–45, and 47+52–61 (`~51/95` chapters touched), with `0` chapters SME-approved.
10. **What independently measured predictive accuracy exists?** 36 documented subjects / 156 events (`+0.0425` hit-rate lift, `-0.01` score lift) and the 16-subject First Marriage Pilot (`-2.56 pp` vs age baseline, `REJECT`).
11. **Can we honestly claim 80% predictive accuracy?** **No.** Any 80% claim is completely unsupported by current out-of-sample evidence.
12. **What exact work remains?** External Jyotish SME review (to move rules off `0` approved), collecting 100+ lawful Rodden AA/A historical subjects with verified negative controls, encoding remaining BPHS prose chapters (V15/V17), and verifying GitHub email to push branches.
