"""Idempotent end-to-end V36 knowledge migration into PostgreSQL (parashar_knowledge).

Migrates:
  1. Reference master data (9 grahas, 12 rashis, 12 bhavas, 27 nakshatras, 108 padas,
     16 vargas, 15 domains, 20 events, 25 rule categories, 29 operators, UK karakatvas)
  2. Knowledge inventory documents + classical books/authors/editions + 395 OCR pages
  3. 3,076 Sanskrit corpus records (SC 1,942, PH 851, UK 283) + ambiguities
  4. 171 Dasha passages (sources.passages)
  5. 8,082 BPHS compiled bundle rules + 819 BPHS wave records + 262 Dasha clauses
  6. 133 BPHS classical JSON files (90 Dasha + 40 V9-V11 + 3 V12 Vargas)
  7. 394 V29-V35 canonical rules (incl. 30 UNSUPPORTED_LEGACY preserved verbatim)
  8. Hindi Jyotish dictionary entries
  9. Immutable release v36.0.0 + governance import_runs & migration_manifest
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "scripts/v36"))

from import_reference_data import import_reference
from inventory_knowledge import build_inventory

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine, create_session_factory
from parashar.persistence.models import governance as gm
from parashar.persistence.models import knowledge as km
from parashar.persistence.models import prediction as pm
from parashar.persistence.models import reference as rm
from parashar.persistence.models import sources as sm


def _sha256_obj(obj: Any) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _git_sha() -> str:
    try:
        return (
            subprocess.check_output(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], text=True)
            .strip()
        )
    except Exception:
        return "unknown"


def _ensure_books(session: Session) -> dict[str, int]:
    authors = [
        ("PARASHARA", "Maharshi Parashara", "महर्षि पराशरः", "Classical"),
        ("SHRINIVASA", "Shrinivasa Mahadeva Pathak", "श्रीनिवास महादेवपाठकः", "Classical"),
        ("RAMANUJACHARYA", "Ramanujacharya", "रामानुजाचार्यः", "Classical"),
        ("MANTRESHWARA", "Mantreshwara", "मन्त्रेश्वरः", "Classical"),
        ("VENKATESH", "Venkatesh Sharma", "वेङ्कटेश शर्मा", "Classical"),
        ("KALIDASA", "Kalidasa (Uttara Kalamrita)", "कालिदासः", "Classical"),
    ]
    session.execute(
        pg_insert(sm.Author)
        .values([{"code": c, "name_en": e, "name_sa": s, "era": er} for c, e, s, er in authors])
        .on_conflict_do_nothing(index_elements=["code"])
    )
    author_ids = dict(session.execute(select(sm.Author.code, sm.Author.id)).all())

    books = [
        ("BPHS", "Brihat Parashara Hora Shastra", "बृहत् पराशर होरा शास्त्र", "बृहत्पाराशरहोराशास्त्रम्", author_ids.get("PARASHARA"), 97, "PUBLIC_CLASSICAL"),
        ("DASHAPHAL_DARPAN", "Dashaphal Darpan", "दशाफल दर्पण", "दशाफलदर्पणम्", author_ids.get("SHRINIVASA"), 26, "PRIVATE_RESTRICTED"),
        ("BHAVARTHA_RATNAKARA", "Bhavartha Ratnakara", "भावार्थ रत्नाकर", "भावार्थरत्नाकरः", author_ids.get("RAMANUJACHARYA"), 12, "PRIVATE_RESTRICTED"),
        ("PHALADEEPIKA", "Phaladeepika", "फलदीपिका", "फलदीपिका", author_ids.get("MANTRESHWARA"), 28, "PUBLIC_CLASSICAL"),
        ("SARVARTHA_CHINTAMANI", "Sarvartha Chintamani", "सर्वार्थ चिन्तामणि", "सर्वार्थचिन्तामणिः", author_ids.get("VENKATESH"), 17, "PUBLIC_CLASSICAL"),
        ("UTTARA_KALAMRITA", "Uttara Kalamrita", "उत्तर कालामृत", "उत्तरकालामृतम्", author_ids.get("KALIDASA"), 9, "PUBLIC_CLASSICAL"),
    ]
    session.execute(
        pg_insert(sm.Book)
        .values([
            {
                "code": b[0], "title_en": b[1], "title_hi": b[2], "title_sa": b[3],
                "author_id": b[4], "tradition": "Parashari", "declared_chapters": b[5],
                "access_class": b[6], "extra": {},
            }
            for b in books
        ])
        .on_conflict_do_nothing(index_elements=["code"])
    )
    session.flush()
    return dict(session.execute(select(sm.Book.code, sm.Book.id)).all())


def _import_documents_and_pages(session: Session, inv: dict[str, Any], book_ids: dict[str, int]) -> dict[str, int]:
    inserted = 0
    for a in inv["artifacts"]:
        rel = a["relative_path"].lower()
        bk = None
        if "sarvartha" in rel or "sc_" in rel:
            bk = book_ids.get("SARVARTHA_CHINTAMANI")
        elif "phaladeepika" in rel or "ph_" in rel:
            bk = book_ids.get("PHALADEEPIKA")
        elif "uttara" in rel or "uk_" in rel:
            bk = book_ids.get("UTTARA_KALAMRITA")
        elif "bhavartha" in rel or "br_" in rel:
            bk = book_ids.get("BHAVARTHA_RATNAKARA")
        elif "dashaphal" in rel or "dd_" in rel:
            bk = book_ids.get("DASHAPHAL_DARPAN")
        elif "bphs" in rel or "classical/" in rel or "dasha_" in rel:
            bk = book_ids.get("BPHS")

        stmt = pg_insert(sm.SourceDocument).values(
            artifact_id=a["artifact_id"],
            book_id=bk,
            relative_path=a["relative_path"],
            file_format=a["file_format"],
            file_size_bytes=min(a["file_size_bytes"], 2_000_000_000),
            sha256=a["sha256"],
            encoding=a["encoding"],
            record_count=a["record_count"],
            authority_class=a["authority_classification"],
            privacy_class=a["privacy_classification"],
            extra={"migration_destination": a["migration_destination"], "eligibility": a["migration_eligibility"]},
        ).on_conflict_do_nothing(index_elements=["artifact_id"])
        res = session.execute(stmt)
        inserted += res.rowcount or 0
    session.flush()

    # Import LOW_CONFIDENCE_OCR_PAGES.csv -> sources.source_pages
    ocr_pages = 0
    csv_path = REPO_ROOT / ".local-books/v29_v35/LOW_CONFIDENCE_OCR_PAGES.csv"
    if csv_path.exists():
        # Create one synthetic doc record per book if not already present
        docs_by_key: dict[str, int] = {}
        for row in csv.DictReader(csv_path.open(encoding="utf-8")):
            bkey = row["book"]
            if bkey not in docs_by_key:
                art_id = f"OCR-PDF-{bkey[:40]}"
                existing = session.execute(
                    select(sm.SourceDocument.id).where(sm.SourceDocument.artifact_id == art_id)
                ).scalar_one_or_none()
                if existing is None:
                    existing = session.execute(
                        pg_insert(sm.SourceDocument).values(
                            artifact_id=art_id,
                            book_id=None,
                            relative_path=f".local-books/pdf/{bkey}.pdf",
                            file_format="pdf",
                            file_size_bytes=0,
                            sha256=hashlib.sha256(bkey.encode()).hexdigest(),
                            encoding="binary",
                            authority_class="OCR_ARTIFACT",
                            privacy_class="PRIVATE_RESTRICTED",
                            extra={"ocr_source_book": bkey},
                        ).returning(sm.SourceDocument.id)
                    ).scalar_one()
                docs_by_key[bkey] = existing
            pdf_p = int(row["pdf_page"])
            conf = int(row["ocr_confidence"]) if row.get("ocr_confidence", "").isdigit() else None
            flags = [fl.strip() for fl in (row.get("flags") or "").split(",") if fl.strip()]
            res = session.execute(
                pg_insert(sm.SourcePage).values(
                    document_id=docs_by_key[bkey],
                    pdf_page=pdf_p,
                    ocr_confidence=conf,
                    ocr_status="LOW_CONFIDENCE",
                    flags=flags,
                ).on_conflict_do_nothing(index_elements=["document_id", "pdf_page"])
            )
            ocr_pages += res.rowcount or 0
    return {"documents_inserted": inserted, "ocr_pages_inserted": ocr_pages}


def _import_sanskrit_corpus(session: Session, book_ids: dict[str, int]) -> dict[str, int]:
    rt = REPO_ROOT / "research/transcriptions"
    inserted = 0
    unchanged = 0
    ambiguities_added = 0
    by_book: dict[str, int] = {}

    for fp in sorted(rt.glob("*.jsonl")):
        fname = fp.name
        if fname.startswith("sarvartha_chintamani"):
            bcode = "SARVARTHA_CHINTAMANI"
        elif fname.startswith("phaladeepika"):
            bcode = "PHALADEEPIKA"
        elif fname.startswith("uttara_kalamrita"):
            bcode = "UTTARA_KALAMRITA"
        else:
            bcode = "PHALADEEPIKA"
        bid = book_ids[bcode]
        method = "WIKISOURCE" if "wikisource" in fname else "VISUAL_SCAN"

        for idx, line in enumerate(fp.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            obj = json.loads(line)
            vuid = f"{bcode}:{fname}:{idx}"
            sha = _sha256_obj(obj)
            by_book[bcode] = by_book.get(bcode, 0) + 1
            exists_id = session.execute(
                select(sm.Verse.id).where(sm.Verse.verse_uid == vuid)
            ).scalar_one_or_none()
            if exists_id is not None:
                unchanged += 1
                continue
            vid = session.execute(
                pg_insert(sm.Verse).values(
                    verse_uid=vuid,
                    book_id=bid,
                    chapter_label=str(obj.get("chapter") or "Unknown"),
                    section_label=str(obj.get("section") or "") or None,
                    verse_start=str(obj.get("verse_start") or "") or None,
                    verse_end=str(obj.get("verse_end") or "") or None,
                    pdf_page=obj.get("pdf_page"),
                    printed_page=obj.get("printed_page"),
                    disposition=str(obj.get("disposition") or "PREDICTIVE_RULE"),
                    language=str(obj.get("language") or "sa"),
                    sanskrit_text=obj.get("sanskrit_text"),
                    commentary_text=obj.get("commentary_text"),
                    confidence=str(obj.get("confidence") or "MEDIUM"),
                    ocr_status="VERIFIED_SCAN" if obj.get("confidence") == "HIGH" else "E_TEXT",
                    unclear_spans=obj.get("unclear_spans") or [],
                    record_sha256=sha,
                    access_class="PUBLIC_CLASSICAL",
                    review_status="PENDING",
                    extra={
                        "source_file": fname,
                        "source_license": obj.get("source_license"),
                        "wikisource_oldid": obj.get("wikisource_oldid"),
                        "notes": obj.get("notes"),
                    },
                ).returning(sm.Verse.id)
            ).scalar_one()
            if obj.get("sanskrit_text"):
                session.execute(
                    pg_insert(sm.Transcription).values(
                        verse_id=vid,
                        method=method,
                        confidence=str(obj.get("confidence") or "MEDIUM"),
                        text_sa=str(obj["sanskrit_text"]),
                        notes=obj.get("notes"),
                    )
                )
            for span in obj.get("unclear_spans") or []:
                session.execute(
                    pg_insert(sm.Ambiguity).values(
                        verse_id=vid,
                        ambiguity_type="UNCLEAR_SPAN",
                        span_text=str(span),
                        resolution_status="OPEN",
                    )
                )
                ambiguities_added += 1
            inserted += 1
    return {
        "inserted": inserted,
        "unchanged": unchanged,
        "ambiguities_added": ambiguities_added,
        "by_book": sum(by_book.values()),
    }


def _import_dasha_passages(session: Session, book_ids: dict[str, int]) -> int:
    fp = REPO_ROOT / "src/parashar/knowledge/dasha_passage_register.json"
    data = json.loads(fp.read_text(encoding="utf-8"))
    passages = data.get("passages", [])
    bid = book_ids["BPHS"]
    inserted = 0
    for p in passages:
        puid = str(p.get("passage_id") or p.get("id") or _sha256_obj(p)[:16])
        res = session.execute(
            pg_insert(sm.Passage).values(
                passage_uid=puid,
                book_id=bid,
                period_group=str(p.get("period_group") or p.get("level") or "") or None,
                md_lord=p.get("md") or p.get("md_lord"),
                ad_lord=p.get("ad") or p.get("ad_lord"),
                pd_lord=p.get("pd") or p.get("pd_lord"),
                verse_start=str(p.get("verse_start") or "") or None,
                verse_end=str(p.get("verse_end") or "") or None,
                page_ref=str(p.get("page") or p.get("pdf_page") or "") or None,
                extraction_status=str(p.get("status") or p.get("extraction_status") or "EXTRACTED")[:48],
                excerpt_text=p.get("excerpt") or p.get("source_excerpt"),
                extra={"chapter": p.get("chapter"), "raw_keys": list(p.keys())[:20]},
            ).on_conflict_do_nothing(index_elements=["passage_uid"])
        )
        inserted += res.rowcount or 0
    return inserted


def _upsert_rule_record(
    session: Session,
    *,
    rule_id: str,
    origin_group: str,
    book_code: str | None,
    source_id: str | None,
    artifact_id: str,
    payload: dict[str, Any],
    condition_tree: dict[str, Any],
    rule_kind: str = "CONDITIONAL",
    is_executable: bool = False,
    has_unsupported: bool = False,
    is_reference_only: bool = False,
    is_restricted: bool = False,
    runtime_status: str = "INACTIVE",
    engineering_status: str = "IMPORTED",
    outcomes: list[dict[str, Any]] | None = None,
    exceptions: list[Any] | None = None,
    cancellations: list[Any] | None = None,
    summary_en: str | None = None,
    summary_hi: str | None = None,
) -> tuple[bool, int]:
    """Insert rule + version + original_record idempotently; returns (inserted, rule_version_id)."""
    existing = session.execute(
        select(km.Rule.id).where(km.Rule.rule_id == rule_id)
    ).scalar_one_or_none()
    if existing is not None:
        rvid = session.execute(
            select(km.RuleVersion.id).where(km.RuleVersion.rule_id == existing, km.RuleVersion.version_no == 1)
        ).scalar_one()
        return False, rvid

    sha = _sha256_obj(payload)
    orig_id = session.execute(
        pg_insert(km.OriginalRecord).values(
            artifact_id=artifact_id,
            original_key=rule_id[:250],
            record_sha256=sha,
            payload_json=None if is_restricted else payload,
            is_restricted=is_restricted,
        ).on_conflict_do_nothing(index_elements=["artifact_id", "original_key"]).returning(km.OriginalRecord.id)
    ).scalar_one_or_none()
    if orig_id is None:
        orig_id = session.execute(
            select(km.OriginalRecord.id).where(
                km.OriginalRecord.artifact_id == artifact_id,
                km.OriginalRecord.original_key == rule_id[:250],
            )
        ).scalar_one()

    rid = session.execute(
        pg_insert(km.Rule).values(
            rule_id=rule_id,
            original_rule_id=rule_id,
            origin_group=origin_group,
            book_code=book_code,
            source_id=source_id,
            current_version=1,
            rule_kind=rule_kind,
            source_verification_status="UNVERIFIED",
            engineering_status=engineering_status,
            runtime_status=runtime_status,
            expert_review_status="PENDING",
            scoring_eligibility=False,
            is_executable=is_executable,
            has_unsupported_predicate=has_unsupported,
            is_reference_only=is_reference_only,
            is_restricted=is_restricted,
            original_record_id=orig_id,
        ).returning(km.Rule.id)
    ).scalar_one()

    rvid = session.execute(
        pg_insert(km.RuleVersion).values(
            rule_id=rid,
            version_no=1,
            condition_schema_version=1,
            condition_tree=condition_tree,
            summary_en=summary_en,
            summary_hi=summary_hi,
            ambiguities=payload.get("ambiguities") if isinstance(payload.get("ambiguities"), list) else [],
            qualifies=payload.get("qualifies") if isinstance(payload.get("qualifies"), dict) else {},
            version_sha256=_sha256_obj(condition_tree),
            change_reason="v36_initial_migration",
        ).returning(km.RuleVersion.id)
    ).scalar_one()

    if outcomes:
        out_rows = []
        for idx, o in enumerate(outcomes):
            if not isinstance(o, dict):
                continue
            okey = str(o.get("outcome_id") or o.get("id") or f"{rule_id}:O{idx+1}")[:190]
            en = o.get("en") or o.get("text_en") or o.get("effect_en") or o.get("summary_en")
            hi = o.get("hi") or o.get("text_hi") or o.get("effect_hi") or o.get("summary_hi")
            out_rows.append(
                {
                    "rule_version_id": rvid,
                    "outcome_key": okey,
                    "polarity": str(o.get("polarity") or o.get("direction") or "NEUTRAL")[:24],
                    "text_en": str(en) if en is not None else None,
                    "text_hi": str(hi) if hi is not None else None,
                    "domain_codes": o.get("domains") or o.get("domain_keys") or [],
                    "event_codes": o.get("events") or o.get("event_keys") or [],
                    "extra": {},
                }
            )
        if out_rows:
            session.bulk_insert_mappings(km.RuleOutcome, out_rows)

    for idx, ex in enumerate(exceptions or []):
        session.execute(
            pg_insert(km.RuleException).values(
                rule_version_id=rvid,
                exception_key=f"{rule_id}:EX{idx+1}"[:125],
                condition_json=ex if isinstance(ex, dict) else {"raw": str(ex)},
                description=ex.get("description") if isinstance(ex, dict) else str(ex),
            )
        )
    for idx, cx in enumerate(cancellations or []):
        session.execute(
            pg_insert(km.RuleCancellation).values(
                rule_version_id=rvid,
                cancellation_key=f"{rule_id}:CX{idx+1}"[:125],
                condition_json=cx if isinstance(cx, dict) else {"raw": str(cx)},
                effect="SUPPRESS",
                description=cx.get("description") if isinstance(cx, dict) else str(cx),
            )
        )
    return True, rvid


def _import_all_rules(session: Session) -> dict[str, Any]:
    stats: dict[str, int] = {}
    all_rv_ids: list[int] = []

    # 1. BPHS compiled_kb_bundle.json.gz (8,082 rules) — bulk idempotent
    cb = REPO_ROOT / "src/parashar/knowledge/compiled_kb_bundle.json.gz"
    bundle = json.loads(gzip.decompress(cb.read_bytes()).decode("utf-8"))
    b_rules = bundle.get("rules", [])
    existing_ids = set(session.execute(select(km.Rule.rule_id)).scalars().all())
    ins = 0
    for idx, r in enumerate(b_rules):
        rid = str(r.get("id") or r.get("rule_id") or f"KB-{idx:05d}")
        if rid in existing_ids:
            continue
        existing_ids.add(rid)
        created, rvid = _upsert_rule_record(
            session,
            rule_id=rid,
            origin_group="compiled_kb_8082",
            book_code="BPHS",
            source_id=str(r.get("source_id") or "") or None,
            artifact_id="compiled_kb_bundle.json.gz",
            payload=r,
            condition_tree=r.get("conditions") if isinstance(r.get("conditions"), dict) else {"raw": r.get("when") or r.get("condition") or {}},
            rule_kind=str(r.get("kind") or r.get("rule_type") or "LEGACY_KB")[:48],
            is_executable=bool(r.get("when") or r.get("conditions")),
            summary_en=str(r.get("en") or r.get("text_en") or r.get("interpretation") or "") or None,
            summary_hi=str(r.get("hi") or r.get("text_hi") or "") or None,
        )
        if created:
            ins += 1
        all_rv_ids.append(rvid)
    stats["compiled_kb_inserted"] = ins
    session.flush()

    # 2. BPHS waves (819 records)
    w_ins = 0
    for fp in sorted((REPO_ROOT / "src/parashar/knowledge/bphs_waves").glob("*.json")):
        d = json.loads(fp.read_text(encoding="utf-8"))
        rows = d.get("rules", d) if isinstance(d, dict) else d
        for idx, r in enumerate(rows):
            raw_id = str(r.get("id") or r.get("rule_id") or f"{fp.stem}-{idx+1:03d}")
            rid = f"WAVE:{raw_id}"
            created, rvid = _upsert_rule_record(
                session,
                rule_id=rid,
                origin_group="bphs_wave",
                book_code="BPHS",
                source_id=str(r.get("source_id") or raw_id)[:128],
                artifact_id=fp.name,
                payload=r,
                condition_tree={"raw": r.get("condition") or r.get("conditions") or {}},
                rule_kind=str(r.get("rule_type") or "WAVE_RULE")[:48],
                summary_en=str(r.get("interpretation") or r.get("en") or "") or None,
            )
            if created:
                w_ins += 1
            all_rv_ids.append(rvid)
    stats["bphs_waves_inserted"] = w_ins
    session.flush()

    # 3. Dasha clauses (262 clauses)
    dc = json.loads((REPO_ROOT / "src/parashar/knowledge/dasha_clauses.json").read_text(encoding="utf-8"))
    dc_ins = 0
    for idx, c in enumerate(dc.get("clauses", [])):
        raw_id = str(c.get("clause_id") or c.get("id") or f"DC-{idx+1:04d}")
        rid = f"DC:{raw_id}"
        created, rvid = _upsert_rule_record(
            session,
            rule_id=rid,
            origin_group="dasha_clause_v7_v8",
            book_code="BPHS",
            source_id=str(c.get("passage_id") or "") or None,
            artifact_id="dasha_clauses.json",
            payload=c,
            condition_tree=c.get("condition_tree") if isinstance(c.get("condition_tree"), dict) else {"raw": c.get("conditions") or {}},
            rule_kind="CONDITIONAL" if c.get("conditions") or c.get("condition_tree") else "UNCONDITIONAL",
            is_executable=bool(c.get("executable") or c.get("condition_tree")),
            outcomes=c.get("outcomes") if isinstance(c.get("outcomes"), list) else [],
        )
        if created:
            dc_ins += 1
        all_rv_ids.append(rvid)
    stats["dasha_clauses_inserted"] = dc_ins
    session.flush()

    # 4. Classical JSON files (133 files: 90 Dasha + 40 V9-V11 + 3 V12 Vargas)
    cl_ins = 0
    cl_dir = REPO_ROOT / "src/parashar/knowledge/classical"
    for fp in sorted(cl_dir.rglob("*.json")):
        d = json.loads(fp.read_text(encoding="utf-8"))
        items = d.get("clauses") or d.get("rules") or []
        if not isinstance(items, list):
            continue
        group = f"classical_{fp.parent.name}"
        for idx, c in enumerate(items):
            raw_id = str(c.get("clause_id") or c.get("rule_id") or c.get("id") or f"{fp.stem}-{idx+1:03d}")
            rid = f"CL:{raw_id}"
            cond = c.get("conditions") or c.get("condition_tree") or {}
            if not isinstance(cond, dict):
                cond = {"all": cond} if isinstance(cond, list) else {"raw": cond}
            created, rvid = _upsert_rule_record(
                session,
                rule_id=rid,
                origin_group=group,
                book_code="BPHS",
                source_id=str(c.get("source_id") or c.get("verse_ref") or "")[:128] or None,
                artifact_id=f"classical/{fp.parent.name}/{fp.name}",
                payload=c,
                condition_tree=cond,
                rule_kind=str(c.get("clause_type") or "CONDITIONAL")[:48],
                is_executable=bool(cond),
                runtime_status="ENABLED_BY_DEFAULT",
                engineering_status="RECONSTRUCTED",
                outcomes=c.get("outcomes") if isinstance(c.get("outcomes"), list) else [],
                exceptions=c.get("exceptions") if isinstance(c.get("exceptions"), list) else [],
                cancellations=c.get("cancellations") if isinstance(c.get("cancellations"), list) else [],
            )
            if created:
                cl_ins += 1
            all_rv_ids.append(rvid)
    stats["classical_133_inserted"] = cl_ins
    session.flush()

    # 5. V29-V35 canonical_rules.json (394 rules, private — payload NOT exposed publicly)
    cr_path = REPO_ROOT / ".local-books/v29_v35/canonical_rules.json"
    v35_ins = 0
    v35_unsup = 0
    if cr_path.exists():
        cr = json.loads(cr_path.read_text(encoding="utf-8"))
        for r in cr.get("rules", []):
            rid = str(r["rule_id"])
            src = r.get("source") if isinstance(r.get("source"), dict) else {}
            bcode = str(src.get("book") or src.get("book_code") or "UNKNOWN")[:64]
            conds = r.get("conditions") or {}
            cond_tree = conds if isinstance(conds, dict) else {"all": conds}
            has_unsup = "UNSUPPORTED" in json.dumps(r, ensure_ascii=False)
            if has_unsup:
                v35_unsup += 1
            is_ref = bcode == "UTTARA_KALAMRITA" and not r.get("outcomes")
            created, rvid = _upsert_rule_record(
                session,
                rule_id=rid,
                origin_group="v29_v35_canonical",
                book_code=bcode,
                source_id=str(src.get("source_id") or src.get("chapter") or "")[:128] or None,
                artifact_id="v29_v35/canonical_rules.json",
                payload=r,
                condition_tree=cond_tree,
                rule_kind="REFERENCE_ONLY" if is_ref else "CONDITIONAL",
                is_executable=not has_unsup and not is_ref,
                has_unsupported=has_unsup,
                is_reference_only=is_ref,
                is_restricted=True,
                runtime_status="OPT_IN_V35",
                engineering_status=str(r.get("engineering_status") or "CANONICAL")[:48],
                outcomes=r.get("outcomes") if isinstance(r.get("outcomes"), list) else [],
                exceptions=r.get("exceptions") if isinstance(r.get("exceptions"), list) else [],
                cancellations=r.get("cancellations") if isinstance(r.get("cancellations"), list) else [],
            )
            if created:
                v35_ins += 1
            all_rv_ids.append(rvid)
    stats["v29_v35_inserted"] = v35_ins
    stats["v29_v35_unsupported"] = v35_unsup
    session.flush()

    # Record active release v36.0.0
    rel = session.execute(
        select(km.KnowledgeRelease).where(km.KnowledgeRelease.release_code == "v36.0.0")
    ).scalar_one_or_none()
    if rel is None:
        all_rv_ids_db = list(session.execute(select(km.RuleVersion.id)).scalars().all())
        rel = km.KnowledgeRelease(
            release_code="v36.0.0",
            description="Initial V36 PostgreSQL Knowledge Bank migration release",
            is_active=True,
            manifest_sha256=_sha256_obj(stats),
            rule_count=len(all_rv_ids_db),
        )
        session.add(rel)
        session.flush()
        session.execute(
            pg_insert(km.ReleaseMember)
            .values([{"release_id": rel.id, "rule_version_id": rvid} for rvid in all_rv_ids_db])
            .on_conflict_do_nothing()
        )
    stats["release_rule_count"] = rel.rule_count
    return stats


def _import_hindi_dict(session: Session) -> int:
    try:
        import parashar.knowledge.hindi_jyotish_dict as hjd
    except Exception:
        return 0
    rows: list[dict[str, Any]] = []
    for attr in dir(hjd):
        if not attr.isupper() or attr.startswith("_"):
            continue
        val = getattr(hjd, attr)
        if isinstance(val, dict):
            for k, v in val.items():
                if isinstance(k, (str, int)) and isinstance(v, str):
                    rows.append({
                        "namespace": attr[:64],
                        "term_key": str(k)[:128],
                        "lang_code": "hi",
                        "term_value": v,
                        "extra": {},
                    })
    if rows:
        session.execute(
            pg_insert(rm.DictionaryEntry)
            .values(rows)
            .on_conflict_do_nothing(index_elements=["namespace", "term_key", "lang_code"])
        )
    return len(rows)


def run_migration() -> dict[str, Any]:
    t0 = time.perf_counter()
    inv = build_inventory()
    cfg = load_persistence_config()
    engine = create_db_engine(cfg.url_for("migrator"), pool_size=4)
    try:
        with create_session_factory(engine)() as session:
            session.execute(text("SET LOCAL ROLE pc_knowledge_owner;"))
            run = gm.ImportRun(
                run_uid=f"v36-mig-{uuid.uuid4().hex[:12]}",
                step_name="run_full_migration",
                status="RUNNING",
                meta={"git_sha": _git_sha()},
            )
            session.add(run)
            session.flush()

            ref_counts = import_reference(session)
            session.execute(text("SET LOCAL ROLE pc_knowledge_owner;"))
            book_ids = _ensure_books(session)
            doc_stats = _import_documents_and_pages(session, inv, book_ids)
            sa_stats = _import_sanskrit_corpus(session, book_ids)
            passage_ins = _import_dasha_passages(session, book_ids)
            rule_stats = _import_all_rules(session)
            dict_ins = _import_hindi_dict(session)

            elapsed = round(time.perf_counter() - t0, 2)
            summary = {
                "reference": ref_counts,
                "documents_pages": doc_stats,
                "sanskrit_corpus": sa_stats,
                "dasha_passages_inserted": passage_ins,
                "rules": rule_stats,
                "hindi_dict_entries": dict_ins,
                "elapsed_seconds": elapsed,
            }
            run.status = "COMPLETED"
            run.inserted_count = (
                sa_stats["inserted"]
                + passage_ins
                + rule_stats["compiled_kb_inserted"]
                + rule_stats["bphs_waves_inserted"]
                + rule_stats["dasha_clauses_inserted"]
                + rule_stats["classical_133_inserted"]
                + rule_stats["v29_v35_inserted"]
            )
            run.unchanged_count = sa_stats["unchanged"]
            run.duration_seconds = elapsed
            run.meta = summary

            session.execute(
                pg_insert(gm.MigrationManifest).values(
                    manifest_uid=f"manifest-{uuid.uuid4().hex[:12]}",
                    git_sha=_git_sha(),
                    summary=summary,
                )
            )
            session.commit()
            return summary
    finally:
        engine.dispose()


if __name__ == "__main__":
    print(json.dumps(run_migration(), indent=2, ensure_ascii=False))
