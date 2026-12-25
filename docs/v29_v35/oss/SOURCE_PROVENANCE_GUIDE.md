# Source Provenance Guide

Every rule traces to an immutable `edition_id`, 1-based `pdf_pages`, optional `printed_pages`, `source_sha256`, and `passage_id`. Dependent sources (e.g. `DASHAPHAL_DARPAN` -> `BPHS`) are declared explicitly in `source_registry.py` so repetitions are never double-counted as independent votes.
