# `HorExPro` / `KUNDLI-PRO` (Source 2) Portable Migration Export

Copy this folder (`ParasharChakshu_Source2_Export/`) into the `ParasharChakshu` repository on `/home/ubuntu/ParasharChakshu` to run the combined Source 1 + Source 2 migration mapping.

## Included Files
- [source2_migration_matrix.json](file:///c:/Users/lenovo/Downloads/HorExProEng/ParasharChakshu_Source2_Export/source2_migration_matrix.json) — 17-item JSON migration matrix with exact columns `["source_element", "target_schema", "transformation", "priority", "effort_days", "classical_citation"]`.
- [source2_extracted_schemas_and_tables.json](file:///c:/Users/lenovo/Downloads/HorExProEng/ParasharChakshu_Source2_Export/source2_extracted_schemas_and_tables.json) — Structured conceptual schemas, enumerations, and numerical lookup tables extracted from `HorExProEng` and `KUNDLI-PRO` (no proprietary `.mdb`/`.dat` binaries, no verbatim prediction prose, no help text, and no font files):
  - **Ayanamsa**: 15 modes (`lag1.dat CNVT` `AyanName`) + `BCHAKRA.DLL` Swiss Ephemeris export names.
  - **Compatibility Matrices**: `SCGRAHA.DAT` (`7×7`), `SCRASI.DAT` (`12×12`), `SCYONI.DAT` (`14×14`) parsed numerical matrices.
  - **Varshaphala**: `CONYEAR.DAT` (`101` solar-return progression offsets), `36` Sahams + meanings, `Kundli-Def.mdb` `Varshphal` (`XBBA:`–`XJMA:`) key schema.
  - **Shadbala & Avasthas**: `31` `ShadBala` keys, `8` `Panchbala` keys, `6` Avastha schemes (`Ava3`, `Ava5`, `Ava6`, `Ava9`, `Ava10`, `Ava12`).
  - **Divisional, Jaimini, Upagraha & Panchanga Enums**: `Shodashvarga`, `Jaimini`, `JaiminiLagnas`, `SthiraKarak`, `SaptaKarak`, `AshtaKarak`, `17` `Upagrahas`, `Planets`, `Rashis`, `Nakshatras`, `Tithis`, `Yogas`, `Karanas`.
  - **Muhurtha**: `118` event rule definitions (`ID`, `Category`, `MCODE`, `MNAME`, `MaxScore`, `ELEMENTS`, `SCORE`) + `47` element weight/dosha penalty rules.
  - **Sade Sati & Geo Atlas Schemas**: `SadeSat.dat` (`BEPH`/`KEPH`/`LEPH`/`SEPH`, `1860`–`2146`) table metadata, `Kundli-Dat.mdb` (`232` countries, `96` states, `11,053` places) schema, and `Recos.dat` (`185` country GMT offsets).
  - **INI Presets & Prediction Key Taxonomy**: `1Predictions.ini` + sibling `.ini` presets, `PrintMods` (`HoroMode` `1`–`4`), and `lag1.dat` / `Kundli-Def.mdb` key structures.
