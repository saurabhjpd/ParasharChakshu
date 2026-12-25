"""Curated Knowledge Bank loader, BPHS-primary registry, and release hashing (D-09, NFR-203)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from parashar.knowledge.engine import STABLE, Fact
from parashar.knowledge.rule_context import rule_context
from parashar.knowledge.schema import (
    FactRegistry,
    FactSpec,
    Rule,
    apply_tier_gate,
    load_rules,
    tier_demotions,
)

SCHOOL_PRECEDENCE: tuple[str, ...] = (
    "BPHS",
    "LAGHU_PARASHARI",
    "PHALADEEPIKA",
    "SARAVALI",
    "JAIMINI",
)

DEFAULT_REGISTRY = FactRegistry(
    [
        FactSpec("lagna.sign", "sign"),
        FactSpec("lagna.nakshatra", "nakshatra"),
        FactSpec("sun.sign", "sign"),
        FactSpec("sun.house", "house"),
        FactSpec("sun.dignity", "str"),
        FactSpec("moon.sign", "sign"),
        FactSpec("moon.nakshatra", "nakshatra"),
        FactSpec("moon.house", "house"),
        FactSpec("moon.dignity", "str"),
        FactSpec("mars.house", "house"),
        FactSpec("mars.dignity", "str"),
        FactSpec("mercury.house", "house"),
        FactSpec("mercury.dignity", "str"),
        FactSpec("mercury.combust", "bool"),
        FactSpec("mercury.retrograde", "bool"),
        FactSpec("mercury.role", "str"),
        FactSpec("jupiter.house", "house"),
        FactSpec("jupiter.dignity", "str"),
        FactSpec("jupiter.with_ketu", "bool"),
        FactSpec("venus.house", "house"),
        FactSpec("venus.dignity", "str"),
        FactSpec("saturn.house", "house"),
        FactSpec("saturn.chalit_house", "house"),
        FactSpec("saturn.dignity", "str"),
        FactSpec("rahu.house", "house"),
        FactSpec("ketu.house", "house"),
        FactSpec("dasha.maha_lord", "planet"),
        FactSpec("yoga.gajakesari", "bool"),
        FactSpec("yoga.budhaditya", "bool"),
        FactSpec("sav.lagna_bindus", "int"),
        FactSpec("patrika.tatva", "str"),
        FactSpec("patrika.lagnesh", "planet"),
        FactSpec("patrika.lagna_group", "str"),
        FactSpec("patrika.lagna_has_sa_ra", "bool"),
        FactSpec("patrika.lagna_has_ju_ve", "bool"),
        FactSpec("patrika.lagna_bright_aura", "bool"),
        FactSpec("patrika.lagna_serious_aura", "bool"),
        FactSpec("patrika.voice_challenged", "bool"),
        FactSpec("patrika.voice_eloquent", "bool"),
        FactSpec("patrika.d3_lagna", "sign"),
        FactSpec("patrika.mother_support", "str"),
        FactSpec("patrika.father_support", "str"),
        FactSpec("patrika.parents_overall", "str"),
        FactSpec("patrika.younger_sib", "str"),
        FactSpec("patrika.elder_sib", "str"),
        FactSpec("patrika.h2_lord", "planet"),
        FactSpec("patrika.h8_lord", "planet"),
        FactSpec("patrika.childhood_restless", "bool"),
        FactSpec("patrika.strongest_planet", "planet"),
        FactSpec("patrika.study_distracted", "bool"),
        FactSpec("patrika.stream_tech", "bool"),
        FactSpec("patrika.moon_sensitive", "bool"),
        FactSpec("patrika.job_over_biz", "bool"),
        FactSpec("patrika.h4_strong", "bool"),
        FactSpec("patrika.distant_growth", "bool"),
        FactSpec("patrika.d9_l7_house", "house"),
        FactSpec("patrika.manglik", "bool"),
        FactSpec("patrika.children_strong", "bool"),
        FactSpec("patrika.gana", "str"),
        FactSpec("patrika.paya", "str"),
        FactSpec("patrika.ishta_planet", "planet"),
        FactSpec("patrika.gender", "str"),
        FactSpec("patrika.spouse_karaka", "str"),
        FactSpec("patrika.d30_lagna", "sign"),
        FactSpec("confidence.birth_time", "float"),
        FactSpec("confidence.lagna", "float"),
        FactSpec("confidence.bhava_chalit", "float"),
        FactSpec("confidence.d7", "float"),
        FactSpec("confidence.d9", "float"),
        FactSpec("confidence.d24", "float"),
        FactSpec("confidence.d30", "float"),
        FactSpec("confidence.d10", "float"),
        FactSpec("confidence.d60", "float"),
        FactSpec("period.md.planet", "planet"),
        FactSpec("period.ad.planet", "planet"),
        FactSpec("period.md.functional_roles", "list"),
        FactSpec("period.ad.functional_roles", "list"),
        FactSpec("period.md.natural_nature", "str"),
        FactSpec("period.ad.natural_nature", "str"),
        FactSpec("period.md.functional_nature", "str"),
        FactSpec("period.ad.functional_nature", "str"),
        FactSpec("period.md.yogakaraka", "bool"),
        FactSpec("period.ad.yogakaraka", "bool"),
        FactSpec("period.md.kendradhipati_dosha", "bool"),
        FactSpec("period.ad.kendradhipati_dosha", "bool"),
        FactSpec("period.md_ad.sambandha.present", "bool"),
        FactSpec("period.md_ad.sambandha.strength", "float"),
        FactSpec("period.md_ad.compatibility", "float"),
        *(
            FactSpec(f"period.domain_connection.{dk}", "float")
            for dk in ("career", "wealth", "relationships", "education", "health")
        ),
        FactSpec("jaimini.karaka_scheme", "str"),
        FactSpec("karaka.ak.graha", "planet"),
        FactSpec("karaka.ak.strong", "bool"),
        FactSpec("karaka.ak.dignity", "str"),
        FactSpec("jaimini.karakamsha.sign", "sign"),
        FactSpec("jaimini.karakamsha.lord_strong", "bool"),
        FactSpec("jaimini.karakamsha.has_occupants", "bool"),
        FactSpec("jaimini.karakamsha.benefic_aspect", "bool"),
        FactSpec("relationship.ak.amk.rashi_connected", "bool"),
        FactSpec("karaka.amk.graha", "planet"),
        FactSpec("karaka.amk.strong", "bool"),
        FactSpec("karaka.amk.house10_connection", "bool"),
        FactSpec("karaka.amk.al10_connection", "bool"),
        FactSpec("karaka.dk.graha", "planet"),
        FactSpec("karaka.dk.strong", "bool"),
        FactSpec("jaimini.dk_ul.connected", "bool"),
        FactSpec("jaimini.ul.sign", "sign"),
        FactSpec("jaimini.ul.lord_strong", "bool"),
        FactSpec("jaimini.ul_second.benefic_support", "bool"),
        FactSpec("jaimini.ul_second.lord_strong", "bool"),
        FactSpec("jaimini.al.sign", "sign"),
        FactSpec("jaimini.al.benefic_occupant", "bool"),
        FactSpec("jaimini.al_11.strong", "bool"),
        FactSpec("jaimini.al_12.elevated", "bool"),
        FactSpec("argala.lagna.net_positive", "bool"),
        FactSpec("dasha.chara.domain_aligned", "bool"),
        FactSpec("jaimini.dk_d9_house", "house"),
        FactSpec("varga.d9.h7_lord_strong", "bool"),
        FactSpec("varga.d9.yoga_planet_strong", "bool"),
        FactSpec("varga.d9.vargottama_benefic", "bool"),
        FactSpec("varga.d9.karaka_strong", "bool"),
        FactSpec("varga.d10.h10_lord_strong", "bool"),
        FactSpec("varga.d10.lagna_lord_strong", "bool"),
        FactSpec("varga.d10.amk_connected", "bool"),
        FactSpec("varga.d10.d1_d10_concordance", "bool"),
        FactSpec("varga.d24.lagna_lord_strong", "bool"),
        FactSpec("varga.d24.me_ju_connected", "bool"),
        FactSpec("varga.d24.study_houses_strong", "bool"),
        FactSpec("varga.d7.h5_lord_strong", "bool"),
        FactSpec("varga.d7.support_balanced", "bool"),
        FactSpec("varga.d30.difficulty_confirmed", "bool"),
        FactSpec("varga.d30.lagna_lord_support", "bool"),
        FactSpec("varga.d30.strength_vs_affliction", "bool"),
        FactSpec("yoga.gajakesari.formed", "bool"),
        FactSpec("yoga.gajakesari.qualified", "bool"),
        FactSpec("yoga.gajakesari.strength", "float"),
        FactSpec("yoga.sunapha", "bool"),
        FactSpec("yoga.anapha", "bool"),
        FactSpec("yoga.durudhara", "bool"),
        FactSpec("yoga.kemadruma", "bool"),
        FactSpec("yoga.kemadruma.cancelled", "bool"),
        FactSpec("karaka.7th.natural.primary", "str"),
        FactSpec("jaimini.ishta_devata", "planet"),
        FactSpec("dasha.ashtottari.applicable", "bool"),
        FactSpec("lagna.indu_house", "house"),
        FactSpec("lagna.badhaka_lord", "planet"),
        FactSpec("lagna.badhaka_lord_house", "house"),
        FactSpec("yoga.parivartana.maha", "bool"),
        FactSpec("yoga.parivartana.khala", "bool"),
        FactSpec("yoga.parivartana.dainya", "bool"),
        FactSpec("dasha.maha_lord.functional_nature", "str"),
        FactSpec("graha.mo.paksha", "str"),
        FactSpec("upagraha.dhooma.house", "house"),
        FactSpec("upagraha.upaketu.house", "house"),
        FactSpec("graha.mo.nakshatra_pada", "int"),
        *(FactSpec(f"house.{h}.lord", "planet") for h in range(1, 13)),
        *(FactSpec(f"house.{h}.sav", "int") for h in range(1, 13)),
        *(FactSpec(f"bhava.{h}.bala_score", "float") for h in range(1, 13)),
        *(FactSpec(f"bhava.{h}.bala_tier", "str") for h in range(1, 13)),
        *(FactSpec(f"house.{h}.rashi_occupants", "list") for h in range(1, 13)),
        *(FactSpec(f"house.{h}.chalit_occupants", "list") for h in range(1, 13)),
        *(FactSpec(f"lord_in_house.{h}.rashi", "house") for h in range(1, 13)),
        *(FactSpec(f"lord_in_house.{h}.chalit", "house") for h in range(1, 13)),
        *(FactSpec(f"lord_in_house.{h}.dignity", "str") for h in range(1, 13)),
        *(FactSpec(f"kartari.house.{h}.papa.formed", "bool") for h in range(1, 13)),
        *(FactSpec(f"kartari.house.{h}.papa.severity", "float") for h in range(1, 13)),
        *(FactSpec(f"kartari.house.{h}.shubha.formed", "bool") for h in range(1, 13)),
        *(
            FactSpec(f"graha.{pk}.{suffix}", ftype)
            for pk in ("su", "mo", "ma", "me", "ju", "ve", "sa")
            for suffix, ftype in (
                ("dignity", "str"),
                ("house_whole", "house"),
                ("nakshatra", "int"),
                ("baladi", "str"),
                ("jagradadi", "str"),
                ("deeptadi", "str"),
                ("in_graha_yuddha", "bool"),
                ("yuddha_result", "str"),
                ("dispositor_house", "house"),
                ("dispositor_dignity", "str"),
                ("dispositor_cycle", "bool"),
                ("nakshatra_lord", "planet"),
                ("nakshatra_lord_house", "house"),
                ("motion.state", "str"),
                ("chesta_bala", "float"),
                ("shadbala.ratio", "float"),
                ("functional_nature", "str"),
                ("combust.state", "str"),
                ("combust.is_combust", "bool"),
                ("combust.severity_class", "str"),
                ("combust.severity", "float"),
                ("combust.separation_deg", "float"),
            )
        ),
        *(
            FactSpec(f"neecha_bhanga.{pk}.{suffix}", "bool")
            for pk in ("su", "mo", "ma", "me", "ju", "ve", "sa")
            for suffix in ("formed", "raja_yoga")
        ),
        *(
            FactSpec(f"varga_strength.d{div}.graha.{pk}", "float")
            for div in (9, 10, 24, 30)
            for pk in ("su", "mo", "ma", "me", "ju", "ve", "sa")
        ),
        *(
            FactSpec(f"graha.{nk}.{suffix}", ftype)
            for nk in ("ra", "ke")
            for suffix, ftype in (
                ("dispositor_strength", "float"),
                ("bhava_rashi", "house"),
                ("bhava_chalit", "house"),
            )
        ),
    ]
)

_BODY_KEY = {
    "SU": "sun",
    "MO": "moon",
    "MA": "mars",
    "ME": "mercury",
    "JU": "jupiter",
    "VE": "venus",
    "SA": "saturn",
    "RA": "rahu",
    "KE": "ketu",
}


def load_corpus(
    path: Path | None = None,
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint the Knowledge Bank; return (rules, release_sha256)."""
    target = path or (Path(__file__).parent / "rules_bphs.json")
    from parashar.knowledge.pg_backend_bridge import active_backend_mode, pg_load_corpus_file

    mode = active_backend_mode()
    if mode == "postgres" and target.name in RULE_FILES:
        data, release_hash = pg_load_corpus_file(target.name)
        rules = apply_tier_gate(load_rules(data, registry))
        return rules, release_hash

    raw_bytes = target.read_bytes()
    release_hash = hashlib.sha256(raw_bytes).hexdigest()
    data = json.loads(raw_bytes.decode("utf-8"))
    rules = apply_tier_gate(load_rules(data, registry))
    return rules, release_hash


