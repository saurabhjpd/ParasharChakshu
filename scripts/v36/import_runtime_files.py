"""Add file-level runtime metadata without adding duplicate rules to a release."""

import gzip
import hashlib
import json
from pathlib import Path

from sqlalchemy.dialects.postgresql import insert

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine
from parashar.persistence.models.knowledge import OriginalRecord


def main():
    base = Path(__file__).resolve().parents[2] / "src/parashar/knowledge"
    engine = create_db_engine(load_persistence_config().url_for("migrator"))
    added = 0
    with engine.begin() as conn:
        if conn.exec_driver_sql("select current_database()").scalar() != "parashar_knowledge":
            raise RuntimeError("Wrong database")
        for p in sorted(
            [
                *base.glob("rules_*.json"),
                base / "dasha_passage_register.json",
                base / "sources.json",
                base / "classical_sources_v17.json",
                base / "compiled_kb_bundle.json.gz",
            ]
        ):
            raw = p.read_bytes()
            obj = json.loads(gzip.decompress(raw) if p.suffix == ".gz" else raw)
            if p.suffix == ".gz":
                del obj["rules"]
            name = p.name if p.suffix != ".gz" else "compiled_metadata"
            row = (
                insert(OriginalRecord)
                .values(
                    artifact_id="corpus_file:" + name,
                    original_key=name,
                    record_sha256=hashlib.sha256(raw).hexdigest(),
                    payload_json=obj if isinstance(obj, dict) else {"items": obj},
                    is_restricted=False,
                )
                .on_conflict_do_nothing(index_elements=["artifact_id", "original_key"])
                .returning(OriginalRecord.id)
            )
            added += int(conn.execute(row).scalar() is not None)
    print("Added runtime artifacts", added)


if __name__ == "__main__":
    main()
