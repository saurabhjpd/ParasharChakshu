# Predictor parameter register (AG-03)

Every numeric weight in `astrocore/predictor.py` is a model parameter. None is validated against outcomes yet. Status for every row: ASSUMED. Each must either be replaced with a cited classical rule or kept as a named parameter with a calibration plan (EV-03, docs/KB_AND_PREDICTION_TASKS.md) before any user-facing number depends on it.

Rule for reviewers: a weight may only appear in user output as a qualitative band (see AG-04), never as a percentage, until calibrated.

| Line | Source line (predictor.py) |
|---|---|
| 71 | `combust_severity: float = 0.0,` |
| 82 | `base = ratio * 55.0 * av_w + role_bonus` |
| 84 | `base += 8.0` |
| 86 | `base -= 10.0` |
| 88 | `base += 7.0` |
| 90 | `base -= 14.0 * combust_severity` |
| 143 | `vim_lords = [p.lords[0 if i == 0 else i] for i, p in enumerate(vim_path)]` |
| 171 | `favorable = (bav_pts >= 4 and sav_pts >= 28) or v["effective_benefic"]` |
| 253 | `if score >= 70` |
| 254 | `else ("Balanced / Effort-Driven" if score >= 50 else "Cautious / Requires Discipline")` |
| 258 | `if score >= 70` |
| 259 | `else ("संतुलित / पुरुषार्थ-साध्य" if score >= 50 else "सावधानी एवं धैर्य अपेक्षित")` |
| 389 | `years: int = 10,` |
| 413 | `lords = [p.lords[0 if i == 0 else i] for i, p in enumerate(vpath)]` |
