"""Name-syllable lookup and name validation (FR-355 Naam-akshar)."""

from __future__ import annotations

from parashar.contracts.naamakshar import NAAMAKSHAR


def syllable_for(nakshatra: int, pada: int) -> tuple[str, str]:
    """(latin, devanagari) syllable for a nakshatra 1..27 and pada 1..4."""
    return NAAMAKSHAR[nakshatra - 1][pada - 1]


def name_matches(name: str, nakshatra: int, pada: int) -> bool:
    """True if the name starts with the syllable for this nakshatra pada (Latin or Devanagari)."""
    latin, deva = syllable_for(nakshatra, pada)
    n = name.strip().lower()
    if not n:
        return False
    return n.startswith(latin) or name.strip().startswith(deva)
