"""Naam-akshar (name syllable) by nakshatra and pada. Data only, versioned.

Source: common North Indian tradition. Variants exist between texts and regions, so this table
is ASSUMED pending Astro SME review (spec FR-355, decision list D-09). Each entry: (latin, devanagari).
"""

from __future__ import annotations

NAAMAKSHAR_TABLE_VERSION = "0.1.0-assumed"

_RAW = """
chu चू|che चे|cho चो|la ला
li ली|lu लू|le ले|lo लो
a अ|i ई|u उ|e ए
o ओ|va वा|vi वी|vu वू
ve वे|vo वो|ka का|ki की
ku कू|gha घ|ng ङ|chha छ
ke के|ko को|ha हा|hi ही
hu हू|he हे|ho हो|da डा
di डी|du डू|de डे|do डो
ma मा|mi मी|mu मू|me मे
mo मो|ta टा|ti टी|tu टू
te टे|to टो|pa पा|pi पी
pu पू|sha ष|na ण|tha ठ
pe पे|po पो|ra रा|ri री
ru रू|re रे|ro रो|ta ता
ti ती|tu तू|te ते|to तो
na ना|ni नी|nu नू|ne ने
no नो|ya या|yi यी|yu यू
ye ये|yo यो|bha भा|bhi भी
bhu भू|dha धा|pha फा|dha ढा
bhe भे|bho भो|ja जा|ji जी
khi खी|khu खू|khe खे|kho खो
ga गा|gi गी|gu गू|ge गे
go गो|sa सा|si सी|su सू
se से|so सो|da दा|di दी
du दू|tha था|jha झा|na ञ
de दे|do दो|cha चा|chi ची
"""


def _parse() -> tuple[tuple[tuple[str, str], ...], ...]:
    rows = []
    for line in _RAW.strip().splitlines():
        cells = tuple((a, b) for a, b in (c.split(" ") for c in line.split("|")))
        assert len(cells) == 4
        rows.append(cells)
    assert len(rows) == 27
    return tuple(rows)


NAAMAKSHAR: tuple[tuple[tuple[str, str], ...], ...] = _parse()
