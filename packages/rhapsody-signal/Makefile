.PHONY: help install install-dev test lint format clean examples docs

help: ## Show this help message
	@echo "Rhapsody Signal - Available Commands"
	@echo "===================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install the package
	pip install -e .

install-dev: ## Install the package with development dependencies
	pip install -e .[dev]

test: ## Run tests
	python -m pytest rhapsody_signal/tests/ -v

test-cov: ## Run tests with coverage
	python -m pytest rhapsody_signal/tests/ -v --cov=rhapsody_signal --cov-report=html

lint: ## Run linting checks
	black --check .
	isort --check-only .
	flake8 .
	mypy .

format: ## Format code
	black .
	isort .

clean: ## Clean up build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

examples: ## Run example scripts
	@echo "Running examples..."
	@for example in examples/*.py; do \
		echo "Running $$example..."; \
		python $$example; \
		echo ""; \
	done

docs: ## Build documentation (if available)
	@echo "Documentation building not yet implemented"
	@echo "Run 'make help' to see available commands"

dev-setup: install-dev format lint test examples ## Complete development setup

all: clean install-dev format lint test examples ## Run all development tasks
