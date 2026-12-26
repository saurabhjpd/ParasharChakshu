"""Whole-sign and divisional facts for the opt-in V52 research adapter."""

from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.gochara import tara_bala
from parashar.astrocore.strength import REQUIRED_SHADBALA_RUPAS
from parashar.astrocore.vargas import varga_sign
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS
from parashar.knowledge.v45_chart_facts import FULL_PLANET_NAME, OWN_SIGNS


def extend(f: dict[str, Any], s: dict[str, int], lon: dict[str, float]) -> None:
    if not FULL_PLANET_NAME.keys() <= s.keys():
        return
    lag = f["lagna.sign"]
    classical = set(REQUIRED_SHADBALA_RUPAS)

    def modality(sign: int) -> str:
        return ("MOVABLE", "FIXED", "DUAL")[(sign - 1) % 3]

    def aspect(p: str, t: int) -> bool:
        return p in classical and parashari_aspect_strength(p, s[p], t) == 1

    f["lagna.modality"] = modality(lag)
    f["sankhya.occupied_sign_count_7_planets"] = len({s[p] for p in classical})
    for label in ("EXALTED", "DEBILITATED"):
        f["chart." + label.lower() + "_planet_count"] = sum(
            f[p + ".dignity"] == label for p in classical
        )
    f["chart.planets_exalted_or_own_in_kendra_count"] = sum(
        f[p + ".house"] in (1, 4, 7, 10)
        and (f[p + ".dignity"] == "EXALTED" or s[p] in OWN_SIGNS[p])
        for p in classical
    )
    groups = {
        nature: {
            p
            for p in s
            if f.get(p + ".natural_nature")
            in ("NATURAL_" + nature.upper(), "CONDITIONAL_" + nature.upper())
        }
        for nature in ("benefic", "malefic")
    }
    contexts: list[dict[str, Any]] = []
    f["planet.contexts"] = contexts
    f["chart.debilitated_planets_count"] = f["chart.debilitated_planet_count"]

    def hemmed(target: int, bodies: set[str]) -> bool:
        return {(target - 2) % 12 + 1, target % 12 + 1} <= {s[q] for q in bodies}

    for p, name in FULL_PLANET_NAME.items():
        sign = s[p]
        d9 = f[p + ".d9_sign"]
        attrs = {k[len(p) + 1 :]: v for k, v in f.items() if k.startswith(p + ".")}
        attrs.update(
            modality=modality(sign),
            d9_modality=modality(d9),
            rashi_parity="ODD" if sign % 2 else "EVEN",
            in_kendra=attrs["house"] in (1, 4, 7, 10),
            in_trikona=attrs["house"] in (1, 5, 9),
            sign_lord=SIGN_LORDS[sign],
            navamsha_lord=FULL_PLANET_NAME[SIGN_LORDS[d9]],
        )
        attrs["d9_lord.house"] = f[SIGN_LORDS[d9] + ".house"]
        if p in classical:
            attrs["in_own_sign"] = sign in OWN_SIGNS[p]
            attrs["in_own_navamsha"] = d9 in OWN_SIGNS[p]
            attrs["in_own_trimshamsha"] = varga_sign(lon[p], 30) in OWN_SIGNS[p]
        attrs["house_from_jupiter"] = (sign - s["JU"]) % 12 + 1
        attrs["aspected_by_jupiter"] = p != "JU" and aspect("JU", sign)
        attrs["aspected_by_own_dispositor"] = aspect(SIGN_LORDS[sign], sign)
        attrs["d9_debilitated"] = attrs["d9_dignity"] == "DEBILITATED"
        attrs["in_benefic_navamsa"] = SIGN_LORDS[d9] in groups["benefic"]
        if p in classical:
            attrs["own_drekkana"] = varga_sign(lon[p], 3) in OWN_SIGNS[p]
        attrs["vargottama"] = sign == d9
        attrs["sign_modality"] = attrs["modality"]
        attrs["sign_parity"] = attrs["rashi_parity"]
        attrs["navamsha_dignity"] = attrs["d9_dignity"]
        attrs["house_from_sun"] = (sign - s["SU"]) % 12 + 1
        attrs["dispositor_house"] = f[SIGN_LORDS[sign] + ".house"]
        attrs["d9_lord_house"] = attrs["d9_lord.house"]
        attrs["d9_lord_sign"] = s[SIGN_LORDS[d9]]
        attrs["d9_lord_dignity"] = f[SIGN_LORDS[d9] + ".dignity"]
        attrs["d9_lord.dignity"] = attrs["d9_lord_dignity"]
        attrs["hora_lord"] = FULL_PLANET_NAME[SIGN_LORDS[varga_sign(lon[p], 2)]]
        if "in_own_navamsha" in attrs:
            attrs["own_navamsha"] = attrs["in_own_navamsha"]
        for key in ("strong", "weak", "combust", "retrograde"):
            if "is_" + key in attrs:
                attrs[key] = attrs["is_" + key]
            if key in attrs:
                attrs["is_" + key] = attrs[key]
        for q, other_sign in s.items():
            if q == p:
                continue
            attrs["conjoined_with_" + q] = other_sign == sign
            if q in classical:
                attrs["aspected_by_" + q] = aspect(q, sign)
        for i in range(1, 13):
            other = f[f"L{i}.planet"]
            if other == p:
                continue
            attrs[f"conjoined_with_house_lord_{i}"] = s[other] == sign
            attrs[f"aspected_by_house_lord_{i}"] = aspect(other, sign)
            attrs[f"conjunct_lord_{i}"] = s[other] == sign
        for nature, g in groups.items():
            if f.get(p + ".natural_nature"):
                attrs["is_" + nature] = p in g
            if "with_" + nature in attrs:
                attrs[nature + "_conjunct"] = attrs["with_" + nature]
                attrs[nature + "_associated"] = attrs["with_" + nature]
                attrs[nature + "_aspect"] = attrs["aspected_by_" + nature]
                attrs[nature + "_association_or_aspect"] = (
                    attrs["with_" + nature] or attrs["aspected_by_" + nature]
                )
                attrs["hemmed_by_" + nature + "s"] = hemmed(sign, g)
                attrs["in_" + nature + "_sign"] = SIGN_LORDS[sign] in g
                attrs["d9_lord.is_" + nature] = SIGN_LORDS[d9] in g
                attrs["is_natural_" + nature] = p in g
        if p in classical:
            houses = [h for h in range(1, 13) if f[f"L{h}.planet"] == p]
            attrs["is_kendra_lord"] = bool({1, 4, 7, 10}.intersection(houses))
            attrs["is_dusthana_lord"] = bool({6, 8, 12}.intersection(houses))
            for h in houses:
                contexts.append(
                    {
                        "planet." + key: v
                        for key, v in dict(attrs, code=p, id=name, name=name, lords_house=h).items()
                    }
                )
        prefixes = [p, "planet." + p, "planet." + name, "planet." + name.lower(), name.lower()]
        if p == SIGN_LORDS[lag]:
            prefixes.append("lagna_lord")
        if p == f.get("dasha.md_lord"):
            prefixes.extend(["dasha_lord", "mahadasha_lord"])
        if p == f.get("dasha.ad_lord"):
            prefixes.append("antardasha_lord")
        for level in ("md", "ad", "pd"):
            if f.get("dasha." + level + "_lord") == p:
                prefixes.append("dasha." + level + "_lord")
                for nature, g in groups.items():
                    if p in g:
                        f["dasha." + level + "_lord_nature"] = nature.upper()
                        f["dasha." + level + "_lord_is_malefic"] = nature == "malefic"
        for i in range(1, 13):
            if f[f"L{i}.planet"] == p:
                ordinal = [
                    "first",
                    "second",
                    "third",
                    "fourth",
                    "fifth",
                    "sixth",
                    "seventh",
                    "eighth",
                    "ninth",
                    "tenth",
                    "eleventh",
                    "twelfth",
                ][i - 1]
                prefixes.extend(
                    [
                        f"house_lord.{i}",
                        f"house_lord_{i}",
                        f"house_{i}_lord",
                        f"bhava_lord.{i}",
                        f"H{i}.lord",
                        f"L{i}",
                        f"lord_{i}",
                        ordinal + "_lord",
                    ]
                )
        for prefix in prefixes:
            for key, v in attrs.items():
                f.setdefault(prefix + "." + key, v)
    md = f["dasha.md_lord"]
    ad = f["dasha.ad_lord"]
    f["dasha.md_lord_eq_ad_lord"] = md == ad
    f["dasha_lord.planet"] = FULL_PLANET_NAME[md]
    f["dasha.ad_lord_dignity"] = f[ad + ".dignity"]
    f["dasha_lord.aspects_house_8"] = aspect(md, (lag + 6) % 12 + 1) if md in classical else None
    f["dasha_lord.conjunct_rahu"] = md != "RA" and s[md] == s["RA"]
    for key in ("weak", "strong"):
        if md + "." + key in f:
            f["dasha.md_lord_" + key] = f[md + "." + key]
            f["dasha_lord." + key + "_natal"] = f[md + "." + key]
    tara = tara_bala(int(lon[md] * 27 / 360) + 1, int(lon["MO"] * 27 / 360) + 1)
    f["dasha_lord.tara_from_janma_nakshatra"] = tara["tara"]
    f["dasha.md_lord_tara"] = f["dasha.tara_from_janma"] = tara["name"]["en"].upper()
    lords = {i: f[f"L{i}.planet"] for i in range(1, 13)}
    f["dasha.md_lord_is_maraka_lord"] = md in {lords[2], lords[7]}
    f["dasha.lord_is_4th_lord_from_lagna"] = md == lords[4]
    f["dasha.lord_is_4th_lord_navamsha_lord"] = md == SIGN_LORDS[f[lords[4] + ".d9_sign"]]
    f["dasha.lord_occupies_aspects_or_rules_7th"] = (
        f[md + ".house"] == 7 or md == lords[7] or aspect(md, (lag + 5) % 12 + 1)
    )
    f["yoga.lord_9_conjunct_lord_10"] = f["yoga.lords_9_10_conjunct"] = (
        lords[9] != lords[10] and s[lords[9]] == s[lords[10]]
    )
    f["yoga.kendra_lord_conjunct_trikona_lord"] = any(
        lords[i] != lords[j] and s[lords[i]] == s[lords[j]]
        for i in (1, 4, 7, 10)
        for j in (1, 5, 9)
    )
    exchanges = [
        {i, j}
        for i, p in lords.items()
        for j, q in lords.items()
        if i < j and p != q and f[p + ".house"] == j and f[q + ".house"] == i
    ]
    f["yoga.lords_9_10_exchange"] = {9, 10} in exchanges
    f["parivartana.has_dainya_exchange"] = any(h & {6, 8, 12} for h in exchanges)
    f["parivartana.has_khala_exchange"] = any(3 in h and not h & {6, 8, 12} for h in exchanges)
    f["parivartana.has_maha_exchange"] = any(not h & {3, 6, 8, 12} for h in exchanges)
    for h in range(1, 13):
        target = (lag + h - 2) % 12 + 1
        for prefix in (f"H{h}", f"house_{h}", f"house.{h}", f"bhava.{h}"):
            f[prefix + ".planet_count"] = sum(v == target for v in s.values())
            f[prefix + ".occupied_or_aspected"] = target in s.values() or any(
                aspect(p, target) for p in classical
            )
            f[prefix + ".sign"] = target
            f[prefix + ".sign_modality"] = modality(target)
            for q in classical:
                f[prefix + ".aspected_by_" + q] = aspect(q, target)
            if sum(map(len, groups.values())) != 9:
                continue
            for nature, g in groups.items():
                count = sum(s[p] == target for p in g)
                f[prefix + "." + nature + "_count"] = count
                f[prefix + ".with_" + nature] = bool(count)
                f[prefix + "." + nature + "_associated"] = bool(count)
                f[prefix + ".multiple_" + nature + "s"] = count >= 2
                f[prefix + ".aspected_by_" + nature] = any(aspect(q, target) for q in g)
                f[prefix + ".hemmed_by_" + nature + "s"] = hemmed(target, g)
                if nature == "malefic":
                    f[prefix + ".in_papakartari"] = hemmed(target, g)
                f[prefix + ".occupied_by_natural_" + nature] = bool(count)
                f[prefix + "." + nature + "_association_or_aspect"] = bool(count) or any(
                    aspect(q, target) for q in g
                )
    for ref, body, label in (("MO", "sun", "lunar_yoga"), ("SU", "moon", "solar_yoga")):
        for distance, side in ((1, "2nd"), (-1, "12th")):
            nearby = {p for p in classical - {"SU", "MO"} if (s[p] - s[ref]) % 12 == distance % 12}
            for key in ("planets", "any_planet"):
                f[f"{label}.{key}_in_{side}_excluding_{body}"] = bool(nearby)
            if sum(map(len, groups.values())) == 9:
                for nature, bodies in groups.items():
                    f[f"{label}.{nature}_in_{side}_excluding_{body}"] = bool(nearby & bodies)
    for nature, bodies in groups.items():
        if sum(map(len, groups.values())) != 9:
            continue
        f["lagna.with_" + nature] = any(s[p] == lag for p in bodies)
        f["lagna.aspected_by_" + nature] = any(aspect(p, lag) for p in bodies)
        f["kendra.has_" + nature] = any((s[p] - lag) % 3 == 0 for p in bodies)
        f[nature + "s.all_in_kendra"] = all((s[p] - lag) % 3 == 0 for p in bodies)


