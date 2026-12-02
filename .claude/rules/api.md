---
paths:
  - "src/api/**"
  - "tests/test_api*"
---
# API rules
- FastAPI with Pydantic request and response models. Endpoints: `GET /health`, `POST /predict`.
- Invalid input returns 422 with a clear message; never a 500.
- The model is loaded once at startup, not per request.
- Every endpoint has a test using `TestClient`, including one invalid-input case.
