# V3 CEO Report

| Measurement | V2 (`a0fae9b`) | V3 |
|---|---:|---:|
| Executable BPHS wave rules | 133 | 134 (`BPHS-W2-CH23-004` added) |
| Remaining `PROSE_ONLY` BPHS rules | 664 | 663 |
| Explicit outcome-level interpretations | 0 | **41** atomic outcomes (`38` rules) |
| Incorrect keyword polarity assignments | 6 (`CH23-004`, `CH14-002`, `CH17-001`, `CH16-009`, `CH21-007`, `CH22-006`) | **0** |
| False-positive principle matches | 0 | **0** (`22` `NOT_APPLICABLE`) |
| Invalid chart-wide cancellations | Present (`cancellations` chart-wide) | **0** (targeted to domain lords/karakas/active dasha) |
| Source-verified rules (SME + verse) | 0 | 0 |
| Tested Kundali scenarios | 4 | **104** ([test_v3_golden_100.py](file:///home/ubuntu/ParasharChakshu/tests/test_v3_golden_100.py)) |
| Empirically evaluated marriage subjects | 16 (`1,748` snapshots) | 16 (`1,748` snapshots) |
| Predictive performance vs baseline | `-2.56` pp (`REJECT`) | `-2.56` pp (`REJECT`, unchanged) |
