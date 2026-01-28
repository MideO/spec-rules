.PHONY: help install test lint format type-check clean all build docs docs-serve

# Default target
help:
	@echo "Available targets:"
	@echo "  install      - Install the package and dev dependencies"
	@echo "  test         - Run tests with pytest"
	@echo "  lint         - Run ruff linter"
	@echo "  format       - Format code with ruff"
	@echo "  type-check   - Run mypy type checker"
	@echo "  check        - Run all checks (lint, type-check, test)"
	@echo "  build        - Build wheel distribution"
	@echo "  docs         - Build HTML documentation with Sphinx"
	@echo "  docs-serve   - Build and serve documentation locally"
	@echo "  clean        - Remove build artifacts and cache files"
	@echo "  all          - Install, format, and run all checks"

# Install package and dependencies
install:
	uv sync --extra dev

# Run tests
test:
	uv run pytest

# Run linter
lint:
	uv run ruff check src tests

# Format code
format:
	uv run ruff format src tests
	uv run ruff check --fix src tests

# Run type checker
type-check:
	uv run mypy src

# Run all checks
check: lint type-check test
	@echo "All checks passed!"

# Build wheel distribution
build: clean
	uv build

# Build documentation
docs:
	uv sync --extra docs
	cd docs && uv run sphinx-build -b html . _build/html

# Build and serve documentation locally
docs-serve: docs
	@echo "Opening documentation in browser..."
	@echo "Documentation available at: file://$(PWD)/docs/_build/html/index.html"
	@command -v open >/dev/null 2>&1 && open docs/_build/html/index.html || \
	 command -v xdg-open >/dev/null 2>&1 && xdg-open docs/_build/html/index.html || \
	 echo "Please open docs/_build/html/index.html in your browser"

# Clean build artifacts
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	rm -rf docs/_build/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Run everything
all: clean install format check build
	@echo "Setup complete and all checks passed!"

