# V45–V49 Remaining Gaps

1. **Extended Fact Providers:** `1,375 / 2,892` rules in `v45_candidate_02_complete` reference extended fact keys (`house_lord.*`, `H2.*`, `chart.*`, `prasna.*`, `upagraha.*`, etc.) that currently evaluate cleanly to `UNKNOWN` until wired into `v45_chart_facts.py`.
2. **Skipped / OCR-Uncertain Verses:** `36` `OCR_UNCERTAIN_PENDING_REVIEW` and `480` `PENDING_SEMANTIC_CONVERSION` entries remain across the 3,076-verse corpus (primarily redundant/hyperbolic/corrupted/ritual verses honestly not turned into fabricated rules).
3. **30 `UNSUPPORTED_LEGACY` Rules:** Preserved verbatim pending SME policy on `ad.nature` (`DD1, DD2, DD3, DD7, DD9, DD11, DD13, DD16`), nodal nature (`DD20, DD22, DD58`), and Shadbala cutoffs (`DD46, DD63, SC2`).
4. **Human Expert Approval & Empirical Accuracy:** `0` SME-approved rules; empirical validation remains negative (`-2.56 pp` first marriage pilot; `0.50–0.52` AUC 36-subject benchmark).
5. **Independent Browser Screenshots:** Playwright is not installed locally (`/usr/bin/google-chrome` is installed).
