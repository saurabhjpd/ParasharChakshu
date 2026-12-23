# Source Verification Audit — ParasharChakshu

## 1. Verification Policy

ParasharChakshu enforces a strict separation between:
- **TIER_A / VERIFIED:** Requires exact `chapter:verse` locator + explicit SME reviewer provenance (`sme_reviewed is True`, reviewer identity, qualification, review date, reviewed version).
- **EDITION_DEPENDENT_NEEDS_VERSE_CHECK:** Classical text attribution present, but verse numbering varies by edition and lacks SME sign-off.
- **DERIVED_CLASSICAL:** Structural Parashari / Laghu-Parashari timing & dignity synthesis explicitly labelled as derived, never disguised as a verbatim Sanskrit verse.
- **GENERATED_UNCITED / NEEDS_SOURCE_VERIFICATION / LEGACY_UNVERIFIED:** Non-scoring advisory or legacy prose.

## 2. Citation Status Distribution (`compiled_kb_bundle.json.gz`)

| Citation Status | Count | % of 8,082 | Source Group |
|---|---:|---:|---|
| `None` (unlabelled classical/legacy/specialist/experimental) | 5,340 | 66.07% | `4,819` legacy + `513` classical + `6` specialist + `2` experimental |
| `GENERATED_UNCITED` | 1,826 | 22.59% | Connective batches 4 & 5 |
| `EDITION_DEPENDENT_NEEDS_VERSE_CHECK` | 819 | 10.13% | `bphs_waves/*.json` (Chapters 1–97) |
| `TEXT_CONFIRMED_LOCATOR_UNVERIFIED` | 53 | 0.66% | Connective batches 1–3 |
| `NEEDS_SOURCE_VERIFICATION` | 44 | 0.54% | Connective drafts (`draft=True`) |

## 3. Canonical BPHS 97-Chapter Checklist (`bphs_toc_97.json`)

- Edition anchor: `BPHS_97CH_CANONICAL_V1` (R. Santhanam / Sitaram Jha / Khemraj 97-chapter sequence).
- Chapters covered structurally across `bphs_waves/w1..w10`: **97 / 97 chapters** (`819` encoded rules).
- SME-approved Tier-A rules: **0 / 819** (awaiting Sanskrit edition verse-locking + SME sign-off).

## 4. Dasha-Phala Source Status (`dasha_phala.py`)

- Book: *Jyotish Dasha-Phal Darpan* (Pt. Radhakrishna Shrimali, Diamond Pocket Books) — `review: "UNVERIFIED"`, `complete: False`.
- Explicit book transcriptions (`RA-RA`, `RA-JU`) are tagged `source_type="BOOK_PASSAGE_UNVERIFIED"`.
- Remaining `79` MD–AD combinations implemented in Phase 2 are tagged `source_type="DERIVED_CLASSICAL"` (Parashari / Laghu-Parashari functional lordship, dignity, house placement, and Dashanath-Sambandha principles) so no verse or book quote is ever fabricated.
