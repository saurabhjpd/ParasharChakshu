"""V29-V35 universal predicate registry with documented calculation sources."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PredicateSpec:
    name: str
    category: str
    supported: bool
    source_fn: str
    dependency: str


PREDICATE_SPECS: tuple[PredicateSpec, ...] = (
    # Period
    PredicateSpec("MAHADASHA", "PERIOD", True, "fact_adapter.period.md", "dasha"),
    PredicateSpec("ANTARDASHA", "PERIOD", True, "fact_adapter.period.ad", "dasha"),
    PredicateSpec("PRATYANTARDASHA", "PERIOD", True, "fact_adapter.period.pd", "dasha"),
    PredicateSpec("PERIOD_PHASE", "PERIOD", True, "timing.resolve_period_phase", "dasha_bounds"),
    PredicateSpec("PERIOD_ELAPSED", "PERIOD", True, "timing.resolve_period_phase", "dasha_bounds"),
    PredicateSpec("PERIOD_REMAINING", "PERIOD", True, "timing.resolve_period_phase", "dasha_bounds"),
    # Position
    PredicateSpec("SIGN", "POSITION", True, "fact_adapter.planet.sign", "d1"),
    PredicateSpec("LAGNA", "POSITION", True, "fact_adapter.lagna", "d1"),
    PredicateSpec("HOUSE_FROM_LAGNA", "POSITION", True, "whole_sign_house(sign, lagna)", "d1"),
    PredicateSpec("HOUSE_FROM_MOON", "POSITION", True, "whole_sign_house(sign, moon)", "d1"),
    PredicateSpec("HOUSE_FROM_SUN", "POSITION", True, "whole_sign_house(sign, sun)", "d1"),
    PredicateSpec("HOUSE_FROM_MD", "POSITION", True, "whole_sign_house(sign, md)", "d1+dasha"),
    PredicateSpec("HOUSE_FROM_AD", "POSITION", True, "whole_sign_house(sign, ad)", "d1+dasha"),
    PredicateSpec("HOUSE_FROM_PLANET", "POSITION", True, "whole_sign_house(sign, ref)", "d1"),
    PredicateSpec("HOUSE_FROM_HOUSE", "POSITION", True, "whole_sign_house(h, ref_h)", "d1"),
    PredicateSpec("KENDRA", "POSITION", True, "house in (1,4,7,10)", "d1"),
    PredicateSpec("TRIKONA", "POSITION", True, "house in (1,5,9)", "d1"),
    PredicateSpec("DUSTHANA", "POSITION", True, "house in (6,8,12)", "d1"),
    PredicateSpec("UPACHAYA", "POSITION", True, "house in (3,6,10,11)", "d1"),
    PredicateSpec("MARAKA", "POSITION", True, "house in (2,7)", "d1"),
    # Ownership & Relationships
    PredicateSpec("HOUSE_LORD", "OWNERSHIP", True, "fact_adapter.house_lord", "d1"),
    PredicateSpec("HOUSE_LORD_PLACEMENT", "OWNERSHIP", True, "fact_adapter.house_lord_house", "d1"),
    PredicateSpec("SIGN_LORD", "OWNERSHIP", True, "SIGN_LORD[sign]", "d1"),
    PredicateSpec("FUNCTIONAL_NATURE", "OWNERSHIP", True, "functional_nature(lagna)", "d1"),
    PredicateSpec("YOGAKARAKA", "OWNERSHIP", True, "functional_nature(lagna)", "d1"),
    PredicateSpec("NATURAL_FRIEND", "RELATIONSHIP", True, "fact_adapter.sign_relationship", "d1"),
    PredicateSpec("NATURAL_ENEMY", "RELATIONSHIP", True, "fact_adapter.sign_relationship", "d1"),
    PredicateSpec("TEMPORAL_RELATIONSHIP", "RELATIONSHIP", False, "panchadha_maitri", "pending_wiring"),
    PredicateSpec("COMPOUND_RELATIONSHIP", "RELATIONSHIP", False, "panchadha_maitri", "pending_wiring"),
    PredicateSpec("EXCHANGE", "RELATIONSHIP", True, "fact_adapter.parivartana", "d1"),
    # Planetary Attributes
    PredicateSpec("DIGNITY", "ATTRIBUTE", True, "fact_adapter.planet.dignity", "d1"),
    PredicateSpec("EXALTED", "ATTRIBUTE", True, "dignity == EXALTED", "d1"),
    PredicateSpec("DEBILITATED", "ATTRIBUTE", True, "dignity == DEBILITATED", "d1"),
    PredicateSpec("OWN_SIGN", "ATTRIBUTE", True, "dignity == OWN", "d1"),
    PredicateSpec("MOOLATRIKONA", "ATTRIBUTE", True, "dignity == MOOLATRIKONA", "d1"),
    PredicateSpec("COMBUST", "ATTRIBUTE", True, "fact_adapter.planet.combust", "d1"),
    PredicateSpec("RETROGRADE", "ATTRIBUTE", True, "fact_adapter.planet.retrograde", "d1"),
    PredicateSpec("PLANETARY_WAR", "ATTRIBUTE", False, "graha_yuddha", "requires_explicit_separation"),
    PredicateSpec("STRENGTH", "ATTRIBUTE", True, "fact_adapter.planet.shadbala_ratio", "shadbala"),
    PredicateSpec("SHADBALA", "ATTRIBUTE", True, "fact_adapter.planet.shadbala_rupas", "shadbala"),
    PredicateSpec("BHAVA_BALA", "ATTRIBUTE", False, "bhava_bala", "not_in_base_kundali"),
    PredicateSpec("AVASTHA", "ATTRIBUTE", True, "fact_adapter.planet.baladi", "d1"),
    # Influence
    PredicateSpec("CONJUNCTION", "INFLUENCE", True, "same_whole_sign", "d1"),
    PredicateSpec("BENEFIC_CONJUNCTION", "INFLUENCE", True, "natural_benefic_same_sign", "d1"),
    PredicateSpec("MALEFIC_CONJUNCTION", "INFLUENCE", True, "natural_malefic_same_sign", "d1"),
    PredicateSpec("PLANETARY_ASPECT", "INFLUENCE", True, "graha_drishti_full", "d1"),
    PredicateSpec("BENEFIC_ASPECT", "INFLUENCE", True, "natural_benefic_drishti", "d1"),
    PredicateSpec("MALEFIC_ASPECT", "INFLUENCE", True, "natural_malefic_drishti", "d1"),
    PredicateSpec("GRAHA_DRISHTI", "INFLUENCE", True, "graha_drishti_full", "d1"),
    PredicateSpec("RASHI_DRISHTI", "INFLUENCE", False, "jaimini.rashi_drishti", "opt_in_jaimini"),
    PredicateSpec("ARGALA", "INFLUENCE", False, "jaimini.argala_analysis", "opt_in_jaimini"),
    # Divisional Charts
    PredicateSpec("D1", "VARGA", True, "planet.sign", "d1"),
    PredicateSpec("D9", "VARGA", True, "planet.d9_sign", "d9"),
    PredicateSpec("D10", "VARGA", True, "vargas.D10", "d10"),
    PredicateSpec("D2", "VARGA", True, "vargas.D2", "vargas"),
    PredicateSpec("D3", "VARGA", True, "vargas.D3", "vargas"),
    PredicateSpec("D4", "VARGA", True, "vargas.D4", "vargas"),
    PredicateSpec("D7", "VARGA", True, "vargas.D7", "vargas"),
    PredicateSpec("D12", "VARGA", True, "vargas.D12", "vargas"),
    PredicateSpec("D16", "VARGA", True, "vargas.D16", "vargas"),
    PredicateSpec("D20", "VARGA", True, "vargas.D20", "vargas"),
    PredicateSpec("D24", "VARGA", True, "vargas.D24", "vargas"),
    PredicateSpec("D27", "VARGA", True, "vargas.D27", "vargas"),
    PredicateSpec("D30", "VARGA", True, "vargas.D30", "vargas"),
    PredicateSpec("D40", "VARGA", True, "vargas.D40", "vargas"),
    PredicateSpec("D45", "VARGA", True, "vargas.D45", "vargas"),
    PredicateSpec("D60", "VARGA", True, "vargas.D60", "vargas"),
    PredicateSpec("VARGOTTAMA", "VARGA", True, "d1_sign == d9_sign", "d1+d9"),
    PredicateSpec("VIMSHOPAKA", "VARGA", False, "vimshopaka", "not_wired"),
    PredicateSpec("VAISHESHIKAMSHA", "VARGA", False, "vaisheshikamsha", "not_wired"),
)

SUPPORTED_PREDICATES: frozenset[str] = frozenset(p.name for p in PREDICATE_SPECS if p.supported)
UNSUPPORTED_PREDICATES: frozenset[str] = frozenset(p.name for p in PREDICATE_SPECS if not p.supported)
