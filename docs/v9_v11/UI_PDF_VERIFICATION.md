# V9–V11 UI & PDF Verification

- Live production container was **not** redeployed per contract (`Do not redeploy the existing live production container`).
- Matrix API schema is backward-compatible (`bphs_classical_v9_v11` rows carry `affects_score: False`, `domains`, `direction`, `en`, `hi`, `evaluation_trace`).
- Existing English & Hindi PDF pipelines remain untouched.
