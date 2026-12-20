"""Parashari dignity tables (data only). Gap AG-01.

Sign numbers are 1-based (1 = Mesha). Moolatrikona is (sign, from_deg, to_deg), to_deg exclusive.
The Moon's Moolatrikona range differs between texts (3-30 here, some give 4-20); recorded as a
school setting in the manifest (AG-12).
"""

from __future__ import annotations

GRAHAS_7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")

OWN_SIGNS: dict[str, tuple[int, ...]] = {
    "SU": (5,),
    "MO": (4,),
    "MA": (1, 8),
    "ME": (3, 6),
    "JU": (9, 12),
    "VE": (2, 7),
    "SA": (10, 11),
}

MOOLATRIKONA: dict[str, tuple[int, float, float]] = {
    "SU": (5, 0.0, 20.0),
    "MO": (2, 3.0, 30.0),
    "MA": (1, 0.0, 12.0),
    "ME": (6, 15.0, 20.0),
    "JU": (9, 0.0, 10.0),
    "VE": (7, 0.0, 15.0),
    "SA": (11, 0.0, 20.0),
}

# Naisargika (natural) friendship, as in strength.py (BPHS Ch. 3).
NATURAL_FRIENDS: dict[str, frozenset[str]] = {
    "SU": frozenset({"MO", "MA", "JU"}),
    "MO": frozenset({"SU", "ME"}),
    "MA": frozenset({"SU", "MO", "JU"}),
    "ME": frozenset({"SU", "VE"}),
    "JU": frozenset({"SU", "MO", "MA"}),
    "VE": frozenset({"ME", "SA"}),
    "SA": frozenset({"ME", "VE"}),
}
NATURAL_ENEMIES: dict[str, frozenset[str]] = {
    "SU": frozenset({"VE", "SA"}),
    "MO": frozenset(),
    "MA": frozenset({"ME"}),
    "ME": frozenset({"MO"}),
    "JU": frozenset({"ME", "VE"}),
    "VE": frozenset({"SU", "MO"}),
    "SA": frozenset({"SU", "MO", "MA"}),
}

# Tatkalika (temporary) friendship: houses 2, 3, 4, 10, 11, 12 from the planet are friends.
TEMPORARY_FRIEND_HOUSES = frozenset({2, 3, 4, 10, 11, 12})

_RELATION_NAMES = {
    2: "ADHI_MITRA",
    1: "MITRA",
    0: "SAMA",
    -1: "SHATRU",
    -2: "ADHI_SHATRU",
}


def relation_code(body: str, other: str, signs: dict[str, int]) -> str:
    """Panchadha Maitri: relation of `body` to `other` (sign lord) from natural and temporary links.

    Score = natural (+1 friend, 0 neutral, -1 enemy) + temporary (+1 friend, -1 enemy).
    """
    if body == other:
        return "SELF"
    nat = (
        1
        if other in NATURAL_FRIENDS.get(body, frozenset())
        else (-1 if other in NATURAL_ENEMIES.get(body, frozenset()) else 0)
    )
    house = (signs[other] - signs[body]) % 12 + 1
    temp = 1 if house in TEMPORARY_FRIEND_HOUSES else -1
    return _RELATION_NAMES[nat + temp]
