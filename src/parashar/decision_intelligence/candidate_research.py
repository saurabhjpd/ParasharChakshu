"""Opt-in candidate diagnostics. This module never writes production evidence or scores."""

from datetime import UTC, datetime
from math import isfinite
from typing import Any

from parashar.astrocore.annual_timing import offset
from parashar.astrocore.dasha import prana_periods, running_at, sookshma_periods
from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.panchang import vara_weekday_mon0
from parashar.astrocore.strength import REQUIRED_SHADBALA_RUPAS
from parashar.astrocore.sukshma import upagrahas
from parashar.astrocore.vargas import navamsa_sign, whole_sign_house
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.knowledge.planetary_nature_v44 import natural_nature
from parashar.knowledge.v45_chart_facts import (
    FULL_PLANET_NAME,
    ResearchBatch,
    evaluate_release_from_postgres,
    extract_chart_facts,
)
from parashar.timeephem.timeconv import julian_day_ut

RELEASE = "v52_research_01"


def add_relations(f: dict[str, Any], signs: dict[str, int], strong: dict[str, bool]) -> None:
    """Use complete whole-sign positions. Never infer absence from an incomplete chart."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    moon = f.get("MO.is_waxing")
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if natural_nature(p, moon_is_waxing=moon) in {"NATURAL_MALEFIC", "CONDITIONAL_MALEFIC"}
    }
    if moon is not None:
        f["ME.natural_nature"] = natural_nature(
            "ME", mercury_conjunct_malefic=any(signs[p] == signs["ME"] for p in malefics)
        )

    def aspect(p: str, target: int) -> bool:
        return parashari_aspect_strength(p, signs[p], target) == 1.0

    def relations(prefix: str, target: int, exclude: str | None = None) -> None:
        if moon is None:
            return
        for nature in ("benefic", "malefic"):
            bodies = {
                p
                for p in FULL_PLANET_NAME
                if p != exclude
                and f.get(f"{p}.natural_nature")
                in {f"NATURAL_{nature.upper()}", f"CONDITIONAL_{nature.upper()}"}
            }
            present = any(signs[p] == target for p in bodies)
            for key in (
                [f"has_{nature}", f"{nature}_occupied"]
                if exclude is None
                else [f"with_{nature}", f"conjunct_{nature}"]
            ):
                f[f"{prefix}.{key}"] = present
            # Only the seven classical grahas have unambiguous full aspects here.
            f[f"{prefix}.aspected_by_{nature}"] = any(
                aspect(p, target) for p in bodies - {"RA", "KE"}
            )

    for p in FULL_PLANET_NAME:
        relations(p, signs[p], p)
        if p in strong:
            f[f"{p}.is_strong"] = f[f"{p}.strength_strong"] = strong[p]
            f[f"{p}.is_weak"] = f[f"{p}.strength_weak"] = not strong[p]
        for q in FULL_PLANET_NAME:
            if p != q:
                f[f"{p}.conjunct_{q}"] = signs[p] == signs[q]
    md = f.get("dasha.md_lord")
    for h in range(1, 13):
        lord = f[f"L{h}.planet"]
        target = (f["lagna.sign"] + h - 2) % 12 + 1
        for prefix in (f"house.{h}", f"house_{h}", f"H{h}"):
            f[prefix + ".lord"] = lord
            relations(prefix, target)
        if md:
            f[f"dasha.md_lord_is_lord_{h}"] = md == lord
        aliases = [
            f"house_lord.{h}",
            f"house_lord_{h}",
            f"H{h}.lord",
            f"L{h}",
            f"house_{h}_lord",
            f"lord_{h}",
        ]
        if h == 1:
            aliases.append("lagna_lord")
        for prefix in aliases:
            for key in (
                "house",
                "house_from_lagna",
                "sign",
                "dignity",
                "is_strong",
                "is_weak",
                "combust",
                "retrograde",
                "with_benefic",
                "with_malefic",
                "aspected_by_benefic",
                "aspected_by_malefic",
                "d9_sign",
            ):
                if f"{lord}.{key}" in f:
                    f[f"{prefix}.{key}"] = f[f"{lord}.{key}"]
        for i in range(1, 13):
            other = f[f"L{i}.planet"]
            if other == lord:
                continue
            same = signs[lord] == signs[other]
            f[f"H{h}.lord.conjoined_with_house_lord_{i}"] = same
            f[f"house_lord_{h}.conjunct_lord_{i}"] = same
            f[f"H{h}.lord.aspected_by_house_lord_{i}"] = aspect(other, signs[lord])
    f["moon.house_from_lagna"] = f["MO.house"]
    for key in ("combust", "retrograde", "is_strong", "is_weak"):
        if f"{md}.{key}" in f:
            f["dasha_lord." + key] = f[f"{md}.{key}"]


def transit_contexts(signs: dict[str, int], moon_sign: int) -> dict[str, dict[str, Any]]:
    houses = {p: whole_sign_house(s, moon_sign) for p, s in signs.items() if p in FULL_PLANET_NAME}
    result = {}
    for p, h in houses.items():
        ctx: dict[str, Any] = {"transit.planet": FULL_PLANET_NAME[p], "transit.house_from_moon": h}
        if set(REQUIRED_SHADBALA_RUPAS) <= houses.keys():
            for i in range(1, 13):
                ctx[f"transit.vedha_occupied.house_{i}"] = any(
                    q != p and houses[q] == i and {p, q} not in ({"SU", "SA"}, {"MO", "ME"})
                    for q in REQUIRED_SHADBALA_RUPAS
                )
        result[FULL_PLANET_NAME[p]] = ctx
    return result


def research_snapshot(
    k: Kundali,
    pred: dict[str, Any],
    instant: datetime,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    gender: str,
    *,
    batch: ResearchBatch | None = None,
) -> dict[str, Any]:
    instant = instant.astimezone(UTC)
    t = offset(instant, k.birth_utc)
    maha, _, pd = running_at(k.dasha, t)[:3]
    sd = next(x for x in sookshma_periods(pd) if x.start <= t < x.end)
    pr = next(x for x in prana_periods(sd) if x.start <= t < x.end)
    md, ad, pl, sl, prl = pr.lords
    lagna = int(k.lagna["sign"])
    signs = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in FULL_PLANET_NAME}
    lon = {p["id"]: float(p["longitude"]) for p in k.planets}
    facts = extract_chart_facts(
        lagna,
        signs,
        md_lord=md,
        ad_lord=ad,
        pd_lord=pl,
        sukshma_lord=sl,
        prana_lord=prl,
        planet_degrees={p: v % 30 for p, v in lon.items()},
        planet_d9_signs={p: navamsa_sign(v) for p, v in lon.items()},
        planet_retrograde={
            p["id"]: p["retrograde"] for p in k.planets if isinstance(p.get("retrograde"), bool)
        },
        planet_combust={
            p["id"]: p["combust"] for p in k.planets if isinstance(p.get("combust"), bool)
        },
    )
    if gender in ("M", "F"):
        facts["native.gender"] = "MALE" if gender == "M" else "FEMALE"
    rupas_map = {
        p: float(v["rupas"])
        for p, v in pred.get("shadbala", {}).items()
        if p in REQUIRED_SHADBALA_RUPAS
        and isinstance(v, dict)
        and isinstance(v.get("rupas"), (float, int))
        and not isinstance(v["rupas"], bool)
        and isfinite(v["rupas"])
    }
    strong = {p: score >= REQUIRED_SHADBALA_RUPAS[p] for p, score in rupas_map.items()}
    add_relations(facts, signs, strong)
    annual = pred.get("varshaphal_summary", {}).get("active_mudda_lord")
    if annual:
        facts["annual_dasha.lord"] = annual
    sr = k.panchang["vara"].get("sunrise_utc")
    ss = k.panchang.get("sunset_utc")
    if sr and ss:
        _sr_dt = datetime.fromisoformat(sr)
        _ss_dt = datetime.fromisoformat(ss)
        facts["natal.birth_time_period"] = "DAY" if _sr_dt <= k.birth_utc < _ss_dt else "NIGHT"
    # Only use solar-derived points. The daytime slot estimate for Mandi is not a verified position.
    points = upagrahas(
        sr,
        ss,
        vara_weekday_mon0(k.panchang, k.birth_utc.weekday()),
        float(k.lagna["longitude"]),
        lon["SU"],
    )["aprakasha"]
    facts["_aprakasha_longitudes"] = dict(points)
    for name, v in points.items():
        facts[f"upagraha.{name}.house_from_lagna"] = whole_sign_house(int(v // 30) + 1, lagna)
    ephem_rows = {p.body: p for p in eph.positions(float(julian_day_ut(instant)), cfg)}
    current = {body: row.longitude for body, row in ephem_rows.items()}
    transits = {p: int(v // 30) + 1 for p, v in current.items()}
    facts["transit.contexts"] = transit_contexts(transits, signs["MO"])
    from parashar.decision_intelligence.extended_research import add_transits, extend
    from parashar.decision_intelligence.v54_v58_providers import (
        enrich_dasha_timing_facts,
        enrich_ph06_ph10_ukc3_ukc8_facts,
        enrich_ph07_ph13_facts,
        enrich_ph16_facts,
        enrich_sc03_chain_facts,
        enrich_sc04_to_sc07_facts,
        enrich_sc08_and_house_lord_facts,
        enrich_sc09_sc10_sc12_ukc4_facts,
        enrich_sc11_sc15_ph24_uk2_facts,
        enrich_v55_v58_facts,
        enrich_wave_a_sc_facts,
        enrich_wave_b_ph_facts,
        enrich_wave_c_facts,
        enrich_wave_d_facts,
        enrich_wave_e_facts,
        enrich_wave_f_facts,
        upagraha_slot_instants,
    )
    from parashar.knowledge.legacy_research import evaluate_legacy

    extend(facts, signs, lon)
    add_transits(facts, signs, lon["MO"], current)
    facts["lagna.longitude"] = float(k.lagna["longitude"])
    enrich_v55_v58_facts(facts, signs, lon)
    from parashar.astrocore.forecast import jd_to_utc
    from parashar.astrocore.markers import is_combust
    from parashar.contracts.dignity import NATURAL_ENEMIES, NATURAL_FRIENDS
    from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS
    from parashar.knowledge.v45_chart_facts import _dignity_for_sign

    if md in current and md in REQUIRED_SHADBALA_RUPAS:
        transit_sign = transits[md]
        dignity = _dignity_for_sign(md, transit_sign)
        if dignity == "NEUTRAL":
            ruler = SIGN_LORDS[transit_sign]
            if ruler in NATURAL_FRIENDS.get(md, ()):
                dignity = "FRIEND"
            elif ruler in NATURAL_ENEMIES.get(md, ()):
                dignity = "ENEMY"
        facts["transit.dasha_lord_dignity"] = dignity
        if md != "SU" and "SU" in current:
            md_retro = bool(ephem_rows[md].speed < 0)
            facts["transit.dasha_lord_combust"] = is_combust(
                md, current[md], current["SU"], md_retro
            )
    if md in REQUIRED_SHADBALA_RUPAS:
        md_rupas = rupas_map.get(md)
        if md_rupas is not None:
            ratio = float(md_rupas) / REQUIRED_SHADBALA_RUPAS[md]
            facts["dasha.md_lord.shadbala_tier"] = (
                "FULL" if ratio >= 1.0 else ("MEDIUM" if ratio >= 0.75 else "LOW")
            )
    if "MO" in lon and "SU" in lon:
        elong = (lon["MO"] - lon["SU"]) % 360.0
        facts["MO.is_full"] = 168.0 <= elong <= 180.0
    location = k.manifest["input"]
    lat, lng = float(location["latitude"]), float(location["longitude"])
    next_rise = None
    if ss and k.birth_utc >= datetime.fromisoformat(ss):
        jd = float(julian_day_ut(k.birth_utc))
        next_rise = min(
            (
                jd_to_utc(j)
                for j, kind in eph.sun_rise_set(jd, jd + 1.5, lat, lng)
                if kind == "rise"
            ),
            default=None,
        )
    slots = upagraha_slot_instants(
        sr, ss, k.birth_utc, vara_weekday_mon0(k.panchang, k.birth_utc.weekday()), next_rise
    )
    for up_name, up_dt in (slots or {}).items():
        up_asc = eph.ascendant(float(julian_day_ut(up_dt)), lat, lng, cfg) % 360
        up_sign = int(up_asc // 30) + 1
        facts[f"upagraha.{up_name}.longitude"] = up_asc
        facts[f"upagraha.{up_name}.sign"] = up_sign
        facts[f"upagraha.{up_name}.house_from_lagna"] = whole_sign_house(up_sign, lagna)
    for suffix in ("sign", "longitude", "house_from_lagna"):
        key = "upagraha.yamaghantaka." + suffix
        if key in facts:
            facts["upagraha.yamakantaka." + suffix] = facts[key]
    mandi_sign = facts.get("upagraha.mandi.sign")
    if mandi_sign is not None:
        m_disp = SIGN_LORDS[int(mandi_sign)]
        facts["upagraha.mandi.dispositor_house_from_lagna"] = facts.get(f"{m_disp}.house")
        facts["upagraha.mandi.dispositor_dignity"] = facts.get(f"{m_disp}.dignity")
        if m_disp in strong:
            facts["upagraha.mandi.dispositor_is_strong"] = strong[m_disp]
    enrich_dasha_timing_facts(facts, signs, current, md=md, ad=ad)
    enrich_ph16_facts(facts, signs, lon, strong, rupas_map)
    enrich_ph07_ph13_facts(facts, signs, lon, strong, rupas_map)
    enrich_sc08_and_house_lord_facts(facts, signs, lon)
    enrich_sc04_to_sc07_facts(facts, signs, lon, strong, md=md, ad=ad)
    enrich_sc09_sc10_sc12_ukc4_facts(facts, signs, lon, strong)
    enrich_sc03_chain_facts(facts, signs, lon, strong)
    enrich_sc11_sc15_ph24_uk2_facts(facts, signs, lon, pred.get("shadbala", {}))
    enrich_ph06_ph10_ukc3_ukc8_facts(facts, signs, lon, strong)
    enrich_wave_a_sc_facts(facts, signs, lon, strong, rupas_map)
    enrich_wave_b_ph_facts(facts, signs, lon, strong, md=md, ad=ad)
    enrich_wave_c_facts(facts, signs, lon, strong, rupas_map, current, md=md, ad=ad)
    facts["dasha.sequence_number"] = k.dasha.maha.index(maha) + 1
    enrich_wave_d_facts(facts, signs, lon, strong, rupas_map, current, md=md, ad=ad)
    enrich_wave_e_facts(facts, signs, lon, strong, rupas_map, current, md=md, ad=ad)
    enrich_wave_f_facts(
        facts,
        signs,
        lon,
        strong,
        rupas_map,
        md=md,
        ad=ad,
        local_time_str=str(location.get("local") or ""),
    )
    facts["dasha.md_phase"] = ("BEGINNING", "MIDDLE", "END")[
        int((t - maha.start) * 3 // maha.length)
    ]
    from parashar.decision_intelligence.v61_uk import research_contexts

    facts["_v61_transits"] = current
    facts["_v61_retro"] = {body: row.speed < 0 for body, row in ephem_rows.items()}
    facts["_v61_strengths"] = rupas_map
    facts["_v61_natal"] = lon
    exclude = getattr(eph, "eclipse_exclusions", None)
    if callable(exclude):
        facts.update(exclude(float(julian_day_ut(k.birth_utc))))
    ingress = pred.get("varshaphal_summary", {}).get("varsha_pravesh_utc")
    if ingress:
        annual_jd = float(julian_day_ut(datetime.fromisoformat(ingress)))
        annual_lon = eph.ascendant(annual_jd, lat, lng, cfg)
        if isfinite(annual_lon):
            facts["_v61_annual_asc"] = annual_lon % 360
    result = evaluate_release_from_postgres(RELEASE, facts, provider=research_contexts, batch=batch)
    result["legacy_research"] = evaluate_legacy(
        {
            "lagna": lagna,
            "period": {"md": md, "ad": ad, "pd": pl},
            "planets": [
                {
                    "id": p,
                    "sign": signs[p],
                    "d9_sign": facts[p + ".d9_sign"],
                    "lordships": [i for i in range(1, 13) if facts[f"L{i}.planet"] == p],
                    "shadbala_rupas": rupas_map.get(p),
                    "required_shadbala_rupas": REQUIRED_SHADBALA_RUPAS.get(p),
                }
                for p in signs
            ],
        }
    )
    result.update(
        as_of_utc=instant.isoformat(),
        period=list(pr.lords),
        affects_score=False,
        conventions=[
            "annual_dasha=Mudda",
            "strength=project Shadbala minimum",
            "shadbala_tier=FULL>=1.0x,MEDIUM>=0.75x,LOW<0.75x",
            "MO.is_full=exact Purnima tithi (168..180 deg)",
            "career_anchor=max Shadbala rupas among L1, MO, SU",
            "deep dignity=exact degree",
            "full aspects=seven grahas",
        ],
    )
    from parashar.decision_intelligence.v63_features import research_event_scores

    result["event_scores_v63"] = research_event_scores(result)
    return result
