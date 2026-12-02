---
paths:
  - "Dockerfile"
  - "docker-compose*.yml"
  - "pipelines/**"
  - "infra/**"
  - ".github/**"
---
# MLOps and infra rules
- Docker image: slim base, pinned dependencies, non-root user, no secrets baked in.
- CI runs ruff and pytest on every push. Do not add the workflow until tests exist.
- Airflow DAGs are idempotent and keep no business logic inside the DAG file; import from `src/`.
- Terraform stays minimal (ECR, one compute target, S3, IAM). Ask before creating any paid AWS resource.
