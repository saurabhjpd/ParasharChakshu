# Deliverable I — Golden & Adversarial Chart Findings

Executed live inside `parashar-api` (`SkyfieldEphemeris` DE440s) across 6 diverse charts (`C1`–`C6`) covering cusp sensitivity, functional malefic Dasha, Yogakaraka Lagna, and Dusthana Moon:

| Chart | Lagna & 15m Stability | Engine Output (`P / C / A / T` & Top Rules) | What an Experienced Practitioner Notices / Missing |
|---|---|---|---|
| **C1 (`1990-05-15 10:30` Delhi)** | Cancer `9.88°` (`L=1.0, D9=0.51, D10=0.46`) | `SU-RA-SA`; Career `0.67/0.57/0.0/0.50`; Top: `R-SYN-0007, R-SC-0004, R-SUBJ-0007` | `R-BJ-0006/0009` failed to fire due to `combust.state == "CLEAR"` vs `"NO"` bug. `D9`/`D10` stability is `~0.50` at ±15m. |
| **C2 (`1990-04-20 06:15` Delhi)** | Aries `12.49°` (`L=1.0, D9=0.34, D10=0.32`) | `MA-JU-ME`; Health `0.72/0.59/0.0/0.69`; Top: `R-TIM-0001, R-SYN-0007, R-TIM-0019, R-BJ-0005` | `R-BJ-0005` (D10 Mercury) surfaced in Top 4 despite `D10` stability being only `0.32`! |
| **C3 (`1988-11-05 05:30` Mumbai)** | Libra `2.02°` (`L=0.78, D9=0.46, D10=0.41`) | `SU-MO-SA`; Career `0.73/0.51/0.55/0.64`; Top: `R-JAI-0005, R-TIM-0018, R-TIM-0020` | Lagna at `2.02°` has `0.78` stability at ±15m; `R-BPHS-0014` treats Yogakaraka Saturn as challenging if running SA MD. |
| **C4 (`1995-02-12 12:15` Lucknow)** | Taurus `13.59°` (`L=1.0, D9=0.41, D10=0.39`) | `JU-JU-SU`; Wealth `0.74/0.52/0.0/0.61`; Top: `R-JAI-0010, R-TIM-0016, R-TIM-0018` | **Critical:** Running `JU-JU` MD/AD for Taurus Lagna (where Jupiter is 8th & 11th lord — functional malefic/maraka), yet Wealth shows `A=0.0` (zero affliction) and `R-BPHS-0013` treats JU MD as unconditionally good! |
| **C5 (`1991-07-01 23:58` Kolkata)** | Pisces `25.59°` (`L=0.95, D9=0.34, D10=0.29`) | `MA-MO-VE`; Career `0.82/0.54/0.0/0.56`; Top: `R-TIM-0001, R-JAI-0005, R-TIM-0018` | `D10` stability is `0.29` (highly sensitive); `R-JAI-0005` repeats in Top 4. |
| **C6 (`1993-09-18 16:40` Chennai)** | Aquarius `6.64°` (`L=1.0, D9=0.39, D10=0.32`) | `MA-SU-MO`; Wealth `0.56/0.52/0.0/0.38`; Top: `R-JAI-0005, R-TIM-0021, R-SYN-0007, R-VAR-0005` | Moon Paksha (waxing/waning) and Nakshatra-lord chain not exposed; `R-VAR-0005` (D10) ranks Top 4 despite `D10` stability `0.32`. |

**Expert Review Requirement (`T12`):** Synthetic/adversarial testing confirms calculation determinism and exposes the 4 reasoning bugs above, but **cannot substitute for human SME blind labels** on real-life charts.
