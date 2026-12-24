"""15-Domain Evidence-Based Predictive Judgement V2.

Replaces simplistic rule-count narratives with a structured Dasha-first evidence
graph connecting calculated facts -> matched conditions -> source clauses ->
domain judgement, while preserving conflicts and non-deterministic boundaries.
"""

from __future__ import annotations

from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.astrocore.varga_concordance import evaluate_varga_concordance
from parashar.contracts.panchang import SIGN_LORD
from parashar.decision_intelligence.dasha_phala import (
    active_lord_profiles,
    judgement_planets,
)
from parashar.decision_intelligence.matrix import build_predictive_matrix

FIFTEEN_DOMAINS: tuple[tuple[str, str, str, tuple[int, ...], tuple[str, ...], str], ...] = (
    (
        "career",
        "Career & Profession",
        "करियर एवं आजीविका",
        (2, 6, 10, 11),
        ("SU", "SA", "ME"),
        "D10",
    ),
    ("finance", "Finance & Savings", "धन एवं संचय", (2, 5, 9, 11), ("JU", "VE"), "D2"),
    ("business", "Business & Enterprise", "व्यापार एवं उद्यम", (7, 10, 11), ("ME", "VE"), "D10"),
    ("marriage", "Marriage & Partnership", "विवाह एवं दांपत्य", (2, 7, 11), ("VE", "JU"), "D9"),
    (
        "relationships",
        "Relationships & Alliances",
        "संबंध एवं साझेदारी",
        (3, 7, 11),
        ("VE", "MO"),
        "D9",
    ),
    ("children", "Children & Creativity", "संतान एवं रचनात्मकता", (5, 9), ("JU",), "D7"),
    ("education", "Education & Learning", "शिक्षा एवं ज्ञान", (4, 5, 9), ("ME", "JU"), "D24"),
    (
        "health",
        "Health & Vitality (Non-Diagnostic)",
        "स्वास्थ्य एवं ऊर्जा (गैर-चिकित्सीय)",
        (1, 6, 8),
        ("SU", "MO"),
        "D1",
    ),
    ("family", "Family & Domestic Peace", "परिवार एवं कुटुम्ब", (2, 4), ("MO", "JU"), "D4"),
    ("property", "Property & Vehicles", "भूमि, भवन एवं वाहन", (4, 11), ("MA", "VE"), "D4"),
    (
        "foreign_travel",
        "Foreign Travel & Relocation",
        "विदेश यात्रा एवं प्रवास",
        (3, 7, 9, 12),
        ("RA", "MO"),
        "D9",
    ),
    (
        "spiritual_growth",
        "Spiritual Growth & Reflection",
        "आध्यात्मिक उन्नति एवं साधना",
        (5, 9, 12),
        ("JU", "KE"),
        "D20",
    ),
    (
        "legal_disputes",
        "Legal & Competitive Matters",
        "विवाद एवं प्रतिस्पर्धा",
        (6, 8, 12),
        ("MA", "SA"),
        "D1",
    ),
    (
        "longevity_risk",
        "Resilience & Caution (Non-Deterministic)",
        "संकट एवं सतर्कता (गैर-निश्चयात्मक)",
        (1, 3, 8),
        ("SA",),
        "D1",
    ),
    (
        "public_status",
        "Public Status & Leadership",
        "पद, प्रतिष्ठा एवं नेतृत्व",
        (1, 9, 10),
        ("SU", "JU"),
        "D10",
    ),
)

