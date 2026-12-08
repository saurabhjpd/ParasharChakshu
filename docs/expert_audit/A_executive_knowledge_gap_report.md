# Deliverable A — Executive Knowledge Gap Report

**Audit Date:** 2026-12-08  
**Scope:** Independent expert & architectural audit of ParasharChakshu (`513` natal rules, `6` specialist rules, `2` experimental rules, `29` `astrocore` modules, `47` source records). **Zero production files were modified during this audit.**

---

## 1. Executive Verdict

ParasharChakshu has a **strong astronomical and computational core** (Swiss/Skyfield DE440s ephemeris, 16 Vargas, Shadbala, Ashtakavarga/Sodhya Pinda, 4 Dasha systems, Jaimini Karakas/Arudhas/Argala, P/C/A/T domain vectors, birth-time sensitivity, and a clean layered architecture).

However, **between calculation and human-astrologer judgement, there is a deep reasoning gap**. An experienced Jyotish practitioner examining ParasharChakshu would immediately notice:

1. **Isolated Rule Firing vs. Connected Bhava/Graha Synthesis:**  
   `428+` of the `513` natal rules (`83%+`) are single-condition triggers (e.g., `lord_in_house.X`, `graha_in_house.Y`, or `dasha.maha_lord in [...]`). The engine rarely evaluates **16-factor connected Bhava judgement** (Bhava + Bhavesh + Karaka + Occupants + Graha/Rashi Drishti + Kartari + Dispositor + Nakshatra-lord + Dasha + SAV + Varga together as one weighted argument).
2. **Fact-Key Contract Mismatches Discovered in Live Execution:**  
   Adversarial testing caught a live bug: `evidence.py` emits `graha.<pk>.combust.state` as `"NO"`, `"MODERATE"`, or `"DEEP"`, whereas `R-BJ-0006`, `R-BJ-0009`, and `R-HS-0004` check `== "CLEAR"` — causing those classical rules to **never fire**.
3. **Unconditional Dasha Rules:**  
   `R-BPHS-0013` (`JU/VE/ME/MO` MD = favorable) and `R-BPHS-0014` (`SU/MA/SA/RA/KE` MD = challenging) ignore Lagna-specific functional nature (e.g., treating Yogakaraka Saturn for Libra/Taurus as challenging, or 8th-lord Jupiter for Taurus as unconditionally favorable).
4. **Missing Classical Calculations & Chains:**  
   - **Planetary War (Graha Yuddha):** Not computed or penalized.
   - **Dispositor & Nakshatra-Lord Chains:** Only Rahu/Ketu have `dispositor_strength`; the 7 planets lack dispositor dignity and Nakshatra-lord chain evaluation.
   - **Lunar Paksha / Tithi Strength (Shukla vs. Krishna Paksha Moon):** Moon's digital/waxing-waning strength (`Paksha Bala` exists inside Shadbala, but is not exposed as a qualitative Moon-benefic/malefic condition!).
   - **Full Bhava Bala (Bhavadhipati + Bhava-Digbala + Bhava-Drishti):** Currently approximated in `compute_bhava_bala` without actual planetary Drishti on the Bhava Madhya.
   - **Dasha Applicability Enforcement:** `Ashtottari`, `Yogini`, and `Chara` Dashas are computed unconditionally even when classical prerequisites are unmet (only a boolean fact `dasha.ashtottari.applicable` exists).
5. **Shallow Top-N Diversity in Live Ranking:**  
   In adversarial runs across 6 distinct charts, `R-JAI-0005` and `R-SYN-0007` dominated the Top-4 slots across almost every chart, crowding out chart-specific planetary yogas and Bhava qualifications.
