# Deliverable H — Cross-System Synthesis Improvements

ParasharChakshu currently keeps **Parashari**, **Jaimini**, **Vargas**, **Dasha**, **Gochara/Ashtakavarga**, **Specialist (Prasna/Muhurta/Tajika/Samhita)**, and **Experimental (KP/Nadi)** cleanly separated at the module level. However, cross-system synthesis at the **interpretation** layer needs five targeted improvements:

1. **Parashari ↔ Vargas (Confidence-Gated Confirmation):**
   - When `calculate_stability(..., ±15m)` yields `d9 < 0.50` or `d10 < 0.50` (as occurred in **all 6 adversarial charts** where D9 was `0.34–0.51` and D10 was `0.29–0.46`!), Varga-dependent rules (`R-VAR-*`, `R-BJ-0005`) should be automatically down-weighted or tagged `"Time-sensitive Varga"` in `evaluate_ranked_knowledge_bank`.
2. **Parashari ↔ Jaimini (Separate Engines, Convergent Reporting):**
   - Never mix `Graha Drishti` into Jaimini `Rashi Drishti` (already respected in `jaimini_facts.py`).
   - In `decision.py` (`Ask & Decide`), explicitly display **where Parashari (e.g., 10th lord) and Jaimini (AmK / A10) agree vs. diverge** instead of merging them into one flat list.
3. **Vimshottari ↔ Yogini ↔ Chara Dasha (Applicability Before Convergence):**
   - Before computing `0.70*Vimshottari + 0.15*Yogini + 0.15*Chara` in `compute_tri_dasha_activation`, check classical applicability (`dasha.ashtottari.applicable`, etc.) and highlight **why** a secondary Dasha supports or differs from Vimshottari.
4. **Dasha ↔ Gochara (Natal Promise Ceiling):**
   - Enforce Laghu Parashari's principle: **Transit cannot deliver what Natal Promise + Active Dasha do not permit.** Cap `activation_score` when `natal_promise_score < 0.45` even during strong Double Transit.
5. **Specialist Engines (Prasna, Muhurta, Tajika):**
   - Keep `specialist/*.json` decoupled from natal `evaluate_knowledge_bank`, and wire dedicated `Prasna` / `Tajika` evaluators to `varshaphal.py` and `muhurta.py` rather than static JSON lookup only.
