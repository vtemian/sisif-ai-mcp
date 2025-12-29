.PHONY: install test lint format clean dev

# Install dependencies
install:
	pip install -e .

# Install development dependencies
install-dev:
	pip install -e ".[dev]"

# Run tests
test:
	pytest

# Run tests with coverage
test-coverage:
	pytest --cov=sisif_mcp_server --cov-report=html --cov-report=term

# Run linting
lint:
	mypy sisif_mcp_server/
	black --check sisif_mcp_server/ tests/

# Format code
format:
	black sisif_mcp_server/ tests/

# Clean build artifacts
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Development setup
dev: install-dev
	@echo "Development environment ready!"
	@echo "Set your API key: export SISIF_API_KEY=your-key-here"

# Run the MCP server
run:
	sisif-mcp-server

# Build package
build:
	python -m build

# Help
help:
	@echo "Available targets:"
	@echo "  install      - Install the package"
	@echo "  install-dev  - Install with development dependencies"
	@echo "  test         - Run tests"
	@echo "  test-coverage- Run tests with coverage report"
	@echo "  lint         - Run linting (mypy + black check)"
	@echo "  format       - Format code with black"
	@echo "  clean        - Clean build artifacts"
	@echo "  dev          - Set up development environment"
	@echo "  run          - Run the MCP server"
	@echo "  build        - Build package"
	@echo "  help         - Show this help message"