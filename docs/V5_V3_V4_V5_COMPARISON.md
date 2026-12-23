# V3 vs. V4 vs. V5 Measured Comparison

**Reference Birth Instant:** `1990-05-15T05:00:00Z` · **Prediction Instant:** `2015-11-03T00:00:00Z` (`MD=RA, AD=JU, PD=VE`)

| Metric | V3 (`c029d11`) | V4 (`45d2f24`) | V5 |
|---|---:|---:|---:|
| Explicit atomic outcomes | 41 | 41 | **86** *(across 79 rules)* |
| SG matched BPHS directional (`SUPPORT` / `CAUTION`) | ~8 | +1 SUPPORT (15 NEUTRAL) | **17 SUPPORT / 5 CAUTION / 8 NEUTRAL prereqs** |
| LD matched BPHS directional (`SUPPORT` / `CAUTION`) | ~8 | +1 SUPPORT (18 NEUTRAL) | **20 SUPPORT / 3 CAUTION / 8 NEUTRAL prereqs** |
| SG domains with active evidence | — | — | **11 / 15** |
| LD domains with active evidence | — | — | **12 / 15** |
| Dedicated 20-event models active (SG / LD) | 0 | 0 | **18 / 20 (SG)** · **19 / 20 (LD)** |
| Rule ablation (`SG`, 85 matched) | — | — | **5 judgement contributors · 20 outcome contributors** |
| Strict structured cancellation (zero string match) | No | Partial string match | **Yes (`adverse_condition == 'DEBILITATED'`)** |
| Rules eligible for numerical scoring | 0 | 0 | **0** *(fail-closed)* |
