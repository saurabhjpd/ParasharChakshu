"""Repair four version-local outcome omissions in a separate inactive release."""

import argparse
import hashlib
import json
import re

from sqlalchemy import text
from sqlalchemy.engine import make_url

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine

SOURCE = "v51_candidate_03_verified"
TARGET = "v52_research_01"
FIXES = {"SC-13-01-MO", "SC-13-01-SU", "SC-15-JU-DEEP-DEB", "SC-15-VE-DEEP-DEB"}


def build(database: str, apply: bool = False) -> None:
    if database != "parashar_knowledge" and not re.fullmatch("pc52qa_[0-9]+", database):
        raise ValueError("Unexpected database")
    url = make_url(load_persistence_config().url_for("migrator")).set(database=database)
    engine = create_db_engine(url.render_as_string(hide_password=False))
    with engine.begin() as conn:
        conn.execute(text("select pg_advisory_xact_lock(5252001)"))

        def query(sql: str, **kw: object):
            return conn.execute(text(sql), kw)

        if query("select current_database()").scalar_one() != database:
            raise ValueError("Database mismatch")
        parent = query(
            "select id from knowledge.knowledge_releases where release_code=:code and not is_active",
            code=SOURCE,
        ).scalar_one()
        existing = query(
            "select id from knowledge.knowledge_releases where release_code=:code and not is_active",
            code=TARGET,
        ).scalar_one_or_none()
        if existing is None:
            rows = query(
                """SELECT r.rule_id,v.id,v.rule_id,v.condition_tree,v.version_no
                FROM knowledge.release_members m join knowledge.rule_versions v on v.id=m.rule_version_id
                join knowledge.rules r on r.id=v.rule_id where m.release_id=:id and not exists
                (select from knowledge.rule_outcomes o where o.rule_version_id=v.id)""",
                id=parent,
            ).all()
            if len(rows) != 4 or {row[0] for row in rows} != FIXES:
                raise ValueError("Unexpected missing outcomes")
            existing = query(
                """insert into knowledge.knowledge_releases(release_code,description,is_active,manifest_sha256,rule_count,created_at)
            values (:code,:description,false,'',0,now()) returning id""",
                code=TARGET,
                description=f"Research only. Restore four version-local outcomes from v1. Parent {SOURCE}",
            ).scalar_one()
            query(
                """insert into knowledge.release_members select :target,rule_version_id from knowledge.release_members
            where release_id=:parent and not(rule_version_id=any(:omit))""",
                target=existing,
                parent=parent,
                omit=[r[1] for r in rows],
            )
            for rid, vid, rule, tree, version in rows:
                if version != 2:
                    raise ValueError(rid)
                prior = query(
                    "select id from knowledge.rule_versions where rule_id=:rule and version_no=1",
                    rule=rule,
                ).scalar_one()
                outcome = query(
                    "select outcome_key,polarity,text_en,text_hi,domain_codes,event_codes,extra from knowledge.rule_outcomes where rule_version_id=:prior",
                    prior=prior,
                ).one()
                if not outcome[0].startswith(rid + "-"):
                    raise ValueError(rid)
                for table in [
                    "rule_exceptions",
                    "rule_cancellations",
                    "rule_required_facts",
                    "rule_conditions",
                ]:
                    if query(
                        f"select count(*) from knowledge.{table} where rule_version_id in (:prior,:vid)",
                        prior=prior,
                        vid=vid,
                    ).scalar_one():
                        raise ValueError("Review version-specific dependencies")
                sha = hashlib.sha256(
                    json.dumps([rid, tree, list(outcome)], sort_keys=True).encode()
                ).hexdigest()
                new = query(
                    """insert into knowledge.rule_versions(rule_id,version_no,condition_schema_version,condition_tree,summary_en,summary_hi,interpretation_en,interpretation_hi,ambiguities,qualifies,version_sha256,change_reason,created_at)
                select rule_id,3,condition_schema_version,condition_tree,summary_en,summary_hi,interpretation_en,interpretation_hi,ambiguities,qualifies,:sha,'Reattach v1 outcome to v2 condition for research',now() from knowledge.rule_versions where id=:vid returning id""",
                    sha=sha,
                    vid=vid,
                ).scalar_one()
                query(
                    """insert into knowledge.rule_outcomes(rule_version_id,outcome_key,polarity,text_en,text_hi,domain_codes,event_codes,extra,created_at)
                 select :new,outcome_key,polarity,text_en,text_hi,domain_codes,event_codes,extra,now() from knowledge.rule_outcomes where rule_version_id=:prior""",
                    new=new,
                    prior=prior,
                )
                query(
                    "insert into knowledge.release_members values (:target,:new)",
                    target=existing,
                    new=new,
                )
        manifest = query(
            """select r.rule_id,v.version_sha256,v.version_no from knowledge.release_members m
              join knowledge.rule_versions v on v.id=m.rule_version_id join knowledge.rules r on r.id=v.rule_id
              where m.release_id=:target and not r.scoring_eligibility and exists(select from knowledge.rule_outcomes o where o.rule_version_id=v.id)
              order by r.rule_id""",
            target=existing,
        ).all()
        if (
            len(manifest) != 2892
            or len({r[0] for r in manifest}) != 2892
            or {r[0] for r in manifest if r[2] == 3} != FIXES
        ):
            raise ValueError("Incomplete target")
        digest = hashlib.sha256(json.dumps([list(r) for r in manifest]).encode()).hexdigest()
        query(
            "update knowledge.knowledge_releases set rule_count=:n,manifest_sha256=:digest where id=:target and manifest_sha256=''",
            target=existing,
            n=len(manifest),
            digest=digest,
        )
        if (
            query(
                "select manifest_sha256 from knowledge.knowledge_releases where id=:target",
                target=existing,
            ).scalar_one()
            != digest
        ):
            raise ValueError("Release changed")
        if not apply:
            conn.rollback()
        print(database, TARGET, len(manifest), digest, "apply" if apply else "dry run")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("database")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    build(args.database, args.apply)
