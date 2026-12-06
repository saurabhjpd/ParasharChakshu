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

## Branching
`main` is protected by CI; work on `feat/<FR-id>-<slug>` branches and open PRs using the template.

## Licensing note
Free route (ADR D-16): Skyfield and JPL kernels only. Do not add AGPL or commercial ephemeris dependencies.
The dev kernel is DE421 (about 1900-2053); see ADR D-05 for range and accuracy limits.
