---
paths:
  - "**/*.py"
---
# Python style
- Python 3.11+, type hints on public functions, docstring only where the name is not enough.
- Formatting and lint are enforced by ruff (config in `pyproject.toml`); do not hand-format.
- No notebooks in `src/`. Exploration goes in `notebooks/`, and anything reused is moved to `src/` with a test.
- Fix random seeds in training code and log them.
- No `print` in library code; use `logging`.
