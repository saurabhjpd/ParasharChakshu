"""Cross-index raw records by stable ID. Equal IDs do not prove semantic equivalence."""
from collections import Counter
import gzip
import json
from pathlib import Path


def inventory(root: Path):
    rows = [["Cohort", "ID", "File", "Chapter", "Parent or source", "Same ID in compiled bundle"]]
    bundle = json.loads(gzip.decompress((root / "compiled_kb_bundle.json.gz").read_bytes()))["rules"]
    ids = {rule["id"] for rule in bundle}
    counts = Counter()

    def append(group, record, file):
        rid = record.get("clause_id") or record.get("id")
        if not rid:
            raise ValueError(file)
        source = record.get("source") or record.get("provenance") or {}
        if not isinstance(source, dict):
            source = {"source_id": str(source)}
        ch = record.get("chapter") or source.get("chapter") or ""
        parent = record.get("parent_passage") or source.get("source_id") or ""
        rows.append([group, rid, file, str(ch), parent, str(rid in ids)])
        counts[str(ch), group] += 1

    for rule in bundle:
        append("compiled", rule, "compiled_kb_bundle.json.gz")
    for cohort, pattern in (("static", "rules_*.json"), ("waves", "bphs_waves/*.json"),
                            ("legacy_dasha", "dasha_clauses.json"), ("classical", "classical/*/*.json")):
        for path in sorted(root.glob(pattern)):
            data = json.loads(path.read_text(encoding="utf-8"))
            records = data if isinstance(data, list) else data.get("rules", data.get("clauses", []))
            for rule in records:
                append(cohort, rule, str(path.relative_to(root)))
    chapters = [["Chapter", "Title", "Calculation (registry)", "Wave records", "Classical records",
                 "Legacy Dasha records", "Verse review"]]
    for entry in json.loads((root / "bphs_toc_97.json").read_text())["chapters"]:
        ch = str(entry["ch"])
        chapters.append([ch, entry["en"], entry["calc_status"],
                         *[str(counts[ch, group]) for group in ("waves", "classical", "legacy_dasha")],
                         "PENDING" if not entry["sme_reviewed"] else "CHECK REVIEW RECORD"])
    return chapters, rows
