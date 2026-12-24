# Shared Classical Knowledge Schema — V9, V10, V11

All V9–V11 JSON files under `src/parashar/knowledge/classical/` follow this exact top-level schema so the shared loader and evaluator handle them uniformly without editing `dasha_clause_evaluator.py` inside parallel branches:

```json
{
  "meta": {
    "domain_group": "BHAVAS | HOUSE_LORDS | YOGAS | CANCELLATIONS | ASPECTS | STRENGTH | RELATIONSHIPS",
    "module": "bhava_01",
    "source": {
      "book": "Brihat Parashara Hora Shastra",
      "edition": "BPHS_SANTHANAM_S3_PDF",
      "url": "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf",
      "chapter": 12,
      "verse_start": 1,
      "verse_end": 16
    }
  },
  "clauses": [
    {
      "clause_id": "V9-BHAVA-01-C01",
      "parent_passage": "BPHS-012-BHAVA-01",
      "source": {
        "book": "Brihat Parashara Hora Shastra",
        "edition": "BPHS_SANTHANAM_S3_PDF",
        "chapter": 12,
        "verse_start": 1,
        "verse_end": 2
      },
      "category": "BHAVA | HOUSE_LORD | YOGA | CANCELLATION | ASPECT | STRENGTH | AVASTHA | RELATIONSHIP",
      "period": { "md": null, "ad": null, "pd": null },
      "scope": "NATAL",
      "subject_house": 1,
      "subject_planet": null,
      "reference_frame": "FROM_LAGNA",
      "unconditional": false,
      "conditions": { "...nested ALL/ANY/NOT/leaf using existing dasha_clause_evaluator operators..." },
      "exceptions": [],
      "cancellations": [],
      "outcomes": [
        {
          "outcome_id": "V9-BHAVA-01-C01-O1",
          "clause_id": "V9-BHAVA-01-C01",
          "domain": "health",
          "event": "physical_vitality",
          "event_keys": [],
          "direction": "SUPPORT",
          "en": "...",
          "hi": "...",
          "expert_review_status": "NOT_REVIEWED",
          "scoring_eligibility": false
        }
      ],
      "source_notes": "",
      "ambiguities": [],
      "expert_review_status": "NOT_REVIEWED",
      "scoring_eligibility": false,
      "status": "YELLOW"
    }
  ]
}
```

## Rules
- **No fabricated approvals:** Every clause and outcome keeps `expert_review_status: "NOT_REVIEWED"` and `scoring_eligibility: false`.
- **No layer violations:** Do NOT import `parashar.astrocore` from `parashar.knowledge`.
- **Non-overlapping ownership:** Each parallel subagent owns ONLY its assigned JSON folder(s) and its own `tests/test_v*.py` file. Do NOT edit `dasha_clause_evaluator.py`, `matrix.py`, `domain_judgement.py`, or `event_models.py` inside parallel branches.
- **Supported condition operators:** `all`, `any`, `not`, `except`, `unless`, `if`/`then`/`else`; leaf operators `EQ`, `NE`, `IN`, `NOT_IN`, `IS`, `BETWEEN`, `EXISTS`, `GT`, `GTE`, `LT`, `LTE`.
- **Supported attributes:** `SIGN`, `HOUSE`, `RELATIVE_HOUSE`, `HOUSE_FROM_MOON`, `HOUSE_FROM_MD`, `HOUSE_FROM_AD`, `DIGNITY`, `COMBUST`, `RETROGRADE`, `STRENGTH`, `SHADBALA`, `NEECHA_BHANGA`, `SIGN_LORD`, `DISPOSITOR`, `OWNS_HOUSE`, `CONJUNCTION`, `CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA`, `ASPECTED_BY_BENEFIC`, `ASPECTED_BY_MALEFIC`, `BENEFIC_INFLUENCE`, `EXCHANGE`, `NAVAMSHA_SIGN`, `ASHTAKAVARGA`, `AVASTHA`, `NATURAL_NATURE`, `FUNCTIONAL_NATURE`.
- **House-lord predicates:** Use `"planet": "LORD_01"` .. `"LORD_12"` (the lead integration step will resolve `LORD_XX` dynamically from `lagna_sign` in the evaluator!).
- **Strict safety:** Never emit deterministic death, medical diagnoses, or guaranteed adverse outcomes.
