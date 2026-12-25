"""V29-V35 cached immutable loader for optional private classical datasets."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from parashar.knowledge.classical_engine.validation import validate_rule_set

_CACHE: dict[str, tuple[str, dict[str, Any]]] = {}


def load_rule_bundle(bundle_path: Path | None = None) -> dict[str, Any]:
    """Load and validate a rule bundle from PostgreSQL or JSON with cache invalidation."""
    from parashar.knowledge.pg_backend_bridge import (
        active_backend_mode,
        active_release_code,
        pg_load_v35_rules,
        record_shadow_diff,
    )

    mode = active_backend_mode()
    if mode == "postgres" and bundle_path is None:
        return pg_load_v35_rules(active_release_code())

    path = bundle_path if bundle_path is not None else Path(".local-books/v29_v35/canonical_rules.json")
    if not path.is_file():
        return {
            "available": False,
            "path": str(path),
            "version": None,
            "sha256": None,
            "rules": [],
            "validation": {"valid": True, "total_rules": 0, "error_count": 0},
        }
    raw_bytes = path.read_bytes()
    digest = hashlib.sha256(raw_bytes).hexdigest()
    key = str(path.resolve())
    cached = _CACHE.get(key)
    if cached and cached[0] == digest:
        return cached[1]
    data = json.loads(raw_bytes.decode("utf-8"))
    rules = data.get("rules", data) if isinstance(data, dict) else data
    val = validate_rule_set(rules)
    result = {
        "available": True,
        "path": str(path),
        "version": data.get("version", "1.0") if isinstance(data, dict) else "1.0",
        "sha256": digest,
        "rules": rules,
        "validation": val,
    }
    _CACHE[key] = (digest, result)
    if mode == "shadow" and bundle_path is None:
        pg_res = pg_load_v35_rules(active_release_code())
        record_shadow_diff("classical_engine.load_rule_bundle", len(rules), len(pg_res.get("rules", [])))
    return result


def clear_loader_cache() -> None:
    _CACHE.clear()
