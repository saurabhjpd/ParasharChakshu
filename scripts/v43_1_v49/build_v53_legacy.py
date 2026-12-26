"""Restore lost legacy predicates from the private originals into a research-only release."""

import argparse
import hashlib
import json
from pathlib import Path

from sqlalchemy import text

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine
from scripts.build_v29_v35_knowledge import _convert_legacy_cond

TARGET = "v53_legacy_research_01"


def build(apply=False):
    originals = json.loads(Path(".local-books/rules.json").read_text())
    source = {r["id"]: r["when"] for r in originals}
    engine = create_db_engine(load_persistence_config().url_for("migrator"))
    with engine.begin() as conn:

        def query(sql, **kw):
            return conn.execute(text(sql), kw)

        query("select pg_advisory_xact_lock(5353001)")
        if query("select current_database()").scalar_one() != "parashar_knowledge":
            raise ValueError("Unexpected database")
        rows = query("""select r.rule_id,v.id,v.condition_tree from knowledge.rules r join knowledge.rule_versions v on v.rule_id=r.id
        join knowledge.release_members m on m.rule_version_id=v.id join knowledge.knowledge_releases k on k.id=m.release_id
        where k.release_code='v36.0.0' and r.has_unsupported_predicate and r.origin_group='v29_v35_canonical'
        and not r.scoring_eligibility order by r.rule_id""").all()
        if len(rows) != 30:
            raise ValueError("Unexpected legacy inventory")
        expected = {}
        for rid, vid, tree in rows:
            if _convert_legacy_cond(source[rid]) != tree:
                raise ValueError(rid)
            expected[rid] = source[rid]
        digest = hashlib.sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest()
        existing = query(
            "select id from knowledge.knowledge_releases where release_code=:code", code=TARGET
        ).scalar_one_or_none()
        if existing is None:
            existing = query(
                """insert into knowledge.knowledge_releases(release_code,description,is_active,manifest_sha256,rule_count,created_at)
            values(:code,'Private legacy research only',false,:digest,30,now()) returning id""",
                code=TARGET,
                digest=digest,
            ).scalar_one()
            for rid, vid, _ in rows:
                for table in (
                    "rule_exceptions",
                    "rule_cancellations",
                    "rule_required_facts",
                    "rule_conditions",
                ):
                    if query(
                        f"select count(*) from knowledge.{table} where rule_version_id=:vid",
                        vid=vid,
                    ).scalar_one():
                        raise ValueError((rid, table))
                payload = json.dumps(expected[rid], sort_keys=True)
                new = query(
                    """insert into knowledge.rule_versions(rule_id,version_no,condition_schema_version,condition_tree,summary_en,summary_hi,interpretation_en,interpretation_hi,ambiguities,qualifies,version_sha256,change_reason,created_at)
                select rule_id,version_no+1,53,cast(:payload as jsonb),summary_en,summary_hi,interpretation_en,interpretation_hi,ambiguities,qualifies,:sha,'Recover private original conditions for isolated evaluation',now()
                from knowledge.rule_versions where id=:vid returning id""",
                    vid=vid,
                    payload=payload,
                    sha=hashlib.sha256((rid + payload).encode()).hexdigest(),
                ).scalar_one()
                query(
                    """insert into knowledge.rule_outcomes(rule_version_id,outcome_key,polarity,text_en,text_hi,domain_codes,event_codes,extra,created_at)
                select :new,outcome_key,polarity,text_en,text_hi,domain_codes,event_codes,extra,now() from knowledge.rule_outcomes where rule_version_id=:vid""",
                    new=new,
                    vid=vid,
                )
                query(
                    "insert into knowledge.release_members values(:release,:new)",
                    release=existing,
                    new=new,
                )
        verified = query(
            """select r.rule_id,v.condition_tree from knowledge.rules r join knowledge.rule_versions v on v.rule_id=r.id
        join knowledge.release_members m on m.rule_version_id=v.id join knowledge.knowledge_releases k on k.id=m.release_id
        join knowledge.rule_outcomes o on o.rule_version_id=v.id where k.id=:release and not k.is_active and k.manifest_sha256=:digest
        and not r.scoring_eligibility and k.rule_count=30""",
            release=existing,
            digest=digest,
        ).all()
        if len(verified) != 30 or dict(verified) != expected:
            raise ValueError("Release mismatch")
        print(TARGET, len(verified), digest, "apply" if apply else "rollback")
        if not apply:
            conn.rollback()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    build(parser.parse_args().apply)
