# Makefile for Research and Knowledge Distillation System

.PHONY: help install test test-unit test-integration run run-api run-cli clean dist docs

# Show help message
help:
	@echo "Research and Knowledge Distillation System"
	@echo ""
	@echo "Usage:"
	@echo "  make install          Install dependencies"
	@echo "  make test             Run all tests"
	@echo "  make test-unit        Run unit tests only"
	@echo "  make test-integration Run integration tests only"
	@echo "  make run              Run the main application"
	@echo "  make run-api          Run the API server"
	@echo "  make run-cli          Run the CLI interface"
	@echo "  make clean            Clean build artifacts"
	@echo "  make dist             Build distribution packages"
	@echo "  make docs             Build documentation"

# Install dependencies
install:
	pip install -r requirements.txt

# Run all tests
test:
	python -m pytest tests/ -v

# Run unit tests
test-unit:
	python -m pytest tests/unit/ -v

# Run integration tests
test-integration:
	python -m pytest tests/integration/ -v

# Run the main application
run:
	python -m src.main

# Run the API server
run-api:
	python -m src.api.api

# Run the CLI interface
run-cli:
	python -m src.cli.cli

# Clean build artifacts
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

# Build distribution packages
dist: clean
	python setup.py sdist bdist_wheel

# Build documentation (placeholder)
docs:
	@echo "Documentation building would go here"