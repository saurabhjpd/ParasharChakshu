# Requirements Specification: Bilingual (en/hi) North Indian Kundali and Exact-Forecast Web App

Version 0.1 draft, 2026-12-03. No application code is in scope of this document.

**Legend.** Status: CONFIRMED = stated in the brief; ASSUMED = proposed default needing sign-off; OPEN = undecided (see section 4). Priority: MUST / SHOULD / MAY. Verification: test / inspection / analysis. Nothing beyond the brief is CONFIRMED.

## 0. Assumed Context (brief placeholders were blank)

| Item | Value | Status |
|---|---|---|
| Language/runtime | Python 3.12+ | CONFIRMED |
| Web/DB/cache | FastAPI, PostgreSQL 16+, Redis-compatible cache (optional) | ASSUMED |
| Audience/scale | B2C web first, B2B API phase 2; 10k DAU, 2 rps sustained, 20 rps peak | ASSUMED |
| Deployment | Cloud, India region, hosted SaaS (not distributed to third parties) | ASSUMED |
| Confirmed decisions | en/hi bilingual; North Indian diamond chart; artifact list in section 1.3; Vimshottari to 3 levels minimum; strict rule grounding; no application code | CONFIRMED |
| Known unknowns | Listed in sections 4 and 6 | OPEN |

## 1. Scope and Conventions

### 1.1 Scope

**In scope (MVP):** chart computation for one birth record; time/timezone resolution; time-uncertainty handling; D1, Chandra, D9, Bhava Chalit, Avakhada, Panchang, Vimshottari (3 levels), Gochara and exact transit-event scanning; rule-grounded textual interpretation from a curated Knowledge Bank; en/hi UI; SVG, PDF and JSON output. [CONFIRMED for the artifact list; ASSUMED for the rest]

**Out of scope (MVP):** birth-time rectification, Muhurta, Kundali matching (Ashtakoot scoring), KP and Jaimini systems, remedies, medical/legal/death-timing statements, mobile native apps, languages beyond en/hi. [ASSUMED]

### 1.2 Personas

| ID | Persona | Need |
|---|---|---|
| P1 | Consumer | Chart and dasha in own language, plain-language results |
| P2 | Practising astrologer | Exact timestamps, configurable ayanamsa/node/Bhava, printable chart |
| P3 | Knowledge curator | Author, review and version rules with provenance |
| P4 | API integrator (phase 2) | Stable JSON contract, reproducibility manifest |
| P5 | Hindi reviewer | Verify hi templates and glossary |

### 1.3 Phasing and Artifact Matrix

| Artifact | MVP | Later |
|---|---|---|
| Lagna/D1, Chandra Kundali, Navamsa D9, Bhava Chalit, Avakhada Chakra, Panchang | MVP | |
| Vimshottari Maha/Antar/Pratyantar | MVP | Sookshma, Prana (P2) |
| Gochara (as-of positions, from Lagna and Moon), event scan, Sade Sati/Dhaiya, double transit | MVP | |
| Vargas | D1, D9 only | D10, D7, D2, D3, D12 (P2); remaining Shodashavarga D4, D16, D20, D24, D27, D30, D40, D45, D60 (P3) |
| Ashtakavarga (BAV/SAV, transit scoring) | none | P2 |
| Yogas | Pancha Mahapurusha (Ruchaka, Bhadra, Hamsa, Malavya, Shasha), Gajakesari, Budhaditya, Kemadruma, Mangal Dosha (as computed fact) | Raja/Dhana/Neecha-Bhanga and others (P2+) |
| Accounts, saved charts, share links | none (stateless) | P2 |
| Other dasha systems, KP, rectification, Muhurta, matching | none | P3 |

### 1.4 North Indian Chart Rules (CR)

- **CR-1** Houses are fixed in position; the sign (Rashi) in each house rotates with the Lagna. House 1 = Lagna cell at top-centre.
- **CR-2** Houses 2 to 12 proceed counter-clockwise from House 1. H4 is left, H7 bottom, H10 right.
- **CR-3** Geometry in a 400x400 viewBox (outer square corners (0,0),(400,0),(400,400),(0,400); diamond vertices at side midpoints; diagonals corner-to-corner meeting at (200,200)):

| House | Vertices |
|---|---|
| H1 | (100,100),(200,0),(300,100),(200,200) |
| H2 | (0,0),(200,0),(100,100) |
| H3 | (0,0),(100,100),(0,200) |
| H4 | (0,200),(100,100),(200,200),(100,300) |
| H5 | (0,200),(100,300),(0,400) |
| H6 | (0,400),(100,300),(200,400) |
| H7 | (100,300),(200,200),(300,300),(200,400) |
| H8 | (200,400),(300,300),(400,400) |
| H9 | (400,400),(300,300),(400,200) |
| H10 | (300,100),(400,200),(300,300),(200,200) |
| H11 | (400,200),(300,100),(400,0) |
| H12 | (400,0),(300,100),(200,0) |

- **CR-4** Rashi number (1=Mesha to 12=Meena) is printed in each cell at the cell vertex nearest (200,200), offset 8 percent toward the cell centroid. Planet labels are stacked at the cell centroid.
- **CR-5** Planet abbreviations: en Su Mo Ma Me Ju Ve Sa Ra Ke; hi सू चं मं बु गु शु श रा के. Lagna label: en Asc, hi ल.
- **CR-6** Markers (each with a text equivalent for accessibility): retrograde R / व (वक्री); combust C / अ (अस्त); exalted up-arrow / उच्च; debilitated down-arrow / नीच; Vargottama boxed label / वर्गोत्तम.
- **CR-7** Default sign-level dignity table (Parashari): exalted/debilitated Sun Aries/Libra, Moon Taurus/Scorpio, Mars Capricorn/Cancer, Mercury Virgo/Pisces, Jupiter Cancer/Capricorn, Venus Pisces/Virgo, Saturn Libra/Aries. Rahu/Ketu dignity is not marked by default [OPEN, D-17].

### 1.5 Glossary (canonical en / hi; stored as a versioned data file, not hard-coded)

**Planets:** Surya सूर्य · Chandra चन्द्र · Mangal मंगल · Budha बुध · Guru गुरु · Shukra शुक्र · Shani शनि · Rahu राहु · Ketu केतु.

**Signs:** Mesha मेष · Vrishabha वृषभ · Mithuna मिथुन · Karka कर्क · Simha सिंह · Kanya कन्या · Tula तुला · Vrischika वृश्चिक · Dhanu धनु · Makara मकर · Kumbha कुम्भ · Meena मीन.

**Nakshatras (27; each 13°20', 4 padas of 3°20'):** Ashwini अश्विनी · Bharani भरणी · Krittika कृत्तिका · Rohini रोहिणी · Mrigashira मृगशिरा · Ardra आर्द्रा · Punarvasu पुनर्वसु · Pushya पुष्य · Ashlesha आश्लेषा · Magha मघा · Purva Phalguni पूर्वा फाल्गुनी · Uttara Phalguni उत्तरा फाल्गुनी · Hasta हस्त · Chitra चित्रा · Swati स्वाति · Vishakha विशाखा · Anuradha अनुराधा · Jyeshtha ज्येष्ठा · Mula मूल · Purva Ashadha पूर्वाषाढ़ा · Uttara Ashadha उत्तराषाढ़ा · Shravana श्रवण · Dhanishta धनिष्ठा · Shatabhisha शतभिषा · Purva Bhadrapada पूर्वभाद्रपद · Uttara Bhadrapada उत्तरभाद्रपद · Revati रेवती. Pada: en Pada 1-4, hi चरण 1-4.

**Dasha (Vimshottari, years):** Ketu केतु 7 · Shukra शुक्र 20 · Surya सूर्य 6 · Chandra चन्द्र 10 · Mangal मंगल 7 · Rahu राहु 18 · Guru गुरु 16 · Shani शनि 19 · Budha बुध 17 (total 120). Levels: Mahadasha महादशा, Antardasha अन्तर्दशा, Pratyantardasha प्रत्यन्तर्दशा.

**Tithi:** Pratipada प्रतिपदा · Dwitiya द्वितीया · Tritiya तृतीया · Chaturthi चतुर्थी · Panchami पंचमी · Shashthi षष्ठी · Saptami सप्तमी · Ashtami अष्टमी · Navami नवमी · Dashami दशमी · Ekadashi एकादशी · Dwadashi द्वादशी · Trayodashi त्रयोदशी · Chaturdashi चतुर्दशी · Purnima पूर्णिमा / Amavasya अमावस्या. Paksha: Shukla शुक्ल, Krishna कृष्ण.

**Yoga (27):** Vishkambha विष्कम्भ · Priti प्रीति · Ayushman आयुष्मान · Saubhagya सौभाग्य · Shobhana शोभन · Atiganda अतिगण्ड · Sukarma सुकर्मा · Dhriti धृति · Shula शूल · Ganda गण्ड · Vriddhi वृद्धि · Dhruva ध्रुव · Vyaghata व्याघात · Harshana हर्षण · Vajra वज्र · Siddhi सिद्धि · Vyatipata व्यतीपात · Variyana वरीयान · Parigha परिघ · Shiva शिव · Siddha सिद्ध · Sadhya साध्य · Shubha शुभ · Shukla शुक्ल · Brahma ब्रह्म · Indra इन्द्र · Vaidhriti वैधृति.

**Karana (11):** Bava बव · Balava बालव · Kaulava कौलव · Taitila तैतिल · Gara गर · Vanija वणिज · Vishti (Bhadra) विष्टि (भद्रा) · Shakuni शकुनि · Chatushpada चतुष्पद · Naga नाग · Kimstughna किंस्तुघ्न.

