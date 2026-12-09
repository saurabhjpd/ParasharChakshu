# Deliverable I — Golden & Adversarial Chart Findings

This summarises adversarial testing across 6 charts (C1–C6) using the deployed engine (Skyfield/DE440s, Lahiri, mean node). No production files modified.

## Key Findings Across Charts

| Finding | Charts | Engine Behaviour | Required Fix |
|---|---|---|---|
| **D9/D10 not confidence-gated** | C1 (borderline), C2 (low 0.34/0.32), C3 (0.46/0.41), C4 (below 0.50), C5 (D10 0.29), C6 (0.39/0.32) | Varga rules fire regardless of stability | Enforce confidence gate in `evaluate_ranked_knowledge_bank` |
| **Combust `CLEAR`/`NO` mismatch** | C1, C2 (confirmed) | 3 KB rules check `combust.state == "CLEAR"` but engine emits `"NO"`/`"YES"` | Fix condition enums or comparison |
| **Unconditional favourable Dasha** | C4 (JU-JU MD for Taurus, 8th/11th lord) | `R-BPHS-0013/0014` ignore maraka/badhaka/dignity | Qualify dasha by house ownership, maraka/badhaka, dignity |
| **Moon Paksha not exposed** | C6 | Moon always treated as natural benefic; paksha not a fact key | Add `graha.mo.paksha` fact key |
| **Dispositor chain absent** | All charts | Only Rahu/Ketu have `dispositor_strength`; 7 planets lack chain scoring | Add multi-hop dispositor chain and score |
| **Domain activation without planet quality** | All charts | `R-TIM-0016..0025` fire on fixed thresholds regardless of MD lord | Gate domain activation on dasha lord strength/dignity/affliction |

## Expert Review Requirement (T12)

Synthetic/adversarial testing confirms calculation determinism and exposes the reasoning bugs above, but cannot substitute for human SME blind labels on real-life charts. The gaps are real, reproducible, and traceable to missing calculations or inadequate rule conditions.
