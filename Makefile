.PHONY: help install install-dev test lint format clean docker-build docker-run docs

help:
	@echo "SQL-Linter Development Commands"
	@echo "================================"
	@echo "install       - Install package"
	@echo "install-dev   - Install with dev dependencies"
	@echo "test          - Run tests"
	@echo "test-cov      - Run tests with coverage"
	@echo "lint          - Run linters"
	@echo "format        - Format code"
	@echo "clean         - Clean build artifacts"
	@echo "docker-build  - Build Docker image"
	@echo "docker-run    - Run Docker container"
	@echo "serve         - Start API server"

install:
	pip install -e .

install-dev:
	pip install -r requirements-dev.txt
	pip install -e .
	pre-commit install

test:
	pytest -v

test-cov:
	pytest --cov=src/sql_linter --cov-report=html --cov-report=term-missing

lint:
	ruff check src/ tests/
	black --check src/ tests/
	mypy src/

format:
	black src/ tests/
	ruff check --fix src/ tests/

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

docker-build:
	docker build -t sql-linter:latest .

docker-run:
	docker run -p 8000:8000 sql-linter:latest

docker-compose-up:
	docker-compose up -d

docker-compose-down:
	docker-compose down

serve:
	sql-linter serve --reload

build:
	python -m build

publish-test:
	python -m twine upload --repository testpypi dist/*

publish:
	python -m twine upload dist/*
