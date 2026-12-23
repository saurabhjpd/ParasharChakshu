# V3 Predictive Benchmark Report

## 1. Reproducible Baseline (`validation_suite/first_marriage/`)

Reproduced inside `parasharchakshu-parashar-api`:
```sh
docker run --rm -v "$PWD:/work" -w /work -e PYTHONPATH=/work/src parasharchakshu-parashar-api python3 -m validation_suite.first_marriage.evaluate
```
- **Eligible births:** `19` (`437` annual rows, `1,748` quarterly snapshots)
- **Scored subjects:** `16`
- **Age-only baseline:** `70.31` mean percentile (`6 / 16` top-3 hits)
- **Combined (Age + Chart):** `67.76` mean percentile (`4 / 16` top-3 hits, `-2.56` pp, 95% CI `[-9.38, +4.55]`, `decision: REJECT`)

## 2. V2 (`a0fae9b`) vs V3 Impact on Timing Model

- V3 improves **descriptive correctness** (`0` keyword-inferred polarities, `0` false-positive principle matches, `41` atomic outcomes, targeted cancellations).
- **Important honest disclosure:** Because `sme_verified_scoring_rules` remains `0 / 8,082`, V3's descriptive improvements do **not** alter the numerical timing model (`affects_score = False`). Empirical predictive lift over baseline remains **none demonstrated**.