**Avakhada fields:** Varna वर्ण, Vashya वश्य, Yoni योनि, Gana गण, Nadi नाड़ी, Rashi lord, Paya पाया, Tatva तत्त्व, Yunja युञ्जा, Naam-akshar, Tithi, Karana, Yoga, Nakshatra, Sun sign.

## 2. Functional Requirements

### 2a. Input and Time (FR-1xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-101 | The system shall accept date (Gregorian, 1900-01-01 to 2100-12-31), local time HH:MM:SS, place, and time-certainty mode. | MUST | test | ASSUMED |
| FR-102 | The system shall reject non-existent calendar dates, times outside 00:00:00-23:59:59 and leap-second input, returning a field-level error code with en and hi messages. | MUST | test | ASSUMED |
| FR-103 | The system shall return up to 10 place candidates per query (name, admin hierarchy, country, latitude and longitude in WGS84 to 4 decimals; hi name where the gazetteer has one) and shall require explicit user selection. | MUST | test | ASSUMED |
| FR-104 | The system shall accept manual latitude in [-90,90] and longitude in [-180,180] and reject values outside these ranges. | MUST | test | ASSUMED |
| FR-105 | The system shall resolve an IANA zone ID from coordinates using a pinned boundary dataset and shall record dataset and tzdb versions. | MUST | test | ASSUMED |
| FR-106 | The system shall derive UTC offset, DST flag and abbreviation for the local datetime from pinned tzdb history, including LMT eras, pre-1970 India offsets and India war-time offset as encoded in tzdb. | MUST | test | ASSUMED |
| FR-107 | The system shall show a civil-time caveat notice when place and date match a curated list of regimes tzdb does not model (e.g., Bombay or Calcutta local time eras, princely-state times) and shall offer FR-110 override. | SHOULD | inspection | OPEN |
| FR-108 | The system shall reject a non-existent local time (DST gap) and present the two nearest valid instants; it shall not adjust silently. | MUST | test | ASSUMED |
| FR-109 | The system shall require the user to choose first or second occurrence for an ambiguous local time (DST overlap); there shall be no default choice. | MUST | test | ASSUMED |
| FR-110 | The system shall allow a manual UTC offset (+/-hh:mm:ss, within +/-14:00) that overrides tzdb, shall display a persistent warning, and shall record the override in the manifest. | MUST | test | ASSUMED |
| FR-111 | The system shall offer Local Mean Time as a selectable offset (longitude/15 hours) and record it as such. | SHOULD | test | ASSUMED |
| FR-112 | The system shall convert local time to UTC with rounding error not exceeding 1 ms. | MUST | test | ASSUMED |
| FR-113 | The system shall compute JD(UT) and JD(TT) = JD(UT) + deltaT/86400, each emitted with 10 decimal places. | MUST | test | ASSUMED |
| FR-114 | The system shall record the deltaT value (s), model name/version and model uncertainty (s) in every output. | MUST | inspection | ASSUMED |
| FR-115 | At \|latitude\| > 66.5 degrees the system shall compute the Ascendant, fall back from Placidus to the configured fallback Bhava system with a flag, and return 'not defined' with a reason for sunrise-dependent items when the Sun does not rise or set. | MUST | test | ASSUMED |

### 2b. Time Uncertainty (FR-2xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-201 | The system shall support modes EXACT, APPROX (window +/-w minutes) and UNKNOWN (date only). | MUST | test | CONFIRMED |
| FR-202 | In APPROX mode the system shall accept w from 1 to 720 minutes in whole minutes. | MUST | test | ASSUMED |
| FR-203 | In UNKNOWN mode the system shall use the window 00:00:00 to 23:59:59 local civil time of the birth date. | MUST | test | ASSUMED |
| FR-204 | The system shall apply the output matrix below per artifact. | MUST | test | ASSUMED |
| FR-205 | In APPROX and UNKNOWN modes the system shall find, by root-finding on the window, every instant at which any of these changes: Ascendant sign, Ascendant nakshatra and pada, D9 Ascendant sign, Moon sign, nakshatra and pada, any planet's D1 or D9 sign, any planet's house (whole-sign and Chalit), Tithi, Yoga, Karana, Dasha lord at each level. | MUST | test | ASSUMED |
| FR-206 | The system shall label each artifact STABLE (no change across window), VARIABLE (changes inside window) or SUPPRESSED. | MUST | test | ASSUMED |
| FR-207 | For each VARIABLE artifact the system shall list each alternative state with its sub-interval and its fraction of the window under a uniform-time prior. | SHOULD | test | ASSUMED |
| FR-208 | The system shall report Dasha balance at birth and all Dasha boundaries as intervals [value at window start, value at window end], relying on the Moon's monotonic increase in longitude (justified by analysis: roughly 4.95 days of shift per minute of birth-time error for a 20-year Venus balance). | MUST | analysis, test | ASSUMED |
| FR-209 | The UI shall display a text flag on every VARIABLE or SUPPRESSED item stating the mode and window. | MUST | inspection | ASSUMED |
| FR-210 | The manifest shall record mode, window bounds and the list of change instants from FR-205. | MUST | inspection | ASSUMED |

**Output matrix (FR-204)**

| Output | EXACT | APPROX | UNKNOWN |
|---|---|---|---|
| Lagna, D1 houses | Shown | Shown if STABLE; else alternatives (FR-207) | SUPPRESSED |
| Bhava Chalit | Shown | Same as Lagna | SUPPRESSED |
| D9 and higher Vargas | Shown | Same as Lagna (D9 Lagna changes about every 13 min on average) | SUPPRESSED; planets' D9 signs shown only if STABLE |
| Moon sign, nakshatra, pada | Single value | Single if STABLE, else range with boundary instants | Range over 24 h |
| Chandra Kundali, Moon-based Avakhada items | Shown | Shown if Moon sign STABLE | Shown if Moon sign STABLE, else alternatives |
| Dasha balance and boundaries | Single | Intervals (FR-208) | Intervals |
| Other planets' signs | Shown | Flag if sign changes | Flag if sign changes |
| Tithi, Yoga, Karana | Shown | Shown if STABLE, else range | Range |
| Gochara from Lagna | Shown | Same as Lagna | SUPPRESSED |
| Gochara from Moon | Shown | Same as Moon sign | Same as Moon sign |

### 2c. Ephemeris Engine and Chart Derivation (FR-3xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-301 | The system shall support ayanamsas Lahiri (Chitrapaksha), Raman, Krishnamurti, Fagan-Bradley and True Chitrapaksha, default Lahiri, and shall record ayanamsa name, library ID and value (degrees, 6 decimals) in every output. | MUST | test | ASSUMED |
| FR-302 | The system shall compute apparent geocentric tropical ecliptic longitude, latitude and daily speed for Sun to Saturn and the lunar node, then convert to sidereal longitude by subtracting the ayanamsa; the nutation convention shall be an explicit config value recorded in the manifest. | MUST | test | ASSUMED |
| FR-303 | The system shall support node type MEAN or TRUE, default MEAN, recorded in every output. | MUST | test | ASSUMED |
| FR-304 | The system shall mark a planet retrograde when its longitudinal speed is below 0 deg/day and shall never mark Sun or Moon retrograde. | MUST | test | ASSUMED |
| FR-305 | The system shall mark combustion using configurable orbs with defaults Moon 12, Mars 17, Mercury 14 (12 retrograde), Jupiter 11, Venus 10 (8 retrograde), Saturn 15 degrees from the Sun. | MUST | test | ASSUMED |
| FR-306 | The system shall mark sign-level exaltation, debilitation, own sign and Vargottama per CR-7. | MUST | test | ASSUMED |
| FR-307 | The system shall derive Ketu as Rahu + 180 degrees (mod 360) with equal speed. | MUST | test | CONFIRMED |
| FR-308 | The system shall support Bhava systems Sripati (default for Bhava Chalit), Equal and Placidus, and shall use whole-sign houses for D1 and the North Indian chart. | MUST | test | ASSUMED |
| FR-309 | The system shall output sidereal longitude as float64 degrees with 6 decimals and as DMS to 1 arcsecond, plus sign index 1-12, degree-in-sign, nakshatra index 1-27, pada 1-4. | MUST | test | ASSUMED |
| FR-310 | The system shall assign sign, nakshatra and pada on unrounded values with half-open intervals [start, end); display rounding shall truncate, never round up across a boundary. | MUST | test | ASSUMED |
| FR-311 | The system shall refuse to start if the configured ephemeris data files are absent and shall not fall back silently to a lower-precision ephemeris. | MUST | test | ASSUMED |
| FR-312 | The system shall use geocentric positions by default; topocentric Moon shall be an optional setting. | SHOULD | test | ASSUMED |
| FR-351 | The system shall build the D1 chart with the Lagna sign as house 1 and planets placed by whole-sign house. | MUST | test | CONFIRMED |
| FR-352 | The system shall build the Chandra Kundali with the Moon's sign as house 1. | MUST | test | CONFIRMED |
| FR-353 | The system shall compute Navamsa sign by dividing each sign into 9 parts of 3°20', starting from Aries for fire signs, Capricorn for earth, Libra for air, Cancer for water. | MUST | test | CONFIRMED |
| FR-354 | The system shall build the Bhava Chalit chart from the configured Bhava system and list each planet whose Chalit house differs from its whole-sign house. | MUST | test | CONFIRMED |
| FR-355 | The system shall compute the Avakhada Chakra fields listed in section 1.5 from the Moon sign and nakshatra using a versioned lookup table. | MUST | test | CONFIRMED |
| FR-356 | The system shall compute Panchang for the birth instant: Vara, Tithi, Nakshatra, Yoga, Karana, Paksha. | MUST | test | CONFIRMED |
| FR-357 | The system shall compute start and end instants (UTC and local, to 1 s) of the running Tithi, Nakshatra, Yoga and Karana. | MUST | test | ASSUMED |
| FR-358 | The system shall compute sunrise and sunset at the birth place (upper limb, standard refraction 34 arcminutes, sea level) and begin Vara at local sunrise. | MUST | test | ASSUMED |
| FR-359 | The system shall evaluate the MVP Yoga set in section 1.3 and emit each as a fact with its defining conditions satisfied. | SHOULD | test | ASSUMED |

