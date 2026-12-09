# Deliverable A — Executive Knowledge Gap Report

**Audit Date:** 2026-12-08  
**Auditor:** Independent expert panel (Parashari, Phaladeepika/Saravali/Brihat Jataka/Jataka Parijata, Dasha, Jaimini, domain prediction, Tajika/Varshaphal/Prashna/Muhurta, Sanskrit textual research, consulting practice)  
**Scope:** Full source inspection of `src/parashar/` (astrocore calculations + knowledge bank rules + API/PDF), `docs/`, `tests/`, `research/`.  
**Constraint honored:** Zero production code or knowledge JSON files were modified during this audit. All findings are based on live execution against the deployed engine (Skyfield/DE440s, Lahiri, mean node) on chart C1 (`1990-05-15 10:30 Delhi`) plus adversarial review of charts C1–C6.

## 1. Executive Verdict

ParasharChakshu possesses a **strong astronomical and computational core**: sidereal positions (Sun–Saturn, mean/osculating Rahu/Ketu), Lahiri + Raman/KP/Fagan-Bradley/True Chitrapaksha ayanamsas, DE440s ephemeris, delta-T, Ascendant/MC, range guard; D1/Chandra/D9 and full Shodashavarga (D2, D3, D4, D7, D10, D12, D24, D60); Bhava Chalit (Sripati/Equal/Placidus with polar fallback); Vimshottari (3 levels, exact rational arithmetic), Yogini, Ashtottari, Kalachakra, Sookshma; Shadbala, Panchadha Maitri, Lagna functional nature, Avasthas, continuous combustion, Graha Yuddha, Neecha Bhanga; Ashtakavarga BAV/SAV (337 bindus), Shodhana, Kakshya; Jaimini Chara Karakas, Karakamsha, Arudha, Upapada, Argala/Virodhargala, Rashi Drishti, Chara Dasha; transits, Vedha, Tara Bala, Chandrabala, Double Transit; Tajika Varshaphal, Muhurta, Prashna; birth-time sensitivity scan; a ~513-rule declarative Knowledge Bank with provenance, conflict resolution, ranker (RULE_RANKER_V1 + MMR), P/C/A/T domain vectors, and R-03 denylist.

**However, between calculation and human-astrologer judgement there is a deep reasoning gap.** The engine computes many factors but does **not** synthesize them into connected judgements, and several classical principles are absent, approximated, or not enforced at the interpretation layer.

## 2. The Core Deficiency: Isolated Rules vs. Connected Judgement

Of the ~513 natal rules, **428+ (83%+) are single-condition triggers** (e.g., `lord_in_house.X`, `graha_in_house.Y`, `dasha.maha_lord in [...]`, or a single SAV/D10 fact). Live execution on C1 confirms the pattern: the top ranked statements are `R-TIM-0013` (two functional-role facts), `R-JAI-0008` (three Jaimini facts), `R-SYN-0007` (single `house.10.sav`), `R-VAR-0005` (single `varga.d10.h10_lord_strong`), `R-SUBJ-0007` (single `lagna.indu_house`). No rule evaluates the **16-factor connected Bhava judgement** (Bhava sign + Bhavesh condition + occupants + natural karaka + functional influence + Graha Drishti + Rashi Drishti + Kartari + dispositor + Nakshatra-lord + Shadbala + Bhava Bala + divisional confirmation + yoga + Dasha + SAV + contradictions) as one weighted argument.

**Consequence:** the engine can tell you that the 10th lord is in a dusthana, that Saturn aspects the 10th, that SAV in the 10th is high, and that Rahu MD is running — but it does **not** combine these into a single qualified career statement such as "10th lord afflicted by dusthana ownership yet protected by Saturn's aspect and strong SAV; career promise exists but delivery is obstructed during Rahu MD unless SA/10th-lord AD intervenes." That synthesis must be performed manually by the astrologer.

## 3. Verified Deficiencies (live-tested and source-checked)

