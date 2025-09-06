.PHONY: help install dev test lint format clean run

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies using uv
	uv sync

dev: ## Install development dependencies
	uv sync --dev

test: ## Run tests
	uv run pytest

test-verbose: ## Run tests with verbose output
	uv run pytest -v

test-coverage: ## Run tests with coverage
	uv run pytest --cov=app --cov-report=html --cov-report=term

lint: ## Run linting
	uv run flake8 app/
	uv run mypy app/

format: ## Format code
	uv run black app/
	uv run isort app/

format-check: ## Check code formatting
	uv run black --check app/
	uv run isort --check-only app/

clean: ## Clean up temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov

run: ## Run the development server
	uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

run-prod: ## Run the production server
	uv run uvicorn main:app --host 0.0.0.0 --port 8000

add: ## Add a new dependency (usage: make add PACKAGE=package-name)
	uv add $(PACKAGE)

add-dev: ## Add a new dev dependency (usage: make add-dev PACKAGE=package-name)
	uv add --dev $(PACKAGE)

update: ## Update all dependencies
	uv lock --upgrade

lock: ## Generate/update lock file
	uv lock

check: ## Check for security vulnerabilities
	uv run safety check

build: ## Build the application
	uv build

install-hooks: ## Install pre-commit hooks
	uv run pre-commit install