### 2d. Dasha Engine (FR-4xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-401 | The system shall compute Vimshottari with order Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury and years 7, 20, 6, 10, 7, 18, 16, 19, 17 (total 120), starting from the lord of the Moon's nakshatra. | MUST | test | CONFIRMED |
| FR-402 | The system shall compute balance at birth as (1 - elapsed fraction of the Moon's nakshatra) x lord years, using unrounded Moon longitude. | MUST | test | CONFIRMED |
| FR-403 | The system shall list Mahadasha, Antardasha and Pratyantardasha periods, where each sub-period length = parent length x sub-lord years / 120 and the sequence starts with the parent lord. | MUST | test | CONFIRMED |
| FR-404 | The system shall support year-length conventions 365.25, 365.2425 and 360 days, default 365.25, recorded in every output. | MUST | test | ASSUMED |
| FR-405 | The system shall compute period lengths and boundaries in exact rational arithmetic and convert to instants only at output. | MUST | test | ASSUMED |
| FR-406 | The system shall output every boundary as an ISO-8601 UTC instant with 1-second resolution and shall guarantee that sub-period lengths sum to the parent length within 1 ms. | MUST | test | ASSUMED |
| FR-407 | The system shall display durations as decimal years (4 decimals) and days, with no calendar-month arithmetic, and shall display dates by truncating the instant to the displayed unit in the place's civil time so that the end of one period and the start of the next show the same label. | MUST | test | ASSUMED |
| FR-408 | The system shall report the running Maha/Antar/Pratyantar for a user-supplied as-of instant (default: now UTC). | MUST | test | ASSUMED |
| FR-409 | A Moon longitude exactly on a nakshatra boundary shall belong to the later nakshatra (half-open interval, FR-310). | MUST | test | ASSUMED |
| FR-410 | The system shall support Sookshma and Prana levels. | MAY | test | ASSUMED |

### 2e. Forecast Engine (FR-5xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-501 | The system shall compute transit positions of the nine grahas for an as-of instant (default now UTC) with sign, degree, retrograde flag. | MUST | test | CONFIRMED |
| FR-502 | The system shall compute Gochara house from Lagna as (transit sign - natal Lagna sign) mod 12 + 1. | MUST | test | CONFIRMED |
| FR-503 | The system shall compute Gochara house from natal Moon sign by the same formula. | MUST | test | CONFIRMED |
| FR-504 | The system shall emit every sidereal sign ingress of each graha in the window, including retrograde re-entries. | MUST | test | CONFIRMED |
| FR-505 | The system shall emit retrograde-station and direct-station instants (speed = 0) for Mercury to Saturn. | MUST | test | CONFIRMED |
| FR-506 | The system shall emit every instant a transit graha reaches the longitude of a natal planet, the natal Lagna, or a user-specified degree, including all three crossings in a retrograde loop. | MUST | test | CONFIRMED |
| FR-507 | The system shall emit start and end of sign-based graha-drishti aspects (all grahas 7th; Mars 4th, 8th; Jupiter 5th, 9th; Saturn 3rd, 10th) of transit grahas on natal planet signs. | SHOULD | test | ASSUMED |
| FR-508 | The system shall emit every return of Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn and the lunar node to its natal sidereal longitude. | MUST | test | CONFIRMED |
| FR-509 | The system shall emit start and end of Sade Sati (Saturn 12th, 1st, 2nd from natal Moon sign) with phase, and of Dhaiya (4th, 8th). | MUST | test | ASSUMED |
| FR-510 | The system shall emit intervals during which both Jupiter and Saturn influence a given house, from Lagna and from Moon, per the selected school profile, computed as the intersection of the two event timelines. | MUST | test | OPEN |
| FR-511 | The scanner shall bracket roots with step <= (smallest feature width) / (2 x maximum absolute speed): Moon step <= 1 hour; other grahas <= 6 hours with refinement where absolute speed < 0.01 deg/day; roots shall be polished to <= 0.01 s. | MUST | test | CONFIRMED |
| FR-512 | The scanner shall emit no duplicate and miss no event relative to a 1-minute brute-force reference on test windows. | MUST | test | ASSUMED |
| FR-513 | Each event shall carry: event ID, type, bodies, target, UTC instant (ISO-8601, 1 s), local instant with offset, house from Lagna and Moon, retrograde flag, uncertainty_s, fingerprint. | MUST | inspection | CONFIRMED |
| FR-514 | uncertainty_s shall be the root-sum-square of solver tolerance, ephemeris error bound (NFR-104) and deltaT uncertainty (FR-114); in APPROX/UNKNOWN mode, natal-referenced events shall also carry an interval due to birth-time uncertainty. | MUST | test | ASSUMED |
| FR-515 | The fingerprint shall be SHA-256 over the canonical serialization of input, config and component versions. | MUST | test | CONFIRMED |
| FR-516 | The default scan window shall be 1 year from the as-of instant; windows up to 2 years run synchronously, up to 10 years as an asynchronous job; the window shall lie within 1900-2100. | MUST | test | ASSUMED |
| FR-517 | The Forecast Engine shall emit facts only and shall produce no interpretive text. | MUST | inspection | CONFIRMED |

### 2f. Knowledge Bank (FR-6xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-601 | Rules shall be stored in YAML or JSON validated by JSON Schema 2020-12; each release shall be immutable, semver-numbered and hashed. | MUST | test | CONFIRMED |
| FR-602 | Fact keys shall come from a registry of canonical dotted lowercase keys (e.g., planet.ju.sign, planet.ju.house.whole, panchang.tithi.index, dasha.maha.lord) with type, unit and range; rules may reference only registered keys. | MUST | test | CONFIRMED |
| FR-603 | Rule conditions shall be declarative and side-effect-free (AND, OR, NOT, comparison, set membership) with no embedded code. | MUST | inspection | ASSUMED |
| FR-604 | Each rule shall have parallel en and hi templates with named variable slots bound to fact keys; CI shall reject a missing hi template, a missing slot or an unreferenced slot. | MUST | test | CONFIRMED |
| FR-605 | Each rule shall carry provenance: source text, chapter/verse, edition, school, curator, review date, rule version and confidence tier A (explicit, unambiguous classical statement), B (classical, interpretive reading) or C (commentarial or derived). | MUST | test | CONFIRMED |
| FR-606 | Rules sharing a conflict_group shall be resolved by the configured school precedence list, then by confidence tier; if still unresolved the system shall show both with provenance or suppress both. | MUST | test | CONFIRMED |
| FR-607 | Every emitted statement shall carry a rule ID and the fact keys and values that triggered it; the system shall emit no statement lacking either. | MUST | test | CONFIRMED |
| FR-608 | When no rule applies or a required fact is VARIABLE or SUPPRESSED, the system shall emit status INSUFFICIENT_DATA with a reason code (NO_RULE, TIME_UNCERTAIN). | MUST | test | CONFIRMED |
| FR-609 | The system shall return, per response, an ordered audit trail of evaluated rules with fired/not-fired status and fact values. | MUST | test | CONFIRMED |
| FR-610 | Templates shall use tendency language and carry a class tag (TENDENCY or DIRECTIONAL); absolute or guaranteed wording and numeric probabilities shall not appear in MVP templates. | MUST | inspection, test | CONFIRMED |
| FR-611 | The Knowledge Bank shall contain no medical diagnosis or treatment, legal or financial advice, death, lifespan or pregnancy-outcome statements; a CI linter shall block denylist terms and the policy shall be visible in the UI. | MUST | test, inspection | CONFIRMED |
| FR-612 | Rule IDs shall be immutable and never reused; every release shall require review by a curator and a second reviewer. | MUST | inspection | ASSUMED |

### 2g. UI and Output (FR-7xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-701 | The chart component shall render SVG using exactly the CR-3 geometry. | MUST | test | CONFIRMED |
| FR-702 | Each cell shall show Rashi number and planet labels per CR-4 and CR-5. | MUST | test | CONFIRMED |
| FR-703 | Markers shall follow CR-6, shall not rely on colour alone, and shall have an on-page legend. | MUST | inspection | CONFIRMED |
| FR-704 | The same component shall render D1, Chandra, D9, Bhava Chalit and as-of Gochara charts. | MUST | test | ASSUMED |
| FR-705 | The chart shall expose role=img with title and description, an equivalent data table, and keyboard-focusable cells with accessible names. | MUST | test | ASSUMED |
| FR-706 | Print stylesheet shall produce A4 and Letter portrait with chart width >= 120 mm and monochrome-legible markers. | MUST | inspection | ASSUMED |
| FR-707 | The system shall export PDF server-side with embedded fonts, correct complex-script shaping, config summary and the short manifest hash in the footer. | MUST | test | CONFIRMED |
| FR-708 | Devanagari text shall use Noto Sans Devanagari (screen) and Noto Serif Devanagari (print), subsetted and embedded, shaped via HarfBuzz, with line height >= 1.5; conjuncts and nukta forms shall render correctly. | MUST | test | CONFIRMED |
| FR-709 | Numerals shall be Western digits 0-9 by default in both languages with a user toggle to Devanagari digits (display only); JSON shall always use Western digits. | MUST | test | ASSUMED |
| FR-710 | Switching language shall re-render from cached facts and templates without calling any compute endpoint. | MUST | test | CONFIRMED |
| FR-711 | The system shall export JSON with versioned schema containing manifest, facts, events and rule IDs. | MUST | test | CONFIRMED |
| FR-712 | URLs and analytics events shall contain no birth data. | MUST | test | ASSUMED |
| FR-713 | The UI shall be usable from 320 px to 1920 px width, with collapsible Dasha levels and times shown with UTC offset. | SHOULD | test | ASSUMED |

### 2h. Accounts and Storage (FR-8xx)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| FR-801 | In MVP the system shall hold birth data only in request-scoped memory and shall not persist it. | MUST | test | ASSUMED |
| FR-802 | Phase 2: the system shall authenticate users via OIDC or email OTP. | MAY | test | OPEN |
| FR-803 | Phase 2: saved charts shall be field-level encrypted. | MAY | test | OPEN |
| FR-804 | Phase 2: account deletion shall purge saved data per NFR-407. | MAY | test | OPEN |
| FR-805 | Phase 2: the system shall store a consent record (timestamp, notice version, purpose) per DPDP. | MAY | inspection | OPEN |

## 3. Non-Functional Requirements

### 3.1 Accuracy

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| NFR-101 | Apparent geocentric tropical longitudes of Sun, Moon, Mercury to Saturn for 1900-2100 shall be within 0.1 arcsec of the JPL DE441-based reference. Justification: the Moon moves about 0.55 arcsec/s, so 0.1 arcsec equals about 0.2 s, far below birth-time precision. | MUST | test | ASSUMED |
| NFR-102 | Mean node shall be within 0.01 arcsec and true node within 0.1 arcsec of the reference. | MUST | test | ASSUMED |
| NFR-103 | Ayanamsa value shall be within 0.001 arcsec of the library reference for the same ID. | MUST | test | ASSUMED |
| NFR-104 | Event-time error vs independent oracle (= longitude error / speed) shall not exceed: Moon ingress, Tithi, Nakshatra, Yoga, Karana transitions 2 s; Sun, Mercury, Venus, Mars 10 s; Jupiter 60 s; Saturn and nodes 120 s; stations 10 min (speed is near zero there). | MUST | test | ASSUMED |
| NFR-105 | Reported uncertainty_s shall be at least the deltaT model uncertainty for the event year (an error in deltaT shifts UT event times by the same number of seconds). | MUST | analysis | ASSUMED |

### 3.2 Determinism

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| NFR-201 | Identical input, config and component versions shall yield byte-identical canonical JSON (sorted keys, fixed decimals, UTF-8, LF) on the pinned container image. | MUST | test | CONFIRMED |
| NFR-202 | Across x86_64 and arm64 builds, longitudes shall agree within 1e-9 degrees (bit-identity is not claimed across architectures). | SHOULD | test | ASSUMED |
| NFR-203 | The build shall pin ephemeris files (SHA-256), ephemeris library, tzdata, boundary dataset, Knowledge Bank, glossary and Python lockfile hashes. | MUST | inspection | CONFIRMED |
| NFR-204 | Every response shall carry a reproducibility manifest: input echo, resolved offset and source, deltaT, ayanamsa, node type, Bhava system, year length, nutation convention, mode and window, all pinned versions, fingerprint. | MUST | inspection | CONFIRMED |
| NFR-205 | Output shall not depend on wall clock (except the explicit default as-of, echoed in the manifest), RNG, locale or thread order; ephemeris library global state shall be touched only in single-request worker processes. | MUST | test | ASSUMED |

### 3.3 Performance (reference: 2 vCPU, 4 GB, warm cache, excluding geocoding)

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| NFR-301 | Full chart (D1, D9, Chalit, Chandra, Avakhada, Panchang) shall complete in p50 <= 100 ms and p95 <= 250 ms. | MUST | test | ASSUMED |
| NFR-302 | Three-level Dasha table shall complete in p50 <= 30 ms and p95 <= 80 ms. | MUST | test | ASSUMED |
| NFR-303 | A 1-year all-graha forecast scan shall complete in p50 <= 1.5 s and p95 <= 4 s. | MUST | test | ASSUMED |
| NFR-304 | CPU budget shall not exceed 0.25 vCPU-s per chart request and 3 vCPU-s per 1-year scan. | SHOULD | test | ASSUMED |
| NFR-305 | Cache key shall be SHA-256 of canonical input, config and manifest versions; entries are immutable and invalidated only by key change on any version bump; TTL 24 h. | MUST | inspection | ASSUMED |
| NFR-306 | Language toggle shall complete in p95 <= 100 ms with zero compute API calls. | MUST | test | ASSUMED |

### 3.4 Security and Privacy

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| NFR-401 | The system shall treat birth date, time and place as personal data under DPDP Act 2023 and shall obtain granular, withdrawable consent after a notice in en or hi before processing. | MUST | inspection | ASSUMED |
| NFR-402 | Where a user enters data about a child (under 18), the system shall obtain the consent required by DPDP; the mechanism is OPEN (see R-02). | MUST | inspection | OPEN |
| NFR-403 | The system shall collect only fields needed to compute (no name required; name only if the user opts for Naam-akshar). | MUST | inspection | ASSUMED |
| NFR-404 | All transport shall use TLS 1.2 or higher (1.3 preferred) with HSTS. | MUST | test | ASSUMED |
| NFR-405 | Stored personal data (Phase 2) shall be encrypted with AES-256-GCM using KMS-managed envelope keys rotated at most every 12 months. | MUST | inspection | ASSUMED |
| NFR-406 | Logs, traces and metrics shall contain no birth data, place or IP in clear form; request IDs shall be random. | MUST | test | ASSUMED |
| NFR-407 | Saved data shall be deleted within 30 days of user request (backups within 35 days) and after 24 months of inactivity. | SHOULD | test | ASSUMED |
| NFR-408 | The system shall support access/export, correction, erasure and grievance contact for data principals. | MUST | inspection | ASSUMED |
| NFR-409 | Every tenant row shall carry tenant_id enforced by PostgreSQL row-level security, and cache keys shall be namespaced per tenant. | MUST | test | ASSUMED |
| NFR-410 | If EU users are served, the system shall document lawful basis and transfer mechanism under GDPR. | SHOULD | inspection | OPEN |
| NFR-411 | Personal data shall be stored and processed in India regions. | SHOULD | inspection | OPEN |
| NFR-412 | The geocoder shall receive the place query text only, never other birth data. | MUST | test | ASSUMED |
| NFR-413 | The API shall rate-limit to 60 requests/min/IP (configurable) and meet OWASP ASVS level 2. | SHOULD | test | ASSUMED |

DPDP Rules, 2025 commencement dates shall be verified against the current official notification before sign-off [OPEN].

### 3.5 Licensing (NFR-501: every dependency shall be recorded in the matrix below and an SBOM shall be generated per release) [MUST, inspection, ASSUMED]

| Component | License | Effect on this product | Decision |
|---|---|---|---|
| Swiss Ephemeris / pyswisseph | AGPL-3.0, or paid Swiss Ephemeris Professional License | AGPL section 13 obliges offering corresponding source of the combined work to network users; closed hosting requires the professional license | D-16 |
| Skyfield + jplephem with JPL DE440/DE441 kernels | MIT; kernel data from NASA/JPL (verify terms) | Permissive path; ayanamsa and Vedic derivations must be implemented and validated in-house | D-05 |
| FastAPI, Starlette, Pydantic, SQLAlchemy, uvicorn | MIT/BSD | None | accept |
| PostgreSQL | PostgreSQL License | None | accept |
| psycopg | LGPL-3.0 | Dynamic use acceptable for hosted service | accept |
| Redis 7.4+ | RSALv2/SSPL (8.x adds AGPLv3 option) | Restrictive for managed-service use; Valkey (BSD-3) preferred | D-23 |
| tzdata (IANA) / PyPI tzdata | Public domain / Apache-2.0 | None | accept |
| timezone-boundary-builder data (via timezonefinder, MIT) | ODbL | Attribution and share-alike on derived database | accept with attribution |
| GeoNames | CC BY 4.0 | Attribution required | D-10 |
| Nominatim / OSM | ODbL; public instance usage policy | No bulk or autocomplete use on public instance | D-10 |
| Google Places | Commercial ToS | Caching and display restrictions | D-10 |
| WeasyPrint (BSD-3), Pango (LGPL), HarfBuzz (MIT) | Permissive/LGPL | Complex-script shaping available | D-22 |
| ReportLab | BSD | No built-in complex-script shaping | D-22 |
| Noto Sans/Serif Devanagari | SIL OFL 1.1 | Embedding allowed; font not sold standalone | accept |
| OpenTelemetry, Prometheus client | Apache-2.0 | None | accept |
| Classical texts and translations | Originals public domain; translations and commentaries copyrighted | Rules shall be original paraphrase with citations; no verbatim translated passages | policy |

### 3.6 Architecture

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| NFR-601 | The code shall be organized in layers: L1 timeephem (time, tz, deltaT, ephemeris adapters); L2 astrocore (charts, Dasha, Panchang, forecast, uncertainty); L3 knowledge (rules engine); L4 api; L5 ui; plus a logic-free contracts package (schemas, fact-key registry, versions). | MUST | inspection | CONFIRMED |
| NFR-602 | Import contracts enforced in CI shall forbid upward imports, forbid knowledge from importing timeephem or astrocore, and forbid ui from importing any Python package (it consumes OpenAPI only). | MUST | test | CONFIRMED |
| NFR-603 | Module boundaries shall be defined as versioned interfaces (EphemerisPort, TimeZonePort, GeocoderPort, KnowledgePort); breaking changes require a major version. | MUST | inspection | CONFIRMED |
| NFR-604 | The API shall be published as OpenAPI 3.1 with contract tests and a schema-diff gate. | MUST | test | ASSUMED |
| NFR-605 | The ephemeris adapter shall be swappable so a second adapter can run the full acceptance suite as an oracle. | SHOULD | test | ASSUMED |
| NFR-606 | The UI shall perform no astronomical or astrological computation. | MUST | inspection | CONFIRMED |

### 3.7 Observability, i18n, Accessibility, Maintainability

| ID | Requirement | Pri | Ver | Status |
|---|---|---|---|---|
| NFR-701 | The system shall emit OpenTelemetry traces, Prometheus latency histograms per endpoint, error rate, cache hit ratio, and JSON logs with correlation ID. | MUST | inspection | ASSUMED |
| NFR-702 | The service shall target 99.5 percent monthly availability with alerts on SLO burn. | SHOULD | analysis | ASSUMED |
| NFR-703 | Every response shall include manifest ID and fingerprint; every Knowledge Bank change shall be audit-logged (who, when, version). | MUST | inspection | ASSUMED |
| NFR-801 | All user-visible strings shall be externalized (ICU MessageFormat) and CI shall enforce 100 percent en/hi parity. | MUST | test | CONFIRMED |
| NFR-802 | Pages shall set the correct lang attribute; any fallback from hi to en shall be flagged on screen. | MUST | test | ASSUMED |
| NFR-803 | The UI shall meet WCAG 2.2 AA including keyboard operation and 4.5:1 text contrast. | MUST | test | ASSUMED |
| NFR-804 | A Hindi-literate reviewer shall approve hi templates before each Knowledge Bank release. | MUST | inspection | ASSUMED |
| NFR-901 | Line coverage shall be >= 90 percent and branch coverage >= 80 percent for timeephem, astrocore Dasha and forecast modules. | MUST | test | ASSUMED |
| NFR-902 | Mutation score shall be >= 70 percent on time and Dasha modules. | SHOULD | test | ASSUMED |
| NFR-903 | Property tests (Dasha sum identity, local to UTC round trip, monotonic JD) shall run >= 1000 cases each. | MUST | test | ASSUMED |
| NFR-904 | A golden regression suite from oracle fixtures shall run on every pull request; an independent-oracle cross-check shall run weekly. | MUST | test | ASSUMED |
| NFR-905 | Strict type-checking and linting shall report zero errors; lockfiles shall carry hashes; a CycloneDX SBOM shall be produced per release; each decision in section 4 shall have an ADR. | MUST | inspection | ASSUMED |

## 4. Decision Register

| ID | Decision | Options | Default proposed | Rationale | Status | Owner | Needed by |
|---|---|---|---|---|---|---|---|
| D-01 | Ayanamsa | Lahiri, Raman, KP, Fagan-Bradley, True Chitra | Lahiri | Most used in North Indian practice and government Panchang | ASSUMED | Astro SME | M0 |
| D-02 | Node type | Mean, True | Mean | Common in Indian Panchang software; configurable | OPEN | Astro SME | M0 |
| D-03 | Bhava (Chalit) method | Sripati, Equal, Placidus, Whole sign | Sripati for Chalit; whole sign for D1 | Parashari practice; D1 houses are sign-based | ASSUMED | Astro SME | M0 |
| D-04 | Dasha year length | 365.25, 365.2425, 360 | 365.25 | Widely used Julian year; configurable | OPEN | Astro SME | M0 |
| D-05 | Ephemeris library | pyswisseph, Skyfield + JPL DE | pyswisseph with data files | Mature Vedic support (ayanamsas, nodes); Skyfield used as independent oracle | OPEN | Tech Lead | M0 |
| D-06 | deltaT model | Library default (Stephenson-Morrison-Hohenkerk 2016 + IERS), Espenak-Meeus | Library default | Current published model; uncertainty reported | ASSUMED | Tech Lead | M1 |
| D-07 | Moshier vs full ephemeris files | Built-in Moshier, SE data files, JPL kernels | Full data files; no silent fallback | Accuracy targets in NFR-101 | ASSUMED | Tech Lead | M1 |
| D-08 | Rounding rules | Round, truncate | Truncate at display; classify on unrounded values | Prevents sign-boundary display errors | ASSUMED | Tech Lead | M1 |
| D-09 | Rule school | BPHS-primary Parashari, Phaladeepika, Saravali, others | BPHS-primary with explicit precedence list | Single traceable base; conflicts per FR-606 | OPEN | Curator | M2 |
| D-10 | Geocoding provider | GeoNames offline, Nominatim self-hosted, Google, Mapbox | GeoNames offline + tz boundary lookup | No third-party exposure of queries, deterministic | OPEN | Tech Lead, DPO | M1 |
| D-11 | Nutation convention | True equinox, mean equinox | True equinox, validated against reference | Matches common Vedic software; must be recorded | OPEN | Astro SME | M1 |
| D-12 | Nakshatra count | 27, 28 (Abhijit) | 27 | Vimshottari uses 27 | ASSUMED | Astro SME | M0 |
| D-13 | Combustion orbs | Classical table, other | Table in FR-305 | Common Parashari values; configurable | ASSUMED | Astro SME | M2 |
| D-14 | Vara day boundary | Sunrise, midnight | Sunrise | Vedic convention | ASSUMED | Astro SME | M1 |
| D-15 | Numeral policy | Western, Devanagari | Western default, toggle | Readability and Panchang convention | ASSUMED | Product | M2 |
| D-16 | Ephemeris license route | AGPL source offer, professional license, JPL-only path | Decide before design freeze | Hosted network use triggers AGPL | OPEN | Legal, Product | M0 |
| D-17 | Rahu/Ketu dignity | Taurus/Scorpio, Gemini/Sagittarius, none | None marked | Schools disagree | OPEN | Astro SME | M2 |
| D-18 | Double-transit definition | Occupy only, occupy or aspect, KP style | Occupy or aspect (FR-510) | Needs school confirmation | OPEN | Astro SME | M2 |
| D-19 | Geocentric vs topocentric | Geocentric, topocentric Moon | Geocentric | Parashari practice | ASSUMED | Astro SME | M1 |
| D-20 | Accounts in MVP | None, optional | None (stateless) | Minimizes DPDP exposure | ASSUMED | Product | M0 |
| D-21 | Residency and retention | India region, global; 24 months | India, 24 months | Compliance posture | OPEN | DPO | M1 |
| D-22 | PDF engine | WeasyPrint, headless Chromium, ReportLab | WeasyPrint | Complex-script shaping | ASSUMED | Tech Lead | M2 |
| D-23 | Cache technology | Valkey, Redis, in-process | Valkey, optional | Licensing | ASSUMED | Tech Lead | M1 |
| D-24 | Civil-time caveat list | Curated regimes and eras | Curated list from tzdb notes and published sources | Needed for FR-107 | OPEN | Astro SME | M2 |

## 5. Acceptance Criteria

All ACs are Priority MUST, Verification test, Status ASSUMED unless stated. Expected values marked 'oracle fixture' shall be captured as golden files from the named oracle at milestone M1; this spec does not invent them. Oracles: JPL Horizons (DE441, apparent geocentric ecliptic), Swiss Ephemeris reference output (swetest), IANA tzdata via zdump, Rashtriya Panchang / Indian Astronomical Ephemeris (Positional Astronomy Centre), USNO/NOAA sunrise tables, Astro-Databank (Rodden AA/A only).

### 5.1 Input and Time

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-101 | FR-101, 102 | Accept: 2000-02-29, 2100-12-31 23:59:59. Reject: 1900-02-29, 2023-02-30, 1899-12-31, 2101-01-01, 24:00:00, 23:59:60 | Accept/reject as listed; en and hi error codes on rejects | exact | Python calendar rules |
| AC-103 | FR-103, 104 | Query 'Jamshedpur'; manual lat 90.0001; lon -180 | At most 10 candidates incl. one near lat 22.80, lon 86.20; 90.0001 rejected; -180 accepted | 0.05 deg | GeoNames |
| AC-105 | FR-105, 106 | Mumbai (19.0760, 72.8777), Kolkata (22.5726, 88.3639), Kathmandu (27.7172, 85.3240); Asia/Kolkata at 1943-06-01 12:00, 1960-06-01 12:00, 1900-06-01 12:00 | Zones Asia/Kolkata, Asia/Kolkata, Asia/Kathmandu; offsets per pinned tzdb (expected +06:30 war time, +05:30, and a pre-1906 non-IST offset) | 0 s | zdump on pinned tzdb |
| AC-107 | FR-107 | Bombay (18.9667, 72.8333) on 1950-06-01 and 2000-06-01 | Caveat notice on first, none on second (list content per D-24) | exact | Curated list |
| AC-108 | FR-108, 109 | America/New_York 2021-03-14 02:30:00; 2021-11-07 01:30:00 | First: NONEXISTENT with two nearest valid instants. Second: AMBIGUOUS; first occurrence 05:30:00Z, second 06:30:00Z; no default | 0 s | zdump |
| AC-110 | FR-110, 111, 112 | Override +05:30:00 on a 1943 Kolkata date; LMT at longitude 86.1844 E | Warning shown, manifest flag set; UTC = local minus offset; LMT offset = lon/15 h (5h44m44.3s) | 1 ms | Arithmetic |
| AC-113 | FR-113, 114 | 2000-01-01 12:00:00 UTC | JD(UT) = 2451545.0000000000; JD(TT) = JD(UT) + 63.83/86400 = 2451545.0007387700; deltaT, model and uncertainty recorded | deltaT 0.1 s | IERS |
| AC-115 | FR-115 | Tromso (69.6492 N, 18.9553 E), 2026-06-21 12:00 local; Placidus requested | Ascendant returned; sunrise 'not defined: no sunrise'; Placidus falls back with flag | exact | Spec rule |

### 5.2 Time Uncertainty

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-201 | FR-201, 202, 203 | w = 0, 1, 720, 721; UNKNOWN date | 0 and 721 rejected; 1 and 720 accepted; UNKNOWN window 00:00:00-23:59:59 local | exact | Spec |
| AC-204 | FR-204, 206, 209 | Fixture with Lagna sign change inside +/-30 min; fixture with none inside +/-1 min; UNKNOWN | Lagna VARIABLE with both signs and flag text; second STABLE; UNKNOWN: Lagna, Chalit, D9, Gochara-from-Lagna SUPPRESSED | change instant 2 s | 1-second brute-force sweep |
| AC-205 | FR-205, 207, 210 | Three fixtures with D9 Lagna, Moon pada and Tithi changes in window | All change instants found; alternatives' fractions sum to 1 | 1 s; 1e-9 | 1-second sweep |
| AC-208 | FR-208 | Moon speed about 13.18 deg/day, Moon at Venus-lord nakshatra, APPROX +/-10 min | Balance interval width = (Moon longitude change / 13.3333 deg) x 20 yr x 365.25 d (about 100 days) | 1 s | Closed form + Swiss Ephemeris |

### 5.3 Ephemeris and Charts

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-301 | FR-301, 303 | Each ayanamsa; node default and TRUE | Name, ID, value recorded; default Lahiri and MEAN; fingerprint changes with any switch | 0.001 arcsec | Swiss Ephemeris |
| AC-302 | FR-302; NFR-101..103 | 30 dates 1900-2100 (incl. 1900-01-01, 1947-08-15, 2000-01-01, 2026-12-03, 2100-12-31) x 10 bodies | Tropical longitudes match | 0.1 arcsec vs Horizons; 0.001 arcsec vs Swiss Ephemeris | Horizons, swetest |
| AC-304 | FR-304, 307 | Mercury, Jupiter, Saturn retrograde windows; Rahu/Ketu | R flag iff Horizons speed < 0; Sun, Moon never R; Ketu = Rahu + 180 | 1e-9 deg | Horizons |
| AC-305 | FR-305 | Mercury 13.9 and 14.1 deg from Sun (direct); 12.1 deg (retro); Venus retro 7.9 deg | Combust, not, not, combust | exact | Spec table |
| AC-306 | FR-306 | Sun in Aries; Mars 0 deg Capricorn; Moon in Scorpio; planet at 1 deg Aries (D1 and D9 Aries) | Exalted, exalted, debilitated, Vargottama | exact | CR-7 |
| AC-308 | FR-308 | Delhi (28.61 N, 77.21 E) fixture; lat 70 N Placidus | Equal and Placidus cusps match; Sripati matches closed form; D1 whole-sign; polar fallback flagged | 0.001 deg | Swiss Ephemeris |
| AC-309 | FR-309, 310 | Aries 29 deg 59'59.9"; 120.0 and 119.9999999999 deg; 40.0 and 39.9999999999 deg | Displays 29 deg 59'59" Aries; Simha and Karka; Rohini pada 1 and Krittika pada 4 | exact | Spec |
| AC-311 | FR-311, 312 | Start with ephemeris files absent; topocentric Moon on/off | Startup refusal with error code, no Moshier fallback; default geocentric; topocentric differs by up to about 1 deg | 0.001 deg | Swiss Ephemeris |
| AC-351 | FR-351, 352 | Lagna Taurus; Moon in Leo | D1 cells show Rashi 2,3,...,12,1 from H1; Chandra cells show 5,6,...,4; planet house = (sign - Lagna sign) mod 12 + 1 | exact | Spec |
| AC-353 | FR-353 | Aries 0 deg, Aries 3 deg 20', Aries 29 deg 59', Taurus 0, Gemini 0, Cancer 0, Leo 0, Sagittarius 0, Pisces 29 deg 59' | Aries, Taurus, Sagittarius, Capricorn, Libra, Cancer, Aries, Aries, Pisces | exact | Classical Navamsa rule |
| AC-354 | FR-354 | Fixture with a planet whose Chalit house differs from whole-sign house | Planet listed with both houses; cusps match | 0.001 deg | Swiss Ephemeris |
| AC-355 | FR-355 | Moon in Ashwini, Aries; five more nakshatras | Ashwini: Gana Deva, Yoni Ashwa, Nadi Adi, Varna Kshatriya, Vashya Chatushpada, Rashi lord Mangal, Tatva Agni; others per table | exact | Standard Avakhada tables + published charts |
| AC-356 | FR-356, 357, 358 | 5 dates for Delhi, Kolkata, Jamshedpur; birth at 05:00 local before sunrise | Names equal; end instants and sunrise/sunset match; Vara is the previous weekday | 60 s (oracle published to the minute) | Rashtriya Panchang, USNO |
| AC-359 | FR-359 | Synthetic charts: Mars own sign in kendra; Jupiter kendra from Moon; Sun and Mercury same sign | Ruchaka, Gajakesari, Budhaditya emitted with conditions | exact | Rule definitions |
| AC-F1 | FR-309, 351, 401 | Named historical charts, Rodden AA/A only (candidate list OPEN, verify in Astro-Databank before inclusion; at least 20) | Lagna sign, Moon nakshatra/pada equal; Dasha balance within 1 day | exact; 1 day | Astro-Databank, recorded software |

### 5.4 Dasha

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-401 | FR-401, 402, 409 | Moon at 0 deg Aries; 6 deg 40' Aries; 13 deg 20' Aries; 359 deg 59'59" | Ketu 7.000 yr; Ketu 3.500 yr; Venus 20.000 yr (boundary belongs to later nakshatra); Mercury small balance | 1e-9 yr | Closed form |
| AC-403 | FR-403, 404, 405, 406 | Venus Mahadasha at 365.25, 365.2425, 360 | Venus-Venus 3.3333 yr (1217.5 d at 365.25); Venus-Sun 1.0 yr; Antardashas sum to 20 yr; Pratyantars of each Antardasha sum to it; 120-yr cycle = 120 x length | 1 ms | Exact rational |
| AC-407 | FR-407, 408 | 1000 generated charts; as-of equal to a boundary instant | End label of period k equals start label of k+1; as-of at boundary returns the later period; durations in decimal years and days | exact | Property test |
| AC-410 | FR-410 | Sookshma/Prana levels (Phase 2) | Sums equal parent | 1 ms | Exact rational |

### 5.5 Forecast

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-501 | FR-501, 502, 503 | As-of 2026-12-03T00:00:00Z; natal Lagna Leo with Saturn in Pisces; natal Moon Aries with Jupiter in Gemini | Positions match; houses 8 and 3 | 0.1 arcsec | Horizons |
| AC-504 | FR-504, 508 | All 2026 Sun ingresses; Moon ingresses over 30 days; Jupiter and Saturn ingresses 2025-2026; returns of Jupiter and Saturn | All events found; instants within NFR-104 | per NFR-104 | Horizons plus ayanamsa |
| AC-505 | FR-505 | Jupiter, Saturn and Mercury stations in 2026 | All found | 10 min | Horizons (speed = 0) |
| AC-506 | FR-506, 507 | Natal point inside a retrograde loop; aspect ranges | Exactly 3 crossings; aspects start and end at sign ingresses | per NFR-104 | Brute-force 1-min sweep |
| AC-509 | FR-509 | Natal Moon Meena; Saturn in Kumbha, Meena, Mesha; Dhaiya signs | Sade Sati phases 1, 2, 3; Dhaiya at 4th and 8th; interval ends equal Saturn ingress instants | 120 s | Ingress events |
| AC-510 | FR-510 | Synthetic timelines: Jupiter in house 7 [t1,t2], Saturn aspects 7 [t3,t4]; disjoint case | Intersection [max(t1,t3), min(t2,t4)]; empty when disjoint | 0 s | Set arithmetic |
| AC-511 | FR-511, 512, 516 | 10 random 1-year windows plus station windows; 30-day Moon window; windows of 2, 3 and 10 years | 0 missed and 0 duplicate vs 1-min brute force; 3-year runs async; 11-year rejected | 0 events | Brute-force sweep |
| AC-513 | FR-513, 514, 515, 517 | 100 events; vary each config field | Schema valid; fingerprint recomputes and changes with any config change; uncertainty_s >= deltaT uncertainty; no text field in forecast output | exact | Schema validator |

### 5.6 Knowledge Bank

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-601 | FR-601, 602, 603 | Rules with unknown key; embedded code string; valid rule | First two rejected in CI; valid accepted; release hash stable | exact | JSON Schema |
| AC-604 | FR-604, 605 | Remove hi template; remove provenance field; mismatched slot | CI fails each | exact | CI |
| AC-606 | FR-606, 612 | Two rules in one conflict_group: tier A vs B; equal tiers; reused rule ID | A wins; equal tiers show both or suppress; reuse rejected | exact | Spec |
| AC-607 | FR-607, 608, 609 | 1000 random charts x all rules; chart with no matching rule; APPROX with VARIABLE Lagna | 100 percent of statements carry rule ID and fact refs; deleting a rule removes its statement; INSUFFICIENT_DATA NO_RULE; TIME_UNCERTAIN; audit trail lists all evaluated rules | exact | Differential test |
| AC-610 | FR-610, 611 | Lint whole corpus | 0 absolute-wording hits; 0 denylist hits (list OPEN, R-03); policy visible in UI | 0 | Linter |

### 5.7 UI, Output, Accounts

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-701 | FR-701, 702, 704 | Render D1, Chandra, D9, Chalit, Gochara | SVG polygons equal the CR-3 vertices; Rashi labels at CR-4 anchors | 0 (vertices); 1 unit (labels) | CR-3 |
| AC-703 | FR-703, 705 | axe-core; keyboard tab; grayscale render | Legend and text equivalents present; data table present; tab order H1 to H12; 0 critical/serious violations | 0 | axe-core |
| AC-706 | FR-706, 707 | PDF in A4 and Letter; fixtures for conjuncts and nukta forms | Correct page size, chart >= 120 mm; all fonts embedded; footer has 8-char manifest hash; glyphs match reference images | 0.1 percent pixel diff | pdffonts, visual reference |
| AC-708 | FR-708, 709 | '2026' with digit toggle | Default 2026; toggled Devanagari digits; JSON unchanged | exact | Spec |
| AC-710 | FR-710, 711, 712, 713 | Playwright language toggle; JSON export; URL scan; 320 px viewport | 0 compute calls; JSON validates; no birth data in URLs or analytics; no horizontal scroll | p95 100 ms | Playwright |
| AC-801 | FR-801..805 | Canary birth strings through MVP flow; Phase 2 gate tests | 0 canary hits in DB, disk, logs; Phase 2: encrypted saves, deletion within 30 days, consent record fields present | 0 | Scan |

### 5.8 Non-Functional

| ID | Covers | Test input | Expected | Tolerance | Oracle |
|---|---|---|---|---|---|
| AC-901 | NFR-201..205 | 1000 runs x 8 processes; rebuild image from lockfile; change one pinned version | Same SHA-256 everywhere; manifest changes on version change | bit-identical | SHA-256 |
| AC-902 | NFR-301..306 | k6 at 20 rps for 10 min on 2 vCPU/4 GB | Latency and CPU per NFR-301..304 | per NFR | k6 |
| AC-903 | NFR-401..413 | Canary scan of logs, traces, metrics; testssl; cross-tenant RLS read; 61st request in 1 min | 0 PII hits; TLS below 1.2 disabled; 0 rows; HTTP 429 | 0 | Scanners |
| AC-904 | NFR-501 | CycloneDX SBOM and license scan | 0 unapproved licenses; D-16 recorded before release | 0 | Scanner |
| AC-905 | NFR-601..606 | import-linter; seeded forbidden import; OpenAPI diff | Passes; seeded violation fails; breaking change blocked | 0 | CI |
| AC-906 | NFR-701..703, 801..804 | Parity check; Lighthouse; axe | 100 percent en/hi parity; accessibility >= 95; 0 critical/serious; traces carry manifest ID | exact | CI |
| AC-907 | NFR-901..905 | Coverage and mutation reports | Targets met | per NFR | CI |

## Traceability (FR to NFR to AC)

| FR | NFR | AC |
|---|---|---|
| FR-101, 102 | NFR-801, 904 | AC-101 |
| FR-103, 104 | NFR-412, 904 | AC-103 |
| FR-105, 106 | NFR-203 | AC-105 |
| FR-107 | NFR-904 | AC-107 |
| FR-108, 109 | NFR-904 | AC-108 |
| FR-110, 111, 112 | NFR-204 | AC-110 |
| FR-113, 114 | NFR-101, 105 | AC-113 |
| FR-115 | NFR-904 | AC-115 |
| FR-201, 202, 203 | NFR-904 | AC-201 |
| FR-204, 206, 209 | NFR-802 | AC-204 |
| FR-205, 207, 210 | NFR-204 | AC-205 |
| FR-208 | NFR-105 | AC-208 |
| FR-301, 303 | NFR-103, 204 | AC-301 |
| FR-302 | NFR-101, 102 | AC-302 |
| FR-304, 307 | NFR-102 | AC-304 |
| FR-305, 306 | NFR-904 | AC-305, AC-306 |
| FR-308 | NFR-101 | AC-308 |
| FR-309, 310 | NFR-904 | AC-309, AC-F1 |
| FR-311, 312 | NFR-203 | AC-311 |
| FR-351, 352 | NFR-904 | AC-351, AC-F1 |
| FR-353 | NFR-904 | AC-353 |
| FR-354 | NFR-101 | AC-354 |
| FR-355 | NFR-904 | AC-355 |
| FR-356, 357, 358 | NFR-104 | AC-356 |
| FR-359 | NFR-904 | AC-359 |
| FR-401, 402, 409 | NFR-903 | AC-401, AC-F1 |
| FR-403, 404, 405, 406 | NFR-205, 903 | AC-403 |
| FR-407, 408 | NFR-903 | AC-407 |
| FR-410 | NFR-903 | AC-410 |
| FR-501, 502, 503 | NFR-101 | AC-501 |
| FR-504, 508 | NFR-104 | AC-504 |
| FR-505 | NFR-104 | AC-505 |
| FR-506, 507 | NFR-104 | AC-506 |
| FR-509 | NFR-104 | AC-509 |
| FR-510 | NFR-904 | AC-510 |
| FR-511, 512, 516 | NFR-303, 304 | AC-511, AC-902 |
| FR-513, 514, 515, 517 | NFR-105, 201, 204 | AC-513 |
| FR-601, 602, 603 | NFR-203, 703 | AC-601 |
| FR-604, 605 | NFR-801, 804 | AC-604 |
| FR-606, 612 | NFR-703 | AC-606 |
| FR-607, 608, 609 | NFR-703 | AC-607 |
| FR-610, 611 | NFR-804 | AC-610 |
| FR-701, 702, 704 | NFR-606, 803 | AC-701 |
| FR-703, 705 | NFR-803 | AC-703 |
| FR-706, 707 | NFR-801 | AC-706 |
| FR-708, 709 | NFR-801 | AC-708 |
| FR-710, 711, 712, 713 | NFR-306, 406, 803 | AC-710 |
| FR-801 to 805 | NFR-401..409 | AC-801, AC-903 |

## 6. Risks and Open Questions

| Rank | ID | Risk | Impact | Resolution path |
|---|---|---|---|---|
| 1 | R-01 | Swiss Ephemeris AGPL vs hosted closed-source model | High | Decide D-16 at M0: open-source under AGPL, buy professional license, or JPL/Skyfield path; keep EphemerisPort so the swap costs one adapter |
| 2 | R-02 | DPDP consent for children's and third-party birth data; Rules commencement dates unverified | High | Legal opinion before M1; stateless MVP; attestation-based consent flow; verify current notification |
| 3 | R-03 | School disagreement and content liability (predictions, denylist incomplete) | High | One base school with precedence list; provenance on every rule; legal review of denylist and disclaimers; Astro SME sign-off on each release |
| 4 | R-04 | Historical civil-time errors not modelled by tzdb (princely states, Bombay/Calcutta time) | High | Curated caveat list (D-24), manual override, LMT option, Rodden-rated fixtures |
| 5 | R-05 | Users with unreliable birth time get misleading output | High | Uncertainty modes, suppression, VARIABLE labels, INSUFFICIENT_DATA |
| 6 | R-06 | Oracles disagree (DE431 vs DE441, ayanamsa constants) | Medium | Pin oracle versions; record known deltas; tolerances in NFR-101..104 sized above them |
| 7 | R-07 | deltaT extrapolation uncertainty for future dates | Medium | Report uncertainty; range limited to 2100; NFR-105 |
| 8 | R-08 | Hindi template quality and Devanagari shaping in PDF | Medium | Reviewer gate (NFR-804); visual regression AC-706 |
| 9 | R-09 | Missed or duplicate roots near stations | Medium | FR-511 refinement; AC-511 brute-force comparison |
| 10 | R-10 | Nondeterminism from library global state | Medium | Single-request worker processes; pinned image; AC-901 |
| 11 | R-11 | Curator capacity limits Knowledge Bank coverage | Medium | Start with tier-A rules; report coverage per artifact; INSUFFICIENT_DATA is valid |
| 12 | R-12 | Place ambiguity or wrong coordinates | Low | Offline gazetteer, explicit selection, manual coordinates |
| 13 | R-13 | Forecast scan cost at scale | Low | Async above 2 years; cache; NFR-303/304 |

**Open questions (owner):** Q1 licensing route (Legal, Product); Q2 rule school and precedence (Astro SME); Q3 node default (Astro SME); Q4 Dasha year length (Astro SME); Q5 Rodden-rated fixture list (Astro SME); Q6 civil-time caveat list (Astro SME); Q7 real traffic and growth (Product); Q8 accounts timing (Product); Q9 data residency and EU users (DPO); Q10 denylist and disclaimer wording (Legal).

## Self-check

- Every FR appears in the traceability table with at least one AC; FR-410 and FR-802 to 805 are Phase 2 and are tested at the phase gate.
- Items marked CONFIRMED are those derived from the brief's explicit module requirements; every default value, threshold and tolerance is ASSUMED or OPEN until signed off.
- Expected numeric values from oracles are not invented here; they are captured as golden fixtures at M1. Named historical charts are a candidate list only, to be verified in Astro-Databank.
- Known limits: the 1900-2100 range, geocentric default and 27-nakshatra Vimshottari are proposals pending D-12, D-19 and R-01.

## 7. Milestone M3: Predictive Jyotish Expansion (`FR-901..FR-925`)

| ID | Requirement | Priority | Verification | Status |
|---|---|---|---|---|
| FR-901 | Support Shodashvarga divisional charts D2 (Hora), D3 (Drekkana), D4 (Chaturthamsa), D7 (Saptamsa), D10 (Dasamsa), D12 (Dwadasamsa), D24 (Chaturvimshamsa), and D60 (Shashtiamsa). | MUST | test | CONFIRMED |
| FR-902 | Compute Panchadha Maitri (5-fold compound friendship) combining Naisargika (natural) and Tatkalika (temporary) planetary positions. | MUST | test | CONFIRMED |
| FR-903 | Classify Lagna-specific functional nature (Yogakaraka, Functional Benefic, Functional Malefic, Maraka, Badhaka) for all 12 Ascendants. | MUST | test | CONFIRMED |
| FR-904 | Compute Baladi and Jagradadi planetary Avasthas. | SHOULD | test | CONFIRMED |
| FR-905 | Compute Bhinna Ashtakavarga (7 planets + Lagna) and Sarvashtakavarga (SAV, 337 total bindus across 12 signs). | MUST | test | CONFIRMED |
| FR-906 | Compute Shadbala summary (Sthana, Dig, Kala, Cheshta, Naisargika, Drik Bala) and Ishta/Kashta Phala. | SHOULD | test | CONFIRMED |
| FR-907 | Detect classical Yogas: Pancha Mahapurusha (Ruchaka, Bhadra, Hamsa, Malavya, Shasha), Raja Yoga, Dhana Yoga, Gajakesari, Budhaditya, Viparita Raja Yoga, Neecha Bhanga, Parivartana Yoga. | MUST | test | CONFIRMED |
| FR-908 | Detect Doshas and cautions: Manglik (Kuja) Dosha with cancellation checks, Kaal Sarpa Yoga, and Graha Yuddha (planetary war within 1 degree). | MUST | test | CONFIRMED |
| FR-909 | Support 4th-level Sookshma Dasha and 36-year Yogini Dasha alongside Vimshottari. | MUST | test | CONFIRMED |
| FR-910 | Compute Gochara Vedha (obstruction), Tara Bala, and Chandrabala for transit evaluation. | MUST | test | CONFIRMED |
| FR-911 | Compute Jaimini Chara Karakas (AK, AmK, BK, MK, PK, GK, DK), Karakamsa, Arudha Lagna (AL), and Upapada Lagna (UL). | SHOULD | test | CONFIRMED |
| FR-912 | Compute Vikram Samvat, Shaka Samvat, Lunar Masa (Amanta/Purnimanta), and daily Muhurta windows (Rahukaal, Abhijit Muhurta). | MUST | test | CONFIRMED |
| FR-913 | Expand BPHS-primary Knowledge Bank with Bhava-lordship, functional benefic/malefic, Yoga, and Ashtakavarga-weighted rules. | MUST | test | CONFIRMED |

## 8. Milestone M4: Master Jyotish-Darshana & Advanced Predictive Engine (`FR-1001..FR-1018`)

| ID | Requirement | Priority | Verification | Status |
|---|---|---|---|---|
| FR-1001 | Compute Jaimini Chara Dasha (sign-based Rashi Dasha with 12-sign cycle and Kendra/Trikona/Sthir/Chara progression). | MUST | test | CONFIRMED |
| FR-1002 | Compute Ashtottari Dasha (108-year cycle across 27 nakshatras) and Kalachakra Dasha (Dehi/Jeeva & Gati jumps). | SHOULD | test | CONFIRMED |
| FR-1003 | Compute Jaimini Rashi Drishti (sign aspects), Argala, and Virodhargala (intervention & obstruction). | MUST | test | CONFIRMED |
| FR-1004 | Compute Jaimini Special Lagnas: Hora Lagna (HL), Ghatika Lagna (GL), and Varnada Lagna (VL). | SHOULD | test | CONFIRMED |
| FR-1005 | Compute Ashtakavarga Trikona Shodhana, Ekadhipatya Shodhana, and Sodhya Pinda (Rashi Pinda + Graha Pinda). | MUST | test | CONFIRMED |
| FR-1006 | Compute Kakshya transit timing (8 × 3°45' subdivisions per sign ruled by SA..AS) for exact day-level transit activation. | MUST | test | CONFIRMED |
| FR-1007 | Compute Tajika Varshaphal (Annual Solar Return): exact Varsha Pravesh instant, Muntha, Varshesh, Mudda Dasha, and Tajika Yogas (Ithasala, Easrafa). | MUST | test | CONFIRMED |
| FR-1008 | Compute Upagrahas / Aprakasha Grahas: Gulika, Mandi, Yamaghantaka, Kala, Mrityu, and Ardhaprahara. | MUST | test | CONFIRMED |
| FR-1009 | Detect Sukshma Ganita sensitive degrees: Gandanta, Pushkara Navamsa, Pushkara Bhaga, Mrityu Bhaga, 64th Navamsa, 22nd Drekkana (Khara), and Bhrigu Bindu. | MUST | test | CONFIRMED |
| FR-1010 | Compute Yogi, Avayogi, and Sahayogi planets/points from Sun + Moon longitude sum. | SHOULD | test | CONFIRMED |
| FR-1011 | Compute full daily Muhurta table: Choghadiya (day/night), Planetary Hora, Panchaka, Bhadra Nivas, and Disha Shoola. | MUST | test | CONFIRMED |
| FR-1012 | Compute Ashta-Koota Matchmaking (36 Gunas: Varna, Vashya, Tara, Yoni, Graha Maitri, Gana, Bhakoot, Nadi) with classical Nadi/Bhakoot Parihara (cancellations) and Manglik comparison. | MUST | test | CONFIRMED |
| FR-1013 | Compute Prashna (Horary) indicators: Trisphuta, Chatusphuta, Panchasphuta, and Prashna Arudha. | SHOULD | test | CONFIRMED |
| FR-1014 | Compute Ishta Devata (12th from Karakamsa) and Palana Devata (6th from Amatyakaraka) spiritual alignment indicators. | SHOULD | test | CONFIRMED |
| FR-1015 | Provide a Karma-Weighting Synthesis (Dridha / Dridha-Adridha / Adridha) combining Shadbala, Ashtakavarga, Dasha, and Gochara into ranked confidence statements. | MUST | test | CONFIRMED |
| FR-1016 | Compute Sarvatobhadra Chakra (9x9 SBC grid) with Nakshatra, Vara, Tithi, Swara, and Akshara Vedha for transit impact. | SHOULD | test | CONFIRMED |
| FR-1017 | Provide full 27-Nakshatra metadata (Devata, Graha lord, Gana, Yoni, Nadi, Tatva, Direction) and Navatara Chakra mapping. | MUST | test | CONFIRMED |
| FR-1018 | Support South Indian 10-Porutham (Dashakoota: Dina, Gana, Mahendra, Stree-Deergha, Yoni, Rashi, Rashyadhipati, Vashya, Rajju, Vedha) alongside Ashta-Koota. | SHOULD | test | CONFIRMED |
| FR-1019 | Provide Birth-Time Rectification (BTR) candidate scoring inside an uncertainty window using dated life events and Dasha/Varga alignments. | SHOULD | test | CONFIRMED |
| FR-1020 | Evaluate Balarishta and Arishta-Bhanga (protective cancellation) indicators with strict R-03 non-deterministic safety framing (never predicting lifespan/death). | MUST | test | CONFIRMED |
| FR-1021 | Model Rahu/Ketu (Chhayagraha) dispositor-inheritance and sign/nakshatra lordship effects in Yoga and reading evaluation. | MUST | test | CONFIRMED |
| FR-1022 | Compute annual Vrat & Festival Panchang dates (Ekadashi Smarta/Vaishnava, Pradosh, Sankashti, Purnima, Amavasya, Sankranti) for any location. | SHOULD | test | CONFIRMED |
| FR-1023 | Provide a Samskara Muhurta scanner (Namakarana, Annaprashana, Vivaha, Griha Pravesha) checking Tara/Chandrabala and Guru/Shukra Moudhya (combustion). | SHOULD | test | CONFIRMED |
| FR-1024 | Provide scripture-grounded, non-commercial spiritual discipline guidance (Mantra, Daan, Vrat, Seva) linked to Ishta Devata and functional benefics. | SHOULD | test | CONFIRMED |
| FR-1025 | Support multi-chart Dasha & Sade Sati overlay (family/partner synastry) without persisting PII. | SHOULD | test | CONFIRMED |
| FR-1026 | Extend the bilingual Hindi/English PDF Patrika to optionally include D10, Ashtakavarga SAV, Yogas, Jaimini, and Varshaphal pages. | MUST | test | CONFIRMED |
