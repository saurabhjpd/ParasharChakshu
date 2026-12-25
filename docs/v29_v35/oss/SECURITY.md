# Security

- Zero `eval()`, `exec()`, or arbitrary code execution in JSON rule evaluation.
- Strict allowlist packaging (`scripts/package_v29_v35_oss.py`) fails closed if `.local-books`, `.pdf`, `passages.jsonl`, `search.sqlite`, or `.env` paths appear.
- Sensitive-content flags prevent deterministic claims regarding mortality, illness, or financial guarantees.
