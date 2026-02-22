# Progress Tracker

## Phase 1: Initial Architecture (Completed)
- [x] Read configuration and architecture out of `README.md`.
- [x] Create `requirements.txt`
- [x] Create database models (`models.py`)
- [x] Implement Data Ingestion (`ingest_data.py`)
- [x] Implement Metrics Processing (`process_metrics.py`)
- [x] Implement Visualization (`generate_quadrant.py`)

## Phase 2: Dynamical Systems Framework (Ongoing)
- [x] Analyze `README.md` for new mathematical approach.
- [x] Add `scipy` to `requirements.txt`.
- [x] Update Database Models with `region` parameter.
- [x] Update Data Ingestion to include `all-weeks-countries.tsv`.
- [x] Overhaul `process_metrics.py` (Attention Score $S_t$, Velocity $V_p$, Persistence $I_p$, Half-Life $\tau$, Region Z-Scores, Diffusion Lag).
- [x] Overhaul `generate_quadrant.py` (Z-score thresholds $P_{75}$ & $P_{25}$).

## Ongoing Bugs and Issues
- Transitioning from simple `pandas` aggregations to rigorous `scipy` exponential curve fitting.
