# Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
PYTHONPATH=src:. pytest -q tests/test_v29_v35_classical_engine.py
```

Optional private datasets may be mounted under `.local-books/` (Git-excluded); the engine degrades gracefully when absent.