KB_RULE_DIR = Path(__file__).parent

RULE_FILES: tuple[str, ...] = (
    "rules_bphs.json",
    "rules_patrika.json",
    "rules_synthesis.json",
    "rules_bhavesh.json",
    "rules_graha_bhava.json",
    "rules_yogas.json",
    "rules_timing.json",
    "rules_jaimini.json",
    "rules_varga.json",
    "rules_brihat_jataka.json",
    "rules_jataka_parijata.json",
    "rules_sarvartha_chintamani.json",
    "rules_hora_sara.json",
    "rules_subjects.json",
)


def tier_gate_report(registry: FactRegistry = DEFAULT_REGISTRY) -> dict[str, Any]:
    """Per-file Tier-A gate result: declared A, kept A, demoted to B (with rule ids)."""
    files: dict[str, Any] = {}
    for fname in RULE_FILES:
        rules, _ = load_corpus(Path(__file__).parent / fname, registry)
        dem = tier_demotions(rules)
        files[fname] = {
            "declared_a": sum(1 for r in rules if r.tier_declared == "A"),
            "kept_a": sum(1 for r in rules if r.tier == "A"),
            "demoted": len(dem),
            "demoted_ids": [d["rule_id"] for d in dem],
        }
    return {
        "files": files,
        "total_demoted": sum(int(v["demoted"]) for v in files.values()),
        "total_kept_a": sum(int(v["kept_a"]) for v in files.values()),
    }


