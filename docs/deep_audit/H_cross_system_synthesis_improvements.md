# Deliverable H — Cross-System Synthesis Improvements

ParasharChakshu keeps Parashari, Jaimini, Vargas, Dasha, Gochara/Specialist (Prasna/Muhurta/Tajika), and Experimental cleanly separated. Cross-system synthesis at the interpretation layer needs five improvements.

## 1. Parashari ↔ Vargas (Confidence-Gated Confirmation)

Adversarial testing across charts C1–C6 confirmed D9 stability ranged 0.34–0.51 and D10 stability 0.29–0.46, below a safe threshold. In all 6 charts D9 < 0.50. Varga-dependent rules fire even when vargas are time-sensitive, surfacing D10 rules at D10 stability 0.32.

**Fix:** In `evaluate_ranked_knowledge_bank`, auto-gate varga-dependent rules when `calculate_stability(±15m)` yields d9 < 0.50 or d10 < 0.50. Tag such rules with "Time-sensitive Varga" in their evidence trace, suppressing them unless an explicit confidence_map overrides the gate.

## 2. Parashari ↔ Jaimini (Separate Engines, Convergent Reporting)

Graha Drishti from Parashari is never mixed into Jaimini Rashi Drishti (respected in jaimini_facts.py). However, decision.py displays Parashari and Jaimini conclusions as one flat list, obscuring agreement and divergence.

**Fix:** In decision.py output, add an explicit section `parashari_vs_jaimini` showing, for each relevant factor (10th-lord career, 7th-lord marriage, Upapada vs Darakaraka), where Parashari and Jaimini agree vs. diverge. Format: `"agreements": [{"factor": "10th_lord_career", "parashari": "...", "jaimini": "..."}], "divergences": [{"factor": "7th_lord_marriage", "parashari": "...", "jaimini": "..."}]`. Systems stay independently configurable; their convergent/divergent status is reported.

## 3. Vimshottari ↔ Yogini ↔ Chara Dasha (Applicability Before Convergence)

`compute_tri_dasha_activation` applies a fixed `0.70*Vimshottari + 0.15*Yogini + 0.15*Chara` regardless of classical prerequisites. No explanation is given for why a secondary Dasha supports or differs from Vimshottari.

**Fix:** Before computing the weighted sum, check classical applicability (Ashtottari only when Rahu in Kendra from Lagna/Moon; Yogini per its own scheme; Chara only when Chara Karakas are activated). If a secondary Dasha is used unconditionally, flag it: `"Ashtottari not prerequisites-met — using Vimshottari only"` or `"Chara Dasha applicability not met — showing for reference only"`. If applicable, display the convergence score alongside the reason why one Dasha supports or contradicts another.

## 4. Dasha ↔ Gochara (Natal Promise Ceiling)

Transit can deliver outcomes that natal promise + active Dasha do not permit. The current engines blend transit activation into the final score without enforcing: *Transit cannot deliver what Natal Promise + Active Dasha do not permit*.

**Fix:** Enforce a promise ceiling on the activation score: `activation_score = min(activation_score, promise_ceiling)` where `promise_ceiling` is the minimum natal promise score across relevant domain houses (already computed in `compute_domain_vectors` as `natal_promise_score`). When transits are strong but natal promise is weak, surface: `"Transit strong but natal promise limited; result depends on dasha delivery, not transit alone."`

## 5. Specialist Engines (Prasna, Muhurta, Tajika) — Wired Live, Not Static JSON

Specialist JSON files exist but are static lookups; they are not evaluated against live Prashna/Tajika chart facts.

**Fix:** Wire specialist evaluators to live chart endpoints:
- `POST /v1/kundali/prashna` — run Prashna chart computation and evaluate `rules_prasna.json` against generated facts.
- `POST /v1/kundali/varshaphal` — evaluate `rules_tajika.json` against Varsha Pravesh chart facts (Muntha, Varshesh, Mudda Dasha, Tajika Yogas).
- `POST /v1/kundali/muhurta` — evaluate `rules_muhurta.json` against the electional chart.
Keep JSON rules independently configurable but route them through the live fact pipeline, not static lookup only.

---

## Summary

| # | Cross-System Gap | Fix | Priority |
|---|---|---|---|
| 1 | Varga rules fire at low D9/D10 stability | Confidence-gate at evaluation time | CRITICAL |
| 2 | Parashari/Jaimini shown as flat list | Explicit agreements/divergences in decision.py | HIGH |
| 3 | Tri-dasha fixed weighting without applicability checks | Check prerequisites before weighting; report why | CRITICAL |
| 4 | Transit overrides natal promise | Enforce promise ceiling on activation score | HIGH |
| 5 | Specialist JSON static, not live | Wire Prashna/Tajika/Muhurta evaluators to live chart facts | HIGH |

All five fixes are non-destructive — they add gating, reporting, and wiring without removing existing functionality.
