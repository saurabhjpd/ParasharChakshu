# ParasharChakshu Independent Accuracy Validation Suite

Reusable, reproducible scientific-style validation harness designed to be **re-run again and again** against any version of ParasharChakshu **without modifying the production prediction engine (`src/parashar/`)**.

## Structure

1. `reference_birth_dataset/` — Verified Astro-Databank birth records with Rodden Ratings, historical IANA timezones, coordinates, source URLs, uncertainty notes, and `split` (`calibration` / `holdout`).
2. `documented_life_events/` — Independently sourced, corroborated real-life events across career, achievement, marriage, family, public life, travel, health, legal, and loss domains.
3. `astronomical_validation/` — Sidereal longitudes, Lagna, Moon, Nakshatra/Pada, retrograde status, speeds, sunrise/sunset, Tithi/Yoga/Karana, plus reproducibility SHA-256 check.
4. `panchanga_validation/` — Bhayat, Bhabhog, Bhogya, Ishta Kala, Ghati-Pala-Vighati, and exact `Bhayat + Bhogya = Bhabhog` invariant audit.
5. `dasha_comparison/` — `ANGULAR` vs `BHAYAT_BHABHOG` Vimshottari Mahadasha/Antardasha balance and boundary differences (days & years).
6. `prediction_outputs_frozen/` — Blind prediction snapshots generated from **birth details only** (frozen with UTC timestamp, git SHA, and SHA-256 hash *before* event evaluation).
7. `prediction_evaluation/` — Precision, recall, F1, timing error, false positive/negative rates, and comparison against random & fixed-frequency baselines.
8. `birth_time_sensitivity/` — `STABLE` / `VARIABLE` / `SUPPRESSED` sensitivity checks across `±1m`, `±5m`, `±15m`, `±30m` respecting each record's precision.
9. `domain_wise_accuracy/` — Per-domain JSON + CSV breakdown.
10. `independent_audit_report/` — Comprehensive honest report (`REPORT.md` + `report.json`) including acceptance-criteria status, failures, and limitations.

## How to re-run

```bash
# Against the live local container (http://127.0.0.1:8020)
python3 validation_suite/run_validation.py --base-url http://127.0.0.1:8020

# Freeze fresh blind prediction snapshots (only when engine version changes)
python3 validation_suite/run_validation.py --base-url http://127.0.0.1:8020 --refreeze
```

## Expansion to 100–150+ subjects

Append verified Rodden AA/A (and separate B-rated secondary) records to `reference_birth_dataset/subjects.json` and independently sourced events to `documented_life_events/events.json`. Always keep **at least 20%** of eligible subjects assigned to `"split": "holdout"`. Never fabricate birth times or events.
