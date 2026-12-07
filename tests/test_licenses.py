"""NFR-501 / ADR D-16: no AGPL or GPL anywhere in the runtime dependency closure.

LGPL and MPL are allowed only by explicit review. Dev-only oracles (pyswisseph) are not part of the closure.
"""

import re
from importlib import metadata

ROOTS = ["tzdata", "skyfield", "jplephem", "skyfield-data", "fastapi", "uvicorn"]
FORBIDDEN = re.compile(r"\b(AGPL|Affero|GPL-?[23]|GNU General Public)\b", re.IGNORECASE)
ALLOWED_PATTERN = re.compile(r"LGPL|Lesser", re.IGNORECASE)


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def closure(roots: list[str]) -> dict[str, metadata.Distribution]:
    seen: dict[str, metadata.Distribution] = {}
    stack = [norm(r) for r in roots]
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            continue
        seen[name] = dist
        for req in dist.requires or []:
            if "extra ==" in req:
                continue
            stack.append(norm(re.split(r"[ ;<>=!~\[(]", req.strip(), maxsplit=1)[0]))
    return seen


def license_text(dist: metadata.Distribution) -> str:
    md = dist.metadata
    parts = [md.get("License-Expression") or "", md.get("License") or ""]
    parts += [c for c in (md.get_all("Classifier") or []) if c.startswith("License ::")]
    return " | ".join(p for p in parts if p)


def test_no_copyleft_in_runtime_closure():
    bad = {}
    deps = closure(ROOTS)
    assert {"skyfield", "numpy", "fastapi"} <= set(deps), sorted(
        deps
    )  # guard against a vacuous pass
    for name, dist in deps.items():
        text = license_text(dist)
        if FORBIDDEN.search(text) and not ALLOWED_PATTERN.search(text):
            bad[name] = text[:120]
    assert not bad, bad


def test_oracle_is_not_in_runtime_closure():
    assert "pyswisseph" not in closure(ROOTS) and "pyjhora" not in closure(ROOTS)
