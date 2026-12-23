# Predictive Judgement V2 Architecture

`src/parashar/decision_intelligence/domain_judgement.py` now computes:
1. **Dasha Lord Profiles (`dasha_lords`)**: Separate MD, AD, and PD lord profiles (`sign`, `house_from_lagna`, `house_from_moon`, `house_from_md`, `house_from_ad`, `lordships`, `dignity`, `combust`, `retrograde`, `d9_sign`, `vargottama`, `neecha_bhanga`, `parivartana`).
2. **Dasha Axes (`axes`)**: `md_ad`, `md_pd`, and `ad_pd` (`1/7`, `2/12`, `3/11`, `4/10`, `5/9`, `6/8`).
3. **15-Domain Evidence Graph (`evidence_graph`)**: Links `rule_id`, `group`, `direction`, `conditions`, `house_lords`, `karakas`, `varga`, `cancellations`, and `conflict_type` into specific bilingual EN/HI readings.