def load_patrika_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint the declarative Patrika profile rules."""
    return load_corpus(Path(__file__).parent / "rules_patrika.json", registry)


def load_synthesis_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint the multi-pillar synthesis rules."""
    return load_corpus(Path(__file__).parent / "rules_synthesis.json", registry)


def load_bhavesh_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Batch 1 Bhavesh Phala rules (BPHS Ch. 24)."""
    return load_corpus(Path(__file__).parent / "rules_bhavesh.json", registry)


def load_graha_bhava_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Batch 2 Graha in Bhava rules (BPHS Ch. 12-23)."""
    return load_corpus(Path(__file__).parent / "rules_graha_bhava.json", registry)


def load_yogas_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Batch 3 Core Yogas & Cancellations rules."""
    return load_corpus(Path(__file__).parent / "rules_yogas.json", registry)


def load_timing_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint the Laghu Parashari MD-AD timing rules (Release 2.1)."""
    return load_corpus(Path(__file__).parent / "rules_timing.json", registry)


def load_jaimini_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint the Parallel Jaimini rules (Release 2.2)."""
    return load_corpus(Path(__file__).parent / "rules_jaimini.json", registry)


def load_varga_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint the Divisional Chart confirmation rules (Release 2.3)."""
    return load_corpus(Path(__file__).parent / "rules_varga.json", registry)


