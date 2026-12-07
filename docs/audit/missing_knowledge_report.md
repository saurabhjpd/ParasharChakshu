# ParasharChakshu — Phase 1 Knowledge Bank Audit & Missing Knowledge Report

**Audit Date:** 2026-12-07  
**Scope:** Complete read-only audit of `src/parashar/knowledge/` (`sources.json`, all `rules_*.json`) and `src/parashar/astrocore/` modules. **No existing rules were modified.**

---

## 1. Corpus Inventory (`knowledge_inventory.json`)

- **Total Rules:** `462` across `9` rule files (`rules_bhavesh.json`: 144, `rules_graha_bhava.json`: 108, `rules_yogas.json`: 72, `rules_patrika.json`: 57, `rules_timing.json`: 25, `rules_bphs.json`: 18, `rules_jaimini.json`: 16, `rules_varga.json`: 16, `rules_synthesis.json`: 6).
- **Source Registry (`sources.json`):** `26` registered source records.
- **Tier Distribution:** `A`: 172, `B`: 290 (0 Tier C).
- **Language & Policy (`R-03`):** `462/462` rules have both `en` and `hi` templates; `0` prohibited deterministic/medical/mortality phrases detected.
- **Duplicate IDs / Text:** `0` duplicate `id` values, `0` identical English templates. (`23` pairs share identical `condition` signatures across parallel/layered rule files.)
- **Conflict Groups:** `134` distinct `conflict_group` values.

---

## 2. Provenance & Source Audit (`source_audit.json`, `provenance_issues.json`)

| Issue Type | Count | Impact & Root Cause |
|---|---:|---|
| `MISSING_SOURCE_ID_FOREIGN_KEY` | **462** | None of the 462 rules reference `source_id` from `sources.json`; `sources.json` and `rules_*.json` are unlinked. |
| `MISSING_VERSE_NUMBER` | **420** | 420 rules cite only chapter/topic (e.g. `Ch. 24`, `Ch. 4, Rashi Gunas`) without exact verse/shloka numbers. |
| `SOURCE_REFERENCE_CONFLATION` | **20** | `pdf.py:729` formats `"{source_text} ({reference})"`. 20 rules store `"BPHS"` or `"Brihat Parashara Hora Shastra"` in `source_text` while `reference` names another work (e.g. `R-PAT-0004`/`0005`: `Saravali Ch. 10`; `R-PAT-0027`/`0028`: `Phaladeepika Ch. 13`; `R-TIM-0016..0025`: `Laghu Parashari Ch. 4; BPHS Ch. 52`; `R-VAR-0003`/`0007`), producing `BPHS (Saravali Ch. 10)` in the PDF appendix. |
| `IMPRECISE_REFERENCE_NO_CHAPTER_OR_VERSE` | **9** | `R-PAT-0047`, `0050–0053`, `R-SYN-0002..0004`, `0006` lack chapter/verse numbers (e.g. `Avakhada Tradition`). |

---

## 3. Topic Coverage & Critical Gaps (`topic_coverage_matrix.json`)

- **Strong / Complete:** Bhavesh-in-Bhava (`144` rules), Graha-in-Bhava (`108` rules), core Yogas (`72` rules), basic Laghu Parashari timing (`25` rules), initial Jaimini (`16` rules) & Varga (`16` rules).
- **Missing (`0` KB rules, even where `astrocore` computes values):**
  - **Bhava Bala** (no calculation or rules)
  - **Planetary Avasthas** (`Baladi`, `Jagradadi`, `Deeptadi` — no calculation or rules)
  - **Nakshatra & Pada depth** (only 6 rules; 27 Nakshatras × 4 Padas & Nakshatra-lord chains missing)
  - **Upagrahas & Gulika/Mandi** (computed in `sukshma.py`, `0` KB rules)
  - **Dasha applicability conditions** (Ashtottari/Yogini/Kalachakra/Chara prerequisites not enforced)
  - **Specialist traditions** (`Prasna Marga`, `Muhurta Chintamani`, `Tajika Neelakanthi`, `Brihat Samhita` — `0` KB rules)
  - **Experimental traditions** (`KP Astrology`, `Nadi Jyotish` — `NOT_SUPPORTED`)

---

## 4. Recommended Next Step (Before Adding New Rules)

1. **Fix Provenance First (`KB3-P1-PROVENANCE`):** Separate `source_text` and `reference` in the 20 conflated rules (e.g., `R-PAT-0004/0005` -> `Saravali`, `R-PAT-0027/0028` -> `Phaladeepika`), add `source_id` foreign keys and `interpretation_class` (`DIRECT_CLASSICAL`, `COMMENTARIAL`, `CROSS_TEXT_SYNTHESIS`, `TRADITIONAL_PRACTICE`, `MODERN_COMPUTATIONAL`).
2. **Integrate the 4 Primary Natal Authorities (`KB3-P2`):** `Brihat Jataka`, `Jataka Parijata`, `Sarvartha Chintamani`, `Hora Sara` — adding only non-duplicate interpretations, exceptions, and qualifications.
3. **Deepen Missing Subjects & Human-Astrologer Judgement (`KB3-P3`, `KB3-P4`).**
