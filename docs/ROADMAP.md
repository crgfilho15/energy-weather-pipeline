# Roadmap (condensed v2)

Current phase: 0

Owner time assumption: 8 to 10 h per week. The MSc thesis has priority; if a week is lost, cut scope, do not stack work.

## One project, three layers
- A. Forecasting service: model, FastAPI, Docker, MLflow, CI, tests.
- B. Orchestration and cloud: Airflow, AWS deploy, drift report, minimal Terraform.
- C. Assistant: tool-calling agent, RAG with cited sources, hand-written eval set, error log.

## Phase 0: audit the existing pipeline (20 to 30 Nov 2026)
Gate:
- [x] Review done: what `src/`, `sql/`, `config/` and `docker-compose.yml` do, what runs end to end, what is broken (written in README "Status")
- [x] `docker compose up` works from a clean clone, or the blocker is listed
- [x] One test and `ruff` run; layout additions from CLAUDE.md agreed
- [x] README lists the data flow (PJM and Open-Meteo to S3 to PostgreSQL to dashboard) with a diagram
- [x] Decision recorded: forecast target (PJM region and horizon, e.g. next 24 h)

## Phase 1: forecasting service (1 Dec to 8 Jan, pause 21 Dec to 4 Jan)
Gate:
- [ ] Model reads from the star schema; temporal split, seasonal-naive baseline, one real model, MAE and RMSE reported
- [ ] Leakage test in place
- [ ] `/predict` and `/health` with Pydantic, tests passing
- [ ] `docker compose up` works from a clean clone
- [ ] MLflow tracking, GitHub Actions running ruff and pytest
- [ ] README with results, limitations and a diagram

## Phase 2: orchestration and cloud (11 Jan to 31 Mar)
Gate:
- [ ] Airflow DAG: ingest, train, evaluate, with retries
- [ ] Deployed on AWS (image in ECR, run on ECS or Lambda, data in S3, least-privilege IAM)
- [ ] Drift report (Evidently) on a schedule
- [ ] Minimal Terraform for the above
- [ ] Layer C weeks 1 to 4 below, in parallel from February

## Layer C, week by week (Feb to Mar, about 3 h per week alongside Phase 2)
1. Tools and agent loop with the SDK directly: forecast query, history query.
2. RAG over project docs and data descriptions (pgvector or Chroma), answers cite chunk ids.
3. Eval set of 40 to 60 questions written by the owner, at least 20 percent unanswerable. Runner and scorer.
4. Error log, categories, fixes, README and demo. Optional: expose the tools as an MCP server.

## Phase 3: scale and domain (1 Apr to 15 May)
- PySpark only as a comparison with pandas on the same task. Fraud mini project is optional.

## Phase 4: thesis and interviews (16 May to Jun 2027)
- Thesis first. STAR stories from this project, applications.

## Cut or postponed
AWS ML Specialty exam postponed. Terraform stays minimal. No agent framework unless the owner decides otherwise.

## Fixed dates
- 30 Nov: end of Phase 0
- 9 Dec 2026, 15:00 New York time: CMU Portugal deadline (separate from this repo)
