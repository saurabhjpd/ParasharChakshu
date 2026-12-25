"""Additive V37 populator for knowledge.rule_equivalences & knowledge.rule_relationships.

Idempotent: inserts exact SHA-256 payload duplicates between bphs_wave and
compiled_kb_8082 (819 pairs) without mutating knowledge.rules or release v36.0.0.
"""

from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy import text

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def main() -> int:
    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("migrator"), pool_size=2)
    try:
        with eng.begin() as conn:
            pairs = conn.execute(
                text(
                    """
                    SELECT r1.id AS bphs_id,
                           r2.id AS compiled_id,
                           o1.record_sha256
                    FROM knowledge.rules r1
                    JOIN knowledge.original_records o1 ON o1.id = r1.original_record_id
                    JOIN knowledge.original_records o2
                      ON o2.record_sha256 = o1.record_sha256 AND o2.id <> o1.id
                    JOIN knowledge.rules r2 ON r2.original_record_id = o2.id
                    WHERE r1.origin_group = 'bphs_wave'
                      AND r2.origin_group = 'compiled_kb_8082'
                    ORDER BY r1.id
                    """
                )
            ).all()

            inserted_eq = 0
            inserted_rel = 0
            for bphs_id, compiled_id, sha in pairs:
                res_eq = conn.execute(
                    text(
                        """
                        INSERT INTO knowledge.rule_equivalences
                            (rule_a_id, rule_b_id, equivalence_type)
                        SELECT :a, :b, 'EXACT_DUPLICATE'
                        WHERE NOT EXISTS (
                            SELECT 1 FROM knowledge.rule_equivalences
                            WHERE rule_a_id = :a AND rule_b_id = :b
                              AND equivalence_type = 'EXACT_DUPLICATE'
                        )
                        """
                    ),
                    {"a": int(bphs_id), "b": int(compiled_id)},
                )
                inserted_eq += res_eq.rowcount or 0

                res_rel = conn.execute(
                    text(
                        """
                        INSERT INTO knowledge.rule_relationships
                            (from_rule_id, to_rule_id, relationship_type, notes)
                        SELECT :a, :b, 'EXACT_PAYLOAD_DUPLICATE', :notes
                        WHERE NOT EXISTS (
                            SELECT 1 FROM knowledge.rule_relationships
                            WHERE from_rule_id = :a AND to_rule_id = :b
                              AND relationship_type = 'EXACT_PAYLOAD_DUPLICATE'
                        )
                        """
                    ),
                    {
                        "a": int(bphs_id),
                        "b": int(compiled_id),
                        "notes": f"Identical original payload SHA-256: {sha}",
                    },
                )
                inserted_rel += res_rel.rowcount or 0

            total_eq = conn.execute(
                text("SELECT count(*) FROM knowledge.rule_equivalences")
            ).scalar_one()
            total_rel = conn.execute(
                text("SELECT count(*) FROM knowledge.rule_relationships")
            ).scalar_one()

        print(
            f"pairs_found={len(pairs)} inserted_eq={inserted_eq} total_eq={total_eq} "
            f"inserted_rel={inserted_rel} total_rel={total_rel}"
        )
        return 0 if total_eq == 819 and total_rel == 819 else 1
    finally:
        eng.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