def add_transits(
    f: dict[str, Any], signs: dict[str, int], moon: float, current: dict[str, float]
) -> None:
    from parashar.astrocore.strength import ashtakavarga

    av = ashtakavarga(f["lagna.sign"], signs)
    bav = av["bav"]
    sav = av["sav"]
    # Signed inclusive offsets from the Phaladeepika transit conditions.
    offsets = {"SU": 12, "MA": 3, "JU": 6, "SA": 8, "VE": -5, "ME": -7, "RA": -9, "MO": -22}
    if "L1.planet" in f:
        lord = f["L1.planet"]
        if lord in current:
            house = (int(current[lord] // 30) + 1 - f["lagna.sign"]) % 12 + 1
            f["transit.lagna_lord.house_from_lagna"] = f["transit.lagna_lord_house"] = house
            f["transit.lagna_lord.in_5th_lord_sign"] = (
                int(current[lord] // 30) + 1 == signs[f["L5.planet"]]
            )
        for body, label, h in (
            ("JU", "jupiter", 7),
            ("VE", "venus", 1),
            (f["L7.planet"], "house_7_lord", 1),
        ):
            if body not in current:
                continue
            ref = "lagna" if h == 1 else "7th"
            sign = int(current[body] // 30) + 1
            f[f"transit.{label}.in_trikona_of_{ref}_lord_navamsha"] = (
                sign - f[f"L{h}.d9_sign"]
            ) % 4 == 0
        if "JU" in current:
            f["transit.jupiter.in_trikona_of_jupiter_or_5th_lord_navamsha"] = any(
                (int(current["JU"] // 30) + 1 - f[k]) % 4 == 0 for k in ("JU.d9_sign", "L5.d9_sign")
            )
    f["transit.reference_lagna"] = "MOON"
    latta_hits = 0
    for p, v in current.items():
        if p not in FULL_PLANET_NAME:
            continue
        ctx = f["transit.contexts"][FULL_PLANET_NAME[p]]
        if p in bav:
            ctx["transit.bhinnashtakavarga_bindus"] = bav[p][int(v // 30)]
        ctx["transit.sarvashtakavarga_bindus"] = sav[int(v // 30)]
        ctx["sav.sign_bindus"] = sav[int(v // 30)]
        ctx["transit.sign_third"] = ("FIRST_THIRD", "MIDDLE_THIRD", "LAST_THIRD")[int(v % 30 // 10)]
        if p in offsets:
            n = offsets[p]
            ctx["transit.latta_forward_offset" if n > 0 else "transit.latta_backward_offset"] = abs(
                n
            )
            hit = (int(v * 27 / 360) + (n - 1 if n > 0 else n + 1)) % 27 == int(moon * 27 / 360)
            ctx["transit.latta_hits_janma_nakshatra"] = hit
            if hit:
                latta_hits += 1
        if p == "SU" and "transit.vedha_occupied.house_12" in ctx:
            ctx["transit.vedha_occupied_excluding_saturn.house_12"] = ctx[
                "transit.vedha_occupied.house_12"
            ]
    f["transit.latta_hit_count_on_janma"] = latta_hits
