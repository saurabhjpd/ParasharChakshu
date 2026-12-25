"""V45 Immutable Candidate Release Loader — loads converted Sanskrit-to-rule JSON batches into PostgreSQL.

Creates/updates candidate release 'v45_candidate_01' (is_active=FALSE, scoring_eligibility=FALSE,
expert_review_status='PENDING'). NEVER modifies release 'v36.0.0' or existing knowledge.rules rows.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from sqlalchemy import text

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def _sha256(obj: object) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def load_batch(batch_path: Path, release_code: str = "v45_candidate_01") -> dict[str, int]:
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    rules = batch["rules"]
    book_code = batch["book_code"]

    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("migrator"), pool_size=2)
    inserted_rules = 0
    inserted_outcomes = 0
    linked_members = 0
    try:
        with eng.begin() as conn:
            rel_id = conn.execute(
                text("SELECT id FROM knowledge.knowledge_releases WHERE release_code = :rc"),
                {"rc": release_code},
            ).scalar_one_or_none()
            if rel_id is None:
                rel_id = conn.execute(
                    text(
                        """
                        INSERT INTO knowledge.knowledge_releases
                            (release_code, description, is_active, manifest_sha256, rule_count)
                        VALUES (:rc, :desc, FALSE, :msha, 0)
                        RETURNING id
                        """
                    ),
                    {
                        "rc": release_code,
                        "desc": "Immutable research-only candidate release for V45 Sanskrit-to-rule conversion. scoring_eligibility=FALSE; expert_review_status=PENDING.",
                        "msha": _sha256({"release_code": release_code, "batch": batch["batch_id"]}),
                    },
                ).scalar_one()

            for r in rules:
                rid = r["rule_id"]
                payload_sha = _sha256(r)
                orig_id = conn.execute(
                    text(
                        """
                        SELECT id FROM knowledge.original_records
                        WHERE artifact_id = :art AND original_key = :key
                        """
                    ),
                    {"art": f"v45_batch:{batch['batch_id']}", "key": rid},
                ).scalar_one_or_none()
                if orig_id is None:
                    orig_id = conn.execute(
                        text(
                            """
                            INSERT INTO knowledge.original_records
                                (artifact_id, original_key, record_sha256, payload_json, is_restricted)
                            VALUES (:art, :key, :sha, CAST(:payload AS jsonb), FALSE)
                            RETURNING id
                            """
                        ),
                        {
                            "art": f"v45_batch:{batch['batch_id']}",
                            "key": rid,
                            "sha": payload_sha,
                            "payload": json.dumps(r, ensure_ascii=False),
                        },
                    ).scalar_one()

                rule_pk = conn.execute(
                    text("SELECT id FROM knowledge.rules WHERE rule_id = :rid"),
                    {"rid": rid},
                ).scalar_one_or_none()
                if rule_pk is None:
                    rule_pk = conn.execute(
                        text(
                            """
                            INSERT INTO knowledge.rules (
                                rule_id, original_rule_id, origin_group, book_code, source_id,
                                current_version, rule_kind, source_verification_status,
                                engineering_status, runtime_status, expert_review_status,
                                scoring_eligibility, is_executable, has_unsupported_predicate,
                                is_reference_only, is_restricted, original_record_id
                            ) VALUES (
                                :rid, :rid, 'v45_sanskrit_converted', :book, :src,
                                1, 'CONDITIONAL_PREDICTIVE', :sver,
                                'DRAFT_VERIFIED', 'CANDIDATE_ONLY', 'PENDING',
                                FALSE, TRUE, FALSE,
                                FALSE, FALSE, :orig_id
                            )
                            RETURNING id
                            """
                        ),
                        {
                            "rid": rid,
                            "book": book_code,
                            "src": r["verse_uid"],
                            "sver": r.get("interpretation_class", "SOURCE_EXPLICIT"),
                            "orig_id": orig_id,
                        },
                    ).scalar_one()
                    inserted_rules += 1

                rv_id = conn.execute(
                    text(
                        """
                        SELECT id FROM knowledge.rule_versions
                        WHERE rule_id = :rpk AND version_no = 1
                        """
                    ),
                    {"rpk": rule_pk},
                ).scalar_one_or_none()
                if rv_id is None:
                    rv_id = conn.execute(
                        text(
                            """
                            INSERT INTO knowledge.rule_versions (
                                rule_id, version_no, condition_schema_version,
                                condition_tree, summary_en, summary_hi,
                                interpretation_en, interpretation_hi,
                                ambiguities, qualifies, version_sha256, change_reason
                            ) VALUES (
                                :rpk, 1, 1,
                                CAST(:tree AS jsonb), :ten, :thi,
                                :ten, :thi,
                                CAST(:amb AS jsonb), CAST(:qual AS jsonb), :vsha, :reason
                            )
                            RETURNING id
                            """
                        ),
                        {
                            "rpk": rule_pk,
                            "tree": json.dumps(r["condition_tree"], ensure_ascii=False),
                            "ten": r["title_en"],
                            "thi": r["title_hi"],
                            "amb": json.dumps(r.get("ambiguities", []), ensure_ascii=False),
                            "qual": json.dumps({"interpretation_class": r.get("interpretation_class")}, ensure_ascii=False),
                            "vsha": payload_sha,
                            "reason": f"V45 Sanskrit batch {batch['batch_id']}",
                        },
                    ).scalar_one()

                for o in r.get("outcomes", []):
                    exists_o = conn.execute(
                        text(
                            """
                            SELECT 1 FROM knowledge.rule_outcomes
                            WHERE rule_version_id = :rvid AND outcome_key = :okey
                            """
                        ),
                        {"rvid": rv_id, "okey": o["outcome_id"]},
                    ).scalar_one_or_none()
                    if exists_o is None:
                        conn.execute(
                            text(
                                """
                                INSERT INTO knowledge.rule_outcomes (
                                    rule_version_id, outcome_key, polarity,
                                    text_en, text_hi, domain_codes, event_codes, extra
                                ) VALUES (
                                    :rvid, :okey, :pol, :en, :hi,
                                    CAST(:doms AS jsonb), CAST(:evts AS jsonb), CAST('{}' AS jsonb)
                                )
                                """
                            ),
                            {
                                "rvid": rv_id,
                                "okey": o["outcome_id"],
                                "pol": o["polarity"],
                                "en": o["en"],
                                "hi": o["hi"],
                                "doms": json.dumps(o.get("domains", [])),
                                "evts": json.dumps(o.get("events", [])),
                            },
                        )
                        inserted_outcomes += 1

                for idx, ex in enumerate(r.get("exceptions", []), 1):
                    ex_key = f"{rid}-EX{idx:02d}"
                    exists_ex = conn.execute(
                        text(
                            """
                            SELECT 1 FROM knowledge.rule_exceptions
                            WHERE rule_version_id = :rvid AND exception_key = :ekey
                            """
                        ),
                        {"rvid": rv_id, "ekey": ex_key},
                    ).scalar_one_or_none()
                    if exists_ex is None:
                        conn.execute(
                            text(
                                """
                                INSERT INTO knowledge.rule_exceptions
                                    (rule_version_id, exception_key, condition_json, description)
                                VALUES (:rvid, :ekey, CAST(:cj AS jsonb), :desc)
                                """
                            ),
                            {
                                "rvid": rv_id,
                                "ekey": ex_key,
                                "cj": json.dumps(ex, ensure_ascii=False),
                                "desc": f"Source exception for {rid}",
                            },
                        )

                exists_m = conn.execute(
                    text(
                        """
                        SELECT 1 FROM knowledge.release_members
                        WHERE release_id = :rel AND rule_version_id = :rvid
                        """
                    ),
                    {"rel": rel_id, "rvid": rv_id},
                ).scalar_one_or_none()
                if exists_m is None:
                    conn.execute(
                        text(
                            """
                            INSERT INTO knowledge.release_members (release_id, rule_version_id)
                            VALUES (:rel, :rvid)
                            """
                        ),
                        {"rel": rel_id, "rvid": rv_id},
                    )
                    linked_members += 1

            total_members = conn.execute(
                text("SELECT count(*) FROM knowledge.release_members WHERE release_id = :rel"),
                {"rel": rel_id},
            ).scalar_one()
            conn.execute(
                text("UPDATE knowledge.knowledge_releases SET rule_count = :cnt WHERE id = :rel"),
                {"cnt": int(total_members), "rel": rel_id},
            )

        return {
            "release_code": release_code,
            "batch_id": batch["batch_id"],
            "batch_rules": len(rules),
            "inserted_rules": inserted_rules,
            "inserted_outcomes": inserted_outcomes,
            "linked_members": linked_members,
            "release_total_rules": int(total_members),
        }
    finally:
        eng.dispose()


if __name__ == "__main__":
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "src/parashar/knowledge/classical/v45_converted/ph_ch15_bhava_chinta.json"
    print(json.dumps(load_batch(p), indent=2))