| # | Deficiency | What the engine does | What an experienced astrologer requires | Severity |
|---|---|---|---|---|
| 1 | **No connected Bhava/Graha synthesis** | Rules fire independently per factor; P/C/A/T vectors are weighted averages, not a judgement argument. | One composite judgement per house combining bhavesh, occupants, karaka, drishti, kartari, dispositor, SAV, dasha, varga, contradictions. | CRITICAL |
| 2 | **Bhava Bala approximated, not classical** | `compute_bhava_bala` = lord Shadbala ratio + SAV + dig bonus. No actual Graha Drishti received by the Bhava Madhya, no Sthana/Dig/Cheshta/Kala/Naisargika/Drik bhava strength. | Full classical Bhava Bala including planetary aspects on the bhava madhya. | CRITICAL |
| 3 | **Graha Yuddha not integrated** | Planetary war computed (`compute_graha_yuddha`) and surfaced as a label, but **not penalized** in `_graha_capacity`, `_planet_effective_score`, or domain vectors; no rule conditions on war outcome. | War loser weakened, winner strengthened; affects capacity and dasha delivery. | CRITICAL |
| 4 | **Dasha applicability not enforced** | `dasha.ashtottari.applicable` boolean exists, but Ashtottari/Yogini/Chara are weighted at fixed 0.70/0.15/0.15 in `compute_tri_dasha_activation` regardless of classical prerequisites. | Before converging, check classical applicability (e.g., Ashtottari only when Rahu in Kendra from Lagna/Moon etc.); report why a secondary dasha supports or differs. | CRITICAL |
| 5 | **Dispositor & Nakshatra-lord chains weak** | Only Rahu/Ketu expose `dispositor_strength`. The 7 planets expose `dispositor_house/dignity` and `nakshatra_lord/house` but there is **no multi-hop dispositor chain strength** and dispositor dignity is not fed into planet capacity or house judgement. | Trace each bhava lord's dispositor and nakshatra-lord chain; score chain strength; use in house & planet judgement. | CRITICAL |
| 6 | **Dasha rules lack functional nuance** | `R-BPHS-0013/0014` classify MD by YOGAKARAKA/BENEFIC vs MALEFIC only. No maraka, badhaka, specific dusthana (6/8/12), dignity, or karaka relationship qualification. | A Yogakaraka Saturn MD for Libra is favourable; an 8th/11th-lord Jupiter MD for Taurus is NOT unconditionally favourable. Rules must be qualified by the exact houses owned and dignity. | CRITICAL |
| 7 | **D9/D10/D60 not confidence-gated at rule-evaluation** | Ranker gates tier when `confidence_map` passed, but rules still fire and confidence_map is optional (`None` → no gate). Adversarial chart C2 surfaced an R-BJ-0005 D10 rule at D10 stability 0.32. | Varga-dependent rules automatically down-weighted/tagged when `calculate_stability(±15m)` d9/d10 < 0.50, unless an explicit confidence map overrides. | CRITICAL |
| 8 | **Combustion granularity mismatch** | `combust.state` = "YES"/"NO"; `combust.severity_class` = "NONE"/"MILD"/"MODERATE"/"DEEP". Rules checking `combust.state=="NO"` fire on any non-combust planet including MILD; no distinction of deep vs mild combustion in most house rules. | Distinguish deep combustion (planet essentially crippled) from mild/orb-based affliction. | HIGH |

## 4. Domain-level Gaps (what the astrologer must still supply manually)

- **Career:** No dedicated `career.mode` synthesis (service vs business vs advisory vs technical vs independent practice). Foreign employment (9/12 + Rahu + 12th lord) not synthesized. Job-change/promotion timing relies on MD-AD domain-connection thresholds only; no `D10 lord through dasha` delivery analysis.
- **Wealth:** No Indu-Lagna-based wealth quantum; no 12th-house expenditure pressure vs 11th/2nd accumulation balance; no D2 Hora dignity facts; no dasha-linked financial theme beyond `period.domain_connection.wealth`.
- **Marriage:** No 2nd-from-Upapada affliction nuance; no marriage-period synthesis combining Vimshottari + Chara Dasha + Double Transit + D9; Manglik cancellation exists (doshas) but not integrated into marriage timing.
- **Education:** No subject-stream affinity (STEM vs Humanities vs Law/Finance) beyond `patrika.stream_tech`; no D24-based confirmation in the knowledge bank rules (D24 computed but no `varga.d24.*` rule conditions beyond profile facts).
- **Family:** No parental-relationship granularity (9th vs 10th for father, 4th for mother), no sibling subdivision beyond patrika booleans.
- **Personal development:** No Saturn-as-Ayankaraka (longevity/career discipline) synthesis, no Jupiter-as-Dharma indicators, no Moon-Mercury communication profile beyond isolated tendencies.

## 5. What This Means for the Final Question

If an experienced practicing Jyotish astrologer used ParasharChakshu to advise on career, wealth, marriage, education, family, important periods and life decisions, they would still have to **manually**:

1. Judge each house as a connected 16-factor argument (the engine never does this).
2. Verify D9/D10/D60 reliability before trusting varga-based conclusions (the engine surfaces them even at low stability).
3. Apply dasha applicability rules before weighting Yogini/Ashtottari/Chara (the engine weights them fixed).
4. Penalize a planet that lost Graha Yuddha (the engine ignores it in capacity).
5. Trace dispositor and nakshatra-lord chains for every relevant bhava lord (the engine does not score chains).
6. Qualify dasha periods by the exact houses owned, maraka/badhaka status, and dignity — not merely YOGAKARAKA/BENEFIC/MALEFIC.
7. Synthesize cross-system conclusions (e.g., Parashari 10th lord vs Jaimini AmK/A10 agreement vs divergence) manually.
8. Distinguish natal promise from delivery capacity vs transit trigger when they conflict (the engine blends them into one score).

These are documented in detail in Deliverables B–J and summarized in the final answer at the end of this audit.

---
*End of Deliverable A.*

