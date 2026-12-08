# Deliverable J — Phased Development Roadmap (Post-Audit)

| Phase | Target | Concrete Engineering & KB Actions |
|---|---|---|
| **Phase A — Critical Fixes (Immediate)** | Fix live bugs found in adversarial audit | 1. Fix `combust.state == "CLEAR"` -> `"NO"` in `rules_brihat_jataka.json` & `rules_hora_sara.json`.<br>2. Qualify `R-BPHS-0013/0014` by Lagna functional nature.<br>3. Pass `confidence_map` into `evaluate_ranked_knowledge_bank` everywhere & gate `D9`/`D10` rules when stability < `0.50`.<br>4. Add specificity bonus in `ranker.py` so multi-factor rules outrank generic `R-JAI-0005`/`R-SYN-0007`. |
| **Phase B — Core Astrological Depth** | Missing calculations & fact keys | 1. Add `graha_yuddha()` (Planetary War) & `moon_paksha()` in `strength.py` / `evidence.py`.<br>2. Expose `dispositor_house`, `dispositor_dignity`, `nakshatra_lord_house`, `badhaka_lord`, `upagraha.gulika.house`, `varga_strength.d2/d4`.<br>3. Add `parivartana_yogas()` (Maha/Kahala/Dainya) in `yogas.py`. |
| **Phase C — Connected Bhava & Domain Synthesis** | Reusable multi-factor patterns | 1. Encode `F_missing_rule_patterns.json` (`PAT-CAREER-MODE-SERVICE`, `PAT-WEALTH-ACCUMULATION-VS-DRAIN`, `PAT-MARRIAGE-CROSS-PILLAR`).<br>2. Show Parashari vs. Jaimini agreement/divergence explicitly in `Ask & Decide`. |
| **Phase D — Specialist Evaluators & Expert Calibration** | Live Tajika/Prasna & SME validation | 1. Wire `varshaphal.py` to `specialist/rules_tajika.json` & add live Prashna chart endpoint.<br>2. Complete 3-reviewer blind labels on the 30-chart Golden Benchmark (`T12`). |
