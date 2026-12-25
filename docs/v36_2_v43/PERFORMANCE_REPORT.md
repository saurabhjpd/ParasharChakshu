# V36.2–V43 Runtime Performance Report

All timings measured on `127.0.0.1` against PostgreSQL `16.16` (`parashar_knowledge`, release `v36.0.0`) using Ranchi reference chart (`1985-07-04T09:10:00`, `Asia/Kolkata`, `23.3441, 85.3096`) with cold runtime cache invalidated before each call.

| Endpoint | JSON Mode (ms) | Postgres Mode (ms) | Semantic Parity |
|---|---:|---:|---|
| `POST /v1/kundali/predictive-matrix` | 2,077.7 | **945.2** | `EXACT` (`equal=True`) |
| `POST /v1/kundali/predict` | 664.8 | **647.5** | `EXACT` (sole diff: wall-clock `$.as_of_utc`) |
| `POST /v1/kundali/predictions/v27?lang=hi` | 20,249.9 | 20,507.4 | `EXACT` (`equal=True`) |
| `POST /v1/kundali/predictions/v27?lang=en` | 20,564.4 | **20,411.9** | `EXACT` (`equal=True`) |
| `POST /v1/kundali/report.pdf?lang=en` | — | 30,975.6 | Valid PDF (`1,321,864` bytes) |
| `POST /v1/kundali/report.pdf?lang=hi` | — | 30,458.2 | Valid PDF (`1,530,188` bytes) |

Note: `POST /v1/kundali/dasha-reading` returned `422` in both modes due to requiring its own request schema (not `BirthRequest`).
