.PHONY: help venv install install-dev test coverage lint typecheck security format clean

help:
	@echo "Available targets:"
	@echo "  venv         - Create virtual environment"
	@echo "  install      - Install production dependencies"
	@echo "  install-dev  - Install development dependencies"
	@echo "  test         - Run tests with pytest"
	@echo "  coverage     - Run tests with coverage report"
	@echo "  lint         - Run ruff linter"
	@echo "  typecheck    - Run mypy type checker"
	@echo "  security     - Run bandit security checks"
	@echo "  format       - Format code with ruff"
	@echo "  clean        - Remove build artifacts and cache"

venv:
	python3 -m venv .venv
	@echo "Virtual environment created. Activate with: source .venv/bin/activate"

install:
	pip install --upgrade pip
	pip install -r requirements.txt

install-dev: install
	pip install -r requirements-dev.txt
	pip install -e .

test:
	pytest -v

coverage:
	pytest --cov=src --cov-report=html --cov-report=term -v
	@echo "Coverage report generated in htmlcov/index.html"

lint:
	ruff check .

typecheck:
	mypy src/ --strict

security:
	bandit -r src/ -f screen

format:
	ruff format .

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