_REMEDIES_BY_GRAHA: dict[str, dict[str, tuple[str, str]]] = {
    "SU": (
        {
            "practical": (
                "Maintain a consistent morning schedule and keep communication clear with elders or superiors.",
                "नियमित प्रातःकालीन दिनचर्या रखें और वरिष्ठों व पिता तुल्य व्यक्तियों से स्पष्ट संवाद बनाए रखें।",
            ),
            "traditional": (
                "Optional traditional upaya: offer morning water (Arghya) to the rising Sun on Sundays.",
                "ऐच्छिक पारंपरिक उपाय: रविवार को प्रातः सूर्य को अर्घ्य दें।",
            ),
        }
    ),
    "MO": (
        {
            "practical": (
                "Prioritise restorative sleep, hydration, and calm family dialogue before major decisions.",
                "पर्याप्त विश्राम लें और बड़े निर्णय शांत मन से व पारिवारिक संवाद के साथ लें।",
            ),
            "traditional": (
                "Optional traditional upaya: practice quiet meditation or offer milk/water on Mondays.",
                "ऐच्छिक पारंपरिक उपाय: सोमवार को ध्यान या शिव उपासना करें।",
            ),
        }
    ),
    "MA": (
        {
            "practical": (
                "Channel energy into structured physical exercise and avoid impulsive reactions in disputes.",
                "ऊर्जा को नियमित व्यायाम में लगाएँ और विवादों में आवेशपूर्ण प्रतिक्रिया से बचें।",
            ),
            "traditional": (
                "Optional traditional upaya: recite Hanuman Chalisa or donate red lentils on Tuesdays.",
                "ऐच्छिक पारंपरिक उपाय: मंगलवार को हनुमान चालीसा पाठ या मसूर दान करें।",
            ),
        }
    ),
    "ME": (
        {
            "practical": (
                "Verify written contracts, numbers, and schedules carefully before committing.",
                "किसी भी अनुबंध, दस्तावेज़ और हिसाब-किताब को भली-भाँति जाँचकर ही सहमति दें।",
            ),
            "traditional": (
                "Optional traditional upaya: support students with books or donate green fodder on Wednesdays.",
                "ऐच्छिक पारंपरिक उपाय: बुधवार को विद्यार्थियों को पुस्तकें भेंट करें।",
            ),
        }
    ),
    "JU": (
        {
            "practical": (
                "Consult experienced mentors before major financial or educational commitments.",
                "बड़े आर्थिक या शैक्षणिक निर्णयों से पूर्व अनुभवी गुरुजनों की सलाह लें।",
            ),
            "traditional": (
                "Optional traditional upaya: donate yellow gram/turmeric or respect teachers on Thursdays.",
                "ऐच्छिक पारंपरिक उपाय: गुरुवार को चना दाल दान करें और गुरुजनों का सम्मान करें।",
            ),
        }
    ),
    "VE": (
        {
            "practical": (
                "Balance discretionary spending with savings and nurture mutual respect in relationships.",
                "अनावश्यक व्यय पर नियंत्रण रखें और संबंधों में आपसी सम्मान बनाए रखें।",
            ),
            "traditional": (
                "Optional traditional upaya: offer white sweets or support arts/charity on Fridays.",
                "ऐच्छिक पारंपरिक उपाय: शुक्रवार को श्वेत वस्तु का दान करें।",
            ),
        }
    ),
    "SA": (
        {
            "practical": (
                "Commit to steady, patient execution and tackle overdue responsibilities step by step.",
                "धैर्यपूर्वक नियमित परिश्रम करें और लंबित दायित्वों को क्रमबद्ध रूप से पूरा करें।",
            ),
            "traditional": (
                "Optional traditional upaya: assist elderly or working people and donate sesame/oil on Saturdays.",
                "ऐच्छिक पारंपरिक उपाय: शनिवार को बुजुर्गों व श्रमजीवियों की सहायता करें।",
            ),
        }
    ),
    "RA": (
        {
            "practical": (
                "Double-check unconventional offers, keep plans grounded, and avoid speculative shortcuts.",
                "अप्रत्याशित प्रस्तावों की पूर्ण जाँच करें और शॉर्टकट या भ्रम से बचें।",
            ),
            "traditional": (
                "Optional traditional upaya: feed stray dogs/birds or maintain cleanliness and charitable giving.",
                "ऐच्छिक पारंपरिक उपाय: पक्षियों को दाना डालें और स्वच्छता व सेवा का पालन करें।",
            ),
        }
    ),
    "KE": (
        {
            "practical": (
                "Use focused solitude for research and reflection while keeping practical duties on track.",
                "शोध और आत्मचिंतन के साथ-साथ अपने नियमित व्यावहारिक दायित्व भी समय पर पूरे करें।",
            ),
            "traditional": (
                "Optional traditional upaya: practice quiet mantra/meditation and offer charity on Tuesdays.",
                "ऐच्छिक पारंपरिक उपाय: शांत ध्यान-साधना करें और जरूरतमंदों को कंबल या अन्न दान करें।",
            ),
        }
    ),
}