def load_brihat_jataka_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Brihat Jataka (Varahamihira) rules."""
    return load_corpus(Path(__file__).parent / "rules_brihat_jataka.json", registry)


def load_jataka_parijata_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Jataka Parijata (Vaidyanatha) rules."""
    return load_corpus(Path(__file__).parent / "rules_jataka_parijata.json", registry)


def load_sarvartha_chintamani_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Sarvartha Chintamani (Venkatesa) rules."""
    return load_corpus(Path(__file__).parent / "rules_sarvartha_chintamani.json", registry)


def load_hora_sara_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Hora Sara (Prithuyasas) rules."""
    return load_corpus(Path(__file__).parent / "rules_hora_sara.json", registry)


def load_subjects_corpus(
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> tuple[list[Rule], str]:
    """Load, validate, and policy-lint Avasthas, Bhava Bala & Dasha Applicability rules."""
    return load_corpus(Path(__file__).parent / "rules_subjects.json", registry)


def load_sources_registry() -> list[dict[str, Any]]:
    """Load the structured classical Provenance Registry (sources.json)."""
    from parashar.knowledge.pg_backend_bridge import active_backend_mode, pg_load_corpus_file
    if active_backend_mode() == "postgres":
        rows: list[dict[str, Any]] = pg_load_corpus_file("sources.json")[0]
        return rows
    raw = (Path(__file__).parent / "sources.json").read_text(encoding="utf-8")
    data: list[dict[str, Any]] = json.loads(raw)
    return data


def _evaluate_rule_list(
    rules: list[Rule],
    normalized_facts: dict[str, Any],
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> list[dict[str, Any]]:
    """Evaluate a rule list against normalized facts and attach evidence traces."""
    from parashar.knowledge.engine import evaluate

    rule_map = {r.id: r for r in rules}
    facts = {k: Fact(v, STABLE) for k, v in normalized_facts.items() if k in registry}
    ev = evaluate(rules, facts, registry, school_precedence=SCHOOL_PRECEDENCE)
    out: list[dict[str, Any]] = []
    for st in ev.statements:
        r = rule_map[st.rule_id]
        out.append(
            {
                "rule_id": st.rule_id,
                **rule_context(r),
                "rule_role": r.rule_role,
                "tier": st.tier,
                "text": st.text,
                "provenance": {
                    "source_text": r.provenance.get("source_text", ""),
                    "reference": r.provenance.get("reference", ""),
                    "school": r.provenance.get("school", ""),
                },
                "evidence_trace": {
                    "rule_id": st.rule_id,
                    "matched_facts": sorted(st.facts.keys()),
                    "fact_values": st.facts,
                    "independent_evidence_families": list(st.evidence_families),
                    "tier": st.tier,
                    "conflict_group": r.conflict_group or "",
                    "conflict_resolution": st.conflict_resolution,
                },
            }
        )
    return out


def evaluate_synthesis_rules(
    normalized_facts: dict[str, Any],
    *,
    confidence_map: dict[str, float] | None = None,
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> list[dict[str, Any]]:
    """Evaluate synthesis rules with birth-time confidence gating and evidence traces."""
    from parashar.knowledge.ranker import CONFIDENCE_CUTOFFS, rank_statements

    rules, _ = load_synthesis_corpus(registry)
    raw = _evaluate_rule_list(rules, normalized_facts, registry)
    if confidence_map is None:
        conf: dict[str, float] = {}
        for ck in CONFIDENCE_CUTOFFS:
            if ck in normalized_facts:
                conf[ck] = float(normalized_facts[ck])
        confidence_map = conf
    if not confidence_map:
        return raw
    return rank_statements(
        raw,
        confidence_map=confidence_map,
        limit=len(raw) or 1,
        max_per_domain=max(10, len(raw)),
    )


def evaluate_knowledge_bank(
    normalized_facts: dict[str, Any],
    registry: FactRegistry = DEFAULT_REGISTRY,
    include_synthesis: bool = True,
) -> list[dict[str, Any]]:
    """Evaluate Bhavesh, Graha-in-Bhava, Yogas, and optional synthesis rules."""
    rules: list[Rule] = []
    for loader in (
        load_bhavesh_corpus,
        load_graha_bhava_corpus,
        load_yogas_corpus,
        load_timing_corpus,
        load_jaimini_corpus,
        load_varga_corpus,
        load_brihat_jataka_corpus,
        load_jataka_parijata_corpus,
        load_sarvartha_chintamani_corpus,
        load_hora_sara_corpus,
        load_subjects_corpus,
    ):
        loaded, _ = loader(registry)
        rules.extend(loaded)
    if include_synthesis:
        syn, _ = load_synthesis_corpus(registry)
        rules.extend(syn)
    return _evaluate_rule_list(rules, normalized_facts, registry)


def evaluate_ranked_knowledge_bank(
    normalized_facts: dict[str, Any],
    *,
    confidence_map: dict[str, float] | None = None,
    limit: int = 8,
    max_per_domain: int = 3,
    primary_domain: str | None = None,
    decisions: dict[str, str] | None = None,
    context: list[dict[str, Any]] | None = None,
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> list[dict[str, Any]]:
    """Evaluate Bhavesh/Graha-Bhava/Yogas/Synthesis and rank via RULE_RANKER_V1."""
    from parashar.knowledge.ranker import CONFIDENCE_CUTOFFS, apply_confidence_gate, rank_statements

    raw = evaluate_knowledge_bank(normalized_facts, registry=registry, include_synthesis=True)
    conf = dict(confidence_map or {})
    for ck in CONFIDENCE_CUTOFFS:
        if ck not in conf and ck in normalized_facts:
            conf[ck] = float(normalized_facts[ck])
    if context is not None and conf.get("confidence.lagna") == 1.0:
        for item in raw:
            if not item.get("context_kind") or item["rule_role"] in ("FACT", "EVIDENCE"):
                continue
            trace = item["evidence_trace"]
            tier, _ = apply_confidence_gate(
                item["tier"], trace["matched_facts"], conf, item["rule_id"]
            )
            if tier:
                context.append(
                    {
                        "rule_id": item["rule_id"],
                        "domain": item["domain"],
                        "context_kind": item["context_kind"],
                        "context_house": item.get("context_house"),
                        "tier": tier,
                        "facts": trace["fact_values"],
                        "reference": item["provenance"]["reference"],
                    }
                )
    return rank_statements(
        raw,
        confidence_map=conf,
        limit=limit,
        max_per_domain=max_per_domain,
        primary_domain=primary_domain,
        decisions=decisions,
    )


def evaluate_scoring_eligible_rules(
    normalized_facts: dict[str, Any],
    *,
    confidence_map: dict[str, float] | None = None,
    rules_override: list[Rule] | None = None,
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> list[dict[str, Any]]:
    """Fail-closed evaluation of ONLY strict Tier-A SME-approved rules for scoring/narratives.

    Any rule lacking a chapter+verse locator, explicit SME approval flag/status, or
    non-placeholder reviewer provenance is strictly excluded before evaluation.
    """
    from parashar.knowledge.ranker import CONFIDENCE_CUTOFFS, rank_statements
    from parashar.knowledge.schema import is_scoring_eligible

    if rules_override is not None:
        candidates = apply_tier_gate(rules_override, require_sme=True)
    else:
        candidates = []
        for loader in (
            load_bhavesh_corpus,
            load_graha_bhava_corpus,
            load_yogas_corpus,
            load_timing_corpus,
            load_jaimini_corpus,
            load_varga_corpus,
            load_brihat_jataka_corpus,
            load_jataka_parijata_corpus,
            load_sarvartha_chintamani_corpus,
            load_hora_sara_corpus,
            load_subjects_corpus,
            load_synthesis_corpus,
        ):
            loaded, _ = loader(registry)
            candidates.extend(apply_tier_gate(loaded, require_sme=True))

    eligible = [r for r in candidates if is_scoring_eligible(r)]
    if not eligible:
        return []
    raw = _evaluate_rule_list(eligible, normalized_facts, registry)
    conf = dict(confidence_map or {})
    for ck in CONFIDENCE_CUTOFFS:
        if ck not in conf and ck in normalized_facts:
            conf[ck] = float(normalized_facts[ck])
    if not conf:
        return raw
    return rank_statements(
        raw,
        confidence_map=conf,
        limit=len(raw),
        max_per_domain=max(10, len(raw)),
    )


def evaluate_patrika_profile(
    patrika_facts: dict[str, int | str | bool],
    registry: FactRegistry = DEFAULT_REGISTRY,
) -> list[dict[str, Any]]:
    """Evaluate Patrika profile rules and group grounded statements by section."""
    from parashar.knowledge.engine import evaluate

    rules, _ = load_patrika_corpus(registry)
    rule_map = {r.id: r for r in rules}
    facts = {k: Fact(v, STABLE) for k, v in patrika_facts.items()}
    ev = evaluate(rules, facts, registry, school_precedence=SCHOOL_PRECEDENCE)
    sections: dict[str, dict[str, Any]] = {}
    for st in ev.statements:
        prov = rule_map[st.rule_id].provenance
        sec_key = prov.get("section_key", "general")
        if sec_key not in sections:
            sections[sec_key] = {
                "key": sec_key,
                "title": {
                    "hi": prov.get("section_hi", sec_key),
                    "en": prov.get("section_en", sec_key),
                },
                "items": [],
            }
        sections[sec_key]["items"].append(
            {
                "rule_id": st.rule_id,
                "tier": st.tier,
                "provenance": {
                    "source_text": prov.get("source_text", ""),
                    "reference": prov.get("reference", ""),
                    "school": prov.get("school", ""),
                },
                "facts_used": st.facts,
                "label": {
                    "hi": prov.get("label_hi", st.rule_id),
                    "en": prov.get("label_en", st.rule_id),
                },
                "text": st.text,
            }
        )
    return list(sections.values())


def facts_from_chart_data(
    lagna: dict[str, Any],
    planets: list[dict[str, Any]],
    birth_dasha_lord: str,
    yogas: list[dict[str, Any]] | None = None,
    sav: list[int] | None = None,
    func_nature: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Fact]:
    """Build grounded Fact map from serialized Kundali dicts (keeps L2/L3 decoupled)."""
    facts: dict[str, Fact] = {
        "lagna.sign": Fact(lagna["sign"], STABLE),
        "lagna.nakshatra": Fact(lagna["nakshatra"], STABLE),
        "dasha.maha_lord": Fact(birth_dasha_lord, STABLE),
        "dasha.maha_lord.functional_nature": Fact(
            func_nature[birth_dasha_lord]["role"]
            if (func_nature and birth_dasha_lord in func_nature)
            else "NEUTRAL",
            STABLE,
        ),
    }
    pmap = {p["id"]: p for p in planets}
    if "JU" in pmap and "KE" in pmap:
        facts["jupiter.with_ketu"] = Fact(pmap["JU"]["sign"] == pmap["KE"]["sign"], STABLE)
    if yogas is not None:
        yoga_ids = {y["id"] for y in yogas}
        facts["yoga.gajakesari"] = Fact("GAJAKESARI" in yoga_ids, STABLE)
        facts["yoga.budhaditya"] = Fact("BUDHADITYA" in yoga_ids, STABLE)
    if sav is not None:
        facts["sav.lagna_bindus"] = Fact(sav[int(lagna["sign"]) - 1], STABLE)
    for p in planets:
        prefix = _BODY_KEY.get(p["id"])
        if not prefix:
            continue
        facts[f"{prefix}.house"] = Fact(p["house_whole"], STABLE)
        if f"{prefix}.chalit_house" in DEFAULT_REGISTRY:
            facts[f"{prefix}.chalit_house"] = Fact(p["house_chalit"], STABLE)
        if f"{prefix}.combust" in DEFAULT_REGISTRY:
            facts[f"{prefix}.combust"] = Fact(bool(p["combust"]), STABLE)
        if f"{prefix}.retrograde" in DEFAULT_REGISTRY:
            facts[f"{prefix}.retrograde"] = Fact(bool(p["retrograde"]), STABLE)
        if func_nature and p["id"] in func_nature and f"{prefix}.role" in DEFAULT_REGISTRY:
            facts[f"{prefix}.role"] = Fact(func_nature[p["id"]]["role"], STABLE)
        if f"{prefix}.sign" in DEFAULT_REGISTRY:
            facts[f"{prefix}.sign"] = Fact(p["sign"], STABLE)
        if f"{prefix}.dignity" in DEFAULT_REGISTRY:
            facts[f"{prefix}.dignity"] = Fact(p["dignity"], STABLE)
    return facts
