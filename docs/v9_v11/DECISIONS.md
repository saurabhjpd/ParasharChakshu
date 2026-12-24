# V9–V11 Architectural & Source Decisions

1. **Primary source:** BPHS R. Santhanam edition (`/tmp/bphs.txt`). Exact chapter/verse locators recorded; no copyrighted verbatim bulk redistribution.
2. **Layer separation:** `parashar.knowledge` never imports `parashar.astrocore`. Dynamic values (`d9_sign`, `functional_nature`, `required_shadbala_rupas`, `LORD_01..LORD_12`) are computed in `astrocore`/`decision_intelligence` and passed in.
3. **Conservative 3-valued logic:** Missing data stays `UNKNOWN`. Unknown exceptions never silently become `MATCH`.
4. **Honest review gates:** Every reconstructed clause remains `expert_review_status: "NOT_REVIEWED"` and `scoring_eligibility: false`.
5. **Non-overlapping parallel worktrees:** Each subagent writes only to its own JSON directories and test file; the lead integrates all branches cleanly into `feature/v9-v11-bphs-predictive-intelligence`.