_BALADI_CAPACITY: dict[str, tuple[float, str, str, str]] = {
    # Classical BPHS Ch. 45 Baladi Avastha capacity (factor, tier, en, hi)
    "BALA": (0.25, "QUARTER", "Bala (quarter capacity)", "बाल (चतुर्थांश फल)"),
    "KUMARA": (0.50, "MODERATE", "Kumara (half capacity)", "कुमार (अर्ध फल)"),
    "YUVA": (1.00, "FULL", "Yuva (full capacity)", "युवा (पूर्ण फल)"),
    "VRIDDHA": (0.10, "MINIMAL", "Vriddha (minimal capacity)", "वृद्ध (अल्प फल)"),
    "MRITA": (0.00, "DORMANT", "Mrita (negligible capacity)", "मृत (नगण्य फल)"),
}


def _extract_baladi_capacity(matched_rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Extract per-planet Baladi Avastha capacity from matched V11B-AVASTHA-BALADI-* rows."""
    cap: dict[str, dict[str, Any]] = {}
    for r in matched_rows:
        cid = str(r.get("clause_id") or "")
        if not cid.startswith("V11B-AVASTHA-BALADI-"):
            continue
        parts = cid.split("-")
        # Expected: V11B-AVASTHA-BALADI-{PLANET}-{STATE}
        if len(parts) < 5:
            continue
        pid, state = parts[3], parts[4]
        if state not in _BALADI_CAPACITY or pid in cap:
            continue
        factor, tier, en_lbl, hi_lbl = _BALADI_CAPACITY[state]
        cap[pid] = {
            "planet": pid,
            "state": state,
            "capacity_factor": factor,
            "capacity_tier": tier,
            "clause_id": cid,
            "label": {"en": en_lbl, "hi": hi_lbl},
            "affects_score": False,
        }
    return cap


def evaluate_15_domains(
    k: Kundali,
    pred: dict[str, Any],
    *,
    matrix: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute evidence-graph judgement for all 15 life domains."""
    mat = matrix or build_predictive_matrix(k, pred, include_bphs_waves=True)
    md, ad, pd = mat["active_period"]["md"], mat["active_period"]["ad"], mat["active_period"]["pd"]
    planets = judgement_planets(k, pred)
    matched_rows = [r for r in mat["rows"] if r["status"] == "MATCH"]
    planetary_capacity = _extract_baladi_capacity(matched_rows)
    varga_concordance = evaluate_varga_concordance(
        pred.get("normalized_facts") or {},
        pred.get("varga_stability"),
        include_all_16=True,
    )
    directions = {
        r["direction"]
        for r in matched_rows
        if (str(r.get("clause_id", "")).startswith(f"{md}-") or r["group"] == "dasha_phala_md_ad")
        and r["direction"] in ("SUPPORT", "CAUTION")
    }
    balance = "MIXED" if len(directions) > 1 else next(iter(directions), "INSUFFICIENT")
    unknown_rows = [r for r in mat["rows"] if r["status"] == "UNKNOWN"]
    remedy = _REMEDIES_BY_GRAHA.get(ad, _REMEDIES_BY_GRAHA["SA"])

    lagna_sign = int(k.lagna["sign"])
    dasha_lords = active_lord_profiles(md, ad, pd, planets, lagna_sign)

    all_matched_domains: dict[str, set[str]] = {"SUPPORT": set(), "CAUTION": set()}
    for r in matched_rows:
        if r["direction"] in ("SUPPORT", "CAUTION"):
            all_matched_domains[r["direction"]].update(r["domains"])

    domains: dict[str, dict[str, Any]] = {}
    for key, label_en, label_hi, houses, karakas, varga in FIFTEEN_DOMAINS:
        aliases = {key}
        if key == "finance":
            aliases.add("wealth")
        elif key == "foreign_travel":
            aliases.add("travel")
        elif key == "public_status":
            aliases.add("reputation")

        sup_rows = [
            r
            for r in matched_rows
            if r["direction"] == "SUPPORT" and any(d in aliases for d in r["domains"])
        ]
        cau_rows = [
            r
            for r in matched_rows
            if r["direction"] == "CAUTION" and any(d in aliases for d in r["domains"])
        ]
        mix_rows = [
            r
            for r in matched_rows
            if r["direction"] == "MIXED" and any(d in aliases for d in r["domains"])
        ]
        sup = list(dict.fromkeys(r["rule_id"] for r in sup_rows))
        cau = list(dict.fromkeys(r["rule_id"] for r in cau_rows))
        mix = list(dict.fromkeys(r["rule_id"] for r in mix_rows))
        net_delta = len(sup) - len(cau)
        if not sup and not cau and not mix:
            balance_tier = "INSUFFICIENT"
        elif net_delta >= 3:
            balance_tier = "STRONG_SUPPORT"
        elif net_delta >= 1:
            balance_tier = "MODERATE_SUPPORT"
        elif net_delta <= -3:
            balance_tier = "STRONG_CAUTION"
        elif net_delta <= -1:
            balance_tier = "MODERATE_CAUTION"
        else:
            balance_tier = "BALANCED_MIXED"
        evidence_balance = {
            "support_count": len(sup),
            "caution_count": len(cau),
            "mixed_count": len(mix),
            "net_evidence_delta": net_delta,
            "balance_tier": balance_tier,
            "affects_score": False,
        }
        unk = list(
            dict.fromkeys(
                r["rule_id"] for r in unknown_rows if any(d in aliases for d in r["domains"])
            )
        )[:10]

        lord_ids = list(dict.fromkeys(SIGN_LORD[((lagna_sign - 1 + h - 1) % 12)] for h in houses))
        lord_states = [
            f"{lid}(H{next((p.get('house_whole') for p in planets if p.get('id') == lid), '?')})"
            for lid in lord_ids
        ]
        # Strict structured cancellation (V5): zero string matching on condition text.
        # Only applies when a cautionary rule explicitly tags adverse_condition == 'DEBILITATED'
        # and the affected reference_planet has valid Neecha Bhanga.
        targeted_cancellations = []
        for r in cau_rows:
            tr = r.get("evaluation_trace") or {}
            if tr.get("adverse_condition") != "DEBILITATED":
                continue
            ref_pid = tr.get("reference_planet")
            if not ref_pid:
                continue
            rp = next((p for p in planets if p.get("id") == ref_pid), None)
            if rp and rp.get("dignity") == "DEBILITATED" and rp.get("neecha_bhanga") is True:
                targeted_cancellations.append(
                    {
                        "cancellation_id": f"CANC-{r['rule_id']}-{ref_pid}",
                        "original_rule_id": r["rule_id"],
                        "affected_domain": key,
                        "remaining_causes": tr.get("remaining_causes", []),
                        "planet": ref_pid,
                        "affected_house": rp.get("house_whole"),
                        "original_condition": "DEBILITATED",
                        "cancellation_condition": "NEECHA_BHANGA",
                        "scope": "PARTIAL_MITIGATION",
                        "source_verified": False,
                    }
                )
        cancellations = list(dict.fromkeys(c["planet"] for c in targeted_cancellations))

        if sup and cau:
            conflict_type = "SAME_DOMAIN_CONFLICT"
            conf = "MIXED_EVIDENCE"
            en = (
                f"{label_en} ({md}/{ad}/{pd}, MD-AD axis {dasha_lords['axes']['md_ad']}): "
                f"Both supportive ({', '.join(sup[:3])}) and cautionary ({', '.join(cau[:3])}) clauses "
                f"activate houses {houses} (lords {', '.join(lord_states)}; {varga} context). "
                f"Deliberate execution is advised."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}, दशानाथ संबंध {dasha_lords['axes']['md_ad']}): "
                f"भाव {houses} (स्वामी {', '.join(lord_states)}; {varga} संदर्भ) में सहयोगी ({len(sup)}) "
                f"और सतर्कता ({len(cau)}) दोनों प्रकार के सूत्र सक्रिय हैं। संतुलित निर्णय उचित रहेगा।"
            )
        elif (
            cau
            and cancellations
            and set(cau)
            == {c["original_rule_id"] for c in targeted_cancellations if not c["remaining_causes"]}
        ):
            conflict_type = "CONDITIONAL_MITIGATION"
            conf = "CAUTIONARY_EVIDENCE"
            en = (
                f"{label_en} ({md}/{ad}/{pd}): Cautionary clauses ({', '.join(cau[:3])}) apply to "
                f"houses {houses}, partially moderated by Neecha Bhanga on {', '.join(cancellations)}."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): भाव {houses} से जुड़े सतर्कता सूत्र सक्रिय हैं, "
                f"जिन्हें {', '.join(cancellations)} की नीचभंग स्थिति आंशिक रूप से संतुलित करती है।"
            )
        elif sup:
            conflict_type = (
                "DIFFERENT_DOMAIN_COEXISTENCE"
                if all_matched_domains["CAUTION"]
                else "CLEAR_SUPPORT"
            )
            conf = "SUPPORTIVE_EVIDENCE"
            en = (
                f"{label_en} ({md}/{ad}/{pd}, MD-AD axis {dasha_lords['axes']['md_ad']}): "
                f"Matched clauses ({', '.join(sup[:3])}) align with houses {houses} "
                f"(lords {', '.join(lord_states)}; karakas {', '.join(karakas)}; {varga} context)."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): सक्रिय दशा और भाव {houses} के स्वामी ({', '.join(lord_states)}) "
                f"तथा कारक ({', '.join(karakas)}) सकारात्मक प्रगति का संकेत देते हैं।"
            )
        elif cau:
            conflict_type = (
                "DIFFERENT_DOMAIN_COEXISTENCE"
                if all_matched_domains["SUPPORT"]
                else "CLEAR_CAUTION"
            )
            conf = "CAUTIONARY_EVIDENCE"
            en = (
                f"{label_en} ({md}/{ad}/{pd}): Cautionary clauses ({', '.join(cau[:3])}) around "
                f"houses {houses} (lords {', '.join(lord_states)}) warrant patience and due diligence."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): भाव {houses} (स्वामी {', '.join(lord_states)}) से जुड़े "
                f"सतर्कता संकेत धैर्य और सावधानी की सलाह देते हैं।"
            )
        else:
            conflict_type = "INSUFFICIENT_EVIDENCE"
            conf = "INSUFFICIENT"
            en = (
                f"{label_en} ({md}/{ad}/{pd}): No direct Dasha/classical rule triggers matched; "
                f"baseline natal houses {houses} (lords {', '.join(lord_states)}) apply."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): इस विषय में विशेष दशा-सूत्र सक्रिय नहीं हैं; "
                f"जन्मकुंडली भाव {houses} (स्वामी {', '.join(lord_states)}) का सामान्य आधार लागू रहेगा।"
            )

        evidence_graph = [
            {
                "rule_id": r["rule_id"],
                "group": r["group"],
                "direction": r["direction"],
                "conditions": r.get("conditions", []),
                "event_keys": r.get("event_keys", []),
                "outcomes": [o for o in r.get("outcomes", ()) if o["domain"] in aliases],
                "source_type": r.get("source_type"),
                "evaluation_trace": r.get("evaluation_trace"),
            }
            for r in (sup_rows + cau_rows)
        ]

        # Compute domain-level Baladi planetary capacity from matched capacity modifiers
        relevant_pids = list(dict.fromkeys([p for p in lord_ids + list(karakas) if p in planetary_capacity]))
        if relevant_pids:
            baladi_states = {p: planetary_capacity[p]["state"] for p in relevant_pids}
            baladi_cids = [planetary_capacity[p]["clause_id"] for p in relevant_pids]
            avg_factor = sum(planetary_capacity[p]["capacity_factor"] for p in relevant_pids) / len(relevant_pids)
            if avg_factor >= 0.75:
                cap_tier = "FULL"
            elif avg_factor >= 0.45:
                cap_tier = "MODERATE"
            elif avg_factor >= 0.20:
                cap_tier = "QUARTER"
            elif avg_factor > 0.0:
                cap_tier = "MINIMAL"
            else:
                cap_tier = "DORMANT"
            _tier_hi = {
                "FULL": "पूर्ण",
                "MODERATE": "मध्यम",
                "QUARTER": "सीमित / चतुर्थांश",
                "MINIMAL": "अल्प",
                "DORMANT": "सुप्त",
            }
            _p_hi = {"SU": "सूर्य", "MO": "चन्द्र", "MA": "मंगल", "ME": "बुध", "JU": "गुरु", "VE": "शुक्र", "SA": "शनि"}
            cap_summary_en = ", ".join(f"{p}={planetary_capacity[p]['label']['en']}" for p in relevant_pids)
            cap_summary_hi = ", ".join(
                f"{_p_hi.get(p, p)}={planetary_capacity[p]['label']['hi']}" for p in relevant_pids
            )
            effective_conf = (
                f"{conf}_LOW_CAPACITY"
                if (cap_tier in ("MINIMAL", "DORMANT") and conf in ("SUPPORTIVE_EVIDENCE", "CAUTIONARY_EVIDENCE", "MIXED_EVIDENCE"))
                else conf
            )
            en = f"{en} Baladi capacity ({cap_tier}): {cap_summary_en}."
            hi = f"{hi} बलादि क्षमता ({_tier_hi.get(cap_tier, cap_tier)}): {cap_summary_hi}।"
            domain_capacity = {
                "capacity_tier": cap_tier,
                "active_capacity_factor": round(avg_factor, 3),
                "relevant_planets": relevant_pids,
                "baladi_states": baladi_states,
                "baladi_clause_ids": baladi_cids,
                "note": {"en": cap_summary_en, "hi": cap_summary_hi},
                "affects_score": False,
            }
        else:
            effective_conf = conf
            domain_capacity = {
                "capacity_tier": "UNAVAILABLE",
                "active_capacity_factor": None,
                "relevant_planets": [],
                "baladi_states": {},
                "baladi_clause_ids": [],
                "note": {"en": "No Baladi Avastha modifiers evaluated.", "hi": "बलादि अवस्था संकेतक उपलब्ध नहीं।"},
                "affects_score": False,
            }

        domains[key] = {
            "domain": key,
            "label": {"en": label_en, "hi": label_hi},
            "houses": list(houses),
            "house_lords": lord_ids,
            "karakas": list(karakas),
            "varga": varga,
            "varga_confirmation": varga_concordance.get(
                varga,
                {
                    "varga": varga,
                    "status": "UNAVAILABLE",
                    "confidence": None,
                    "stability_known": False,
                    "reason": f"No concordance entry for {varga}.",
                },
            ),
            "confidence": conf,
            "effective_confidence": effective_conf,
            "domain_capacity": domain_capacity,
            "conflict_type": conflict_type,
            "supporting_evidence": sup,
            "opposing_evidence": cau,
            "mixed_evidence": mix,
            "evidence_balance": evidence_balance,
            "cancellations": cancellations,
            "targeted_cancellations": targeted_cancellations,
            "unknown_factors": unk,
            "evidence_graph": evidence_graph,
            "reading": {"en": en, "hi": hi},
            "remedy_advisory": {
                "practical": {"en": remedy["practical"][0], "hi": remedy["practical"][1]},
                "traditional": {"en": remedy["traditional"][0], "hi": remedy["traditional"][1]},
            },
        }

    # V13: surface general-domain & neutral modifier rows explicitly instead of dropping them.
    cross_domain_rows = [
        r["rule_id"]
        for r in matched_rows
        if "general" in (r.get("domains") or ()) and r.get("direction") in ("SUPPORT", "CAUTION", "MIXED")
    ]
    neutral_modifier_rows = [
        r["rule_id"] for r in matched_rows if r.get("direction") == "NEUTRAL"
    ]
    routed_domain_rows = [
        r["rule_id"]
        for r in matched_rows
        if r.get("direction") in ("SUPPORT", "CAUTION", "MIXED")
        and any(d != "general" for d in (r.get("domains") or ()))
    ]
    rule_contribution_summary = {
        "total_matched_rows": len(matched_rows),
        "domain_routed_directional": len(routed_domain_rows),
        "cross_domain_general_directional": len(cross_domain_rows),
        "neutral_modifier_rows": len(neutral_modifier_rows),
        "cross_domain_context_ids": cross_domain_rows[:30],
        "affects_score": False,
    }

    return {
        "active_period": {"md": md, "ad": ad, "pd": pd},
        "dasha_balance": balance,
        "dasha_lords": dasha_lords,
        "planetary_capacity": planetary_capacity,
        "varga_concordance": varga_concordance,
        "rule_contribution_summary": rule_contribution_summary,
        "cross_domain_context": list(dict.fromkeys(cross_domain_rows)),
        "neutral_modifier_context": list(dict.fromkeys(neutral_modifier_rows)),
        "domain_count": len(domains),
        "domains": domains,
    }
