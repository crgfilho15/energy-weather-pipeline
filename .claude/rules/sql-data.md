---
paths:
  - "sql/**"
  - "src/**/*load*"
  - "src/**/*ingest*"
  - "config/**"
---
# SQL and data rules
- Star schema: facts keyed by timestamp (UTC) and dimensions. Do not rename or drop existing columns without approval; add a migration file in `sql/`.
- Store timestamps in UTC; convert only at the edge. State the timezone of the source (PJM reports Eastern prevailing time) in a comment next to the ingest code.
- Ingestion is idempotent: re-running a day must not duplicate rows (upsert or delete-and-insert by key).
- Add a data-quality check for missing hours and duplicate keys before loading.
- Respect API rate limits and cache raw responses in S3 or `data/raw/` (gitignored).
