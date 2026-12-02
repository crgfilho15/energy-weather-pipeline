.PHONY: test lint fmt
test:
	python -m pytest
lint:
	ruff check .
fmt:
	ruff format .
