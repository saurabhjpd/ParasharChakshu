# Contributing

- Do not commit third-party PDFs, OCR dumps, translations, or personal birth data.
- Every rule must follow `schema.py` (`SCHEMA_VERSION = "1.0"`) with zero `eval()` expressions.
- Provide positive, negative, and missing-data fixtures for every new predicate or rule.
- Run `ruff check`, `mypy`, `lint-imports`, and `pytest` before submitting PRs.
