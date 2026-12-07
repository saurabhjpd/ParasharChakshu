# Parashar Chakshu

Bilingual (en/hi) North Indian (Diamond) Kundali and on-demand exact-forecast engine.
The requirements live in `docs/kundali-requirements-spec.md`; work is tracked in `BACKLOG.md`.

## Layout
- `src/parashar/contracts`: data and interfaces only (glossary, chart geometry, ports)
- `src/parashar/timeephem`: time and ephemeris math (L1)
- `src/parashar/astrocore`: charts, Dasha, Gochara (L2)
- `src/parashar/knowledge`: rules engine (L3, not yet implemented)
- `src/parashar/api`: delivery layer, including the SVG renderer (L4)

Import rules are enforced by `lint-imports` (NFR-602).

## Develop
```
pip install -e ".[dev]"
ruff check src tests && ruff format --check src tests && mypy && lint-imports && pytest -q
```

## Run the API
```
pip install -e ".[api]"
uvicorn --factory parashar.api.app:create_app
```
POST `/v1/kundali` with local civil time, latitude, longitude and a zone (or manual offset / LMT).
Limits: time mode EXACT only, Lahiri only, dates 1900-2053 with the bundled DE421 kernel.

## Ephemeris kernel
Set `PARASHAR_EPHEMERIS_KERNEL=/path/to/de440s.bsp` (JPL, public domain) for production. DE440s covers about 1849-2150;
the full DE440 covers 1550-2650. The bundled DE421 (1900-2053) is for development only.
Requests outside the kernel's coverage raise `EphemerisRangeError`.

## Validation report (CLI)
```
python -m parashar.api.cli --local 1990-05-15T10:30 --lat 28.6139 --lon 77.2090 \
    --zone Asia/Kolkata --asof 2026-12-06 --name "Some Name" --rashi Dhanu
```
Prints positions, charts, Dasha, Gochara, name-syllable and rashi checks and a birth-time sensitivity scan.
Nothing is stored. Do not commit real people's birth data to this repository.

## Branching
`main` is protected by CI; work on `feat/<FR-id>-<slug>` branches and open PRs using the template.

## Licensing note
Free route (ADR D-16): Skyfield and JPL kernels only. Do not add AGPL or commercial ephemeris dependencies.
The dev kernel is DE421 (about 1900-2053); see ADR D-05 for range and accuracy limits.
