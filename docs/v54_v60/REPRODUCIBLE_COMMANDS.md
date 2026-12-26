# V54–V60 Reproducible Commands

Run from `/tmp/pc_v36` with the private PostgreSQL environment loaded:

```bash
set -a && . ~/.parashar_secure/v36.env && set +a
export KNOWLEDGE_BACKEND=postgres PYTHONPATH=src:.
```

## 1. Master Acceptance Guard (4 Live API Charts + PostgreSQL Releases)

```bash
/tmp/pcvenv/bin/python scripts/v54_v60/verify_master_acceptance.py
```

## 2. Regenerate All 32 Measured XLSX Workbooks & Manifests

```bash
/tmp/pcvenv/bin/python scripts/v54_v60/generate_v54_v60_deliverables.py
```

## 3. Targeted Tests, Lint, Type Check & Architecture Guard

```bash
/tmp/pcvenv/bin/pytest -q tests/test_v52_research.py tests/test_v53_research.py tests/test_v54_v60_providers.py
/tmp/pcvenv/bin/ruff check src/parashar/decision_intelligence/ scripts/v54_v60/ tests/test_v54_v60_providers.py
/tmp/pcvenv/bin/mypy src/parashar
/tmp/pcvenv/bin/lint-imports
git diff --check
```

## 4. Full Repository Pytest Suite

```bash
/tmp/pcvenv/bin/pytest -q --junitxml=/tmp/parashar-v60-full.xml
```
