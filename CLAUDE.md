# energy-weather-pipeline

Public portfolio project of Carlos Roberto Garcia (MSc Data Science, UTAD). It starts as a data pipeline (hourly PJM electricity load plus Open-Meteo weather, S3 data lake, PostgreSQL star schema, BI dashboard) and grows into a forecasting service with MLOps, cloud deploy and an LLM assistant. It is also interview material, so the owner must be able to explain every decision.

## Working agreement
- Talk to the user in Portuguese. Code, commits, docs and README are in English.
- The user owns design decisions, evaluation questions and error analysis. Propose options with trade-offs, wait for the choice, then record it with `/decision`. Never invent ground-truth answers for eval cases.
- Plan before coding anything that touches more than 2 files. Small commits, one concern each.
- Work only inside the current phase (`Current phase` line in `docs/ROADMAP.md`). Do not start a later layer early.
- Existing code is the owner's work: extend it, do not rewrite or reorganize it without approval.

## Data and privacy (hard rules)
- Public data only: PJM hourly load and Open-Meteo weather (CC BY 4.0, keep the attribution in the README). Private files live in `data/private/` (gitignored, read-denied).
- Never commit secrets. Keys live in `.env` (see `.env.example`).

## Current state
Root has `config/`, `sql/`, `src/`, `docker-compose.yml`, `requirements.txt`, `.env.example` and a README marked work in progress (14 commits when this kit was written). The contents of those folders were not inspected. Before assuming anything exists (tests, CI, forecasting code, dashboard), check `git log --oneline`, `git status` and the files themselves.

## Commands
- Setup: `python -m venv .venv`, activate it, `pip install -r requirements.txt`
- Test: `python -m pytest -q`
- Lint and format: `ruff check .` and `ruff format .`
- Stack: `docker compose up --build`
- Done means: tests pass, ruff is clean, and the phase gate in `docs/ROADMAP.md` still holds.

## Layout
Existing: `src/` (pipeline code), `sql/` (schema and queries), `config/`.
To add, only when asked: `src/forecasting/` (Layer A), `src/api/` (FastAPI `/predict`, `/health`), `pipelines/` (Airflow DAGs, drift, Layer B), `src/assistant/` (Layer C), `eval/`, `tests/`, `infra/`, `docs/`.

## Engineering rules
- Time series: temporal split only, never random shuffles. Always compare against a seasonal-naive baseline and report MAE and RMSE. Check every feature for leakage (lags, rolling windows, future weather).
- Forecasts read from the star schema, not from raw files, so the pipeline and the model stay one system.
- Report results honestly, failures included. Limitations go in the README.
- Layer C: call the LLM SDK directly first, no framework until the owner decides. Every answer cites its source. If the documents do not contain the answer, the assistant says it does not know.

## Where things live
- Phases and gates: `docs/ROADMAP.md`. Decisions: `docs/DECISIONS.md`. Error log: `docs/ERRORS.md`. Starter prompts: `docs/PROMPTS.md`.
- Path-scoped rules: `.claude/rules/`. Skills: `/phase-gate`, `/decision`, `/eval-case`, `/log-error`. Subagent: `reviewer` (read-only, checks leakage and privacy).
