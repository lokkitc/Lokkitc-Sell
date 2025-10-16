# Makefile for Lokkitc Sell project

# Variables
PYTHON = python
PIP = pip
UVICORN = uvicorn
DOCKER_COMPOSE = docker-compose

# Default target
.PHONY: help
help:
	@echo "Lokkitc Sell - Virtual Goods Marketplace"
	@echo ""
	@echo "Usage:"
	@echo "  make setup              Install dependencies"
	@echo "  make dev                Start development server"
	@echo "  make test               Run tests"
	@echo "  make db-init            Initialize database"
	@echo "  make db-seed            Seed database with sample data"
	@echo "  make db-backup          Create database backup"
	@echo "  make docker-up          Start services with Docker"
	@echo "  make docker-down        Stop Docker services"
	@echo "  make docker-logs        View Docker logs"
	@echo "  make format             Format code with black and isort"
	@echo "  make lint               Lint code with flake8"
	@echo "  make mypy               Type check with mypy"
	@echo "  make clean              Clean Python cache files"
	@echo "  make help               Show this help message"

# Setup and installation
.PHONY: setup
setup:
	$(PIP) install -r requirements-dev.txt

# Development server
.PHONY: dev
dev:
	$(UVICORN) app.main:app --reload --host 0.0.0.0 --port 8000

# Testing
.PHONY: test
test:
	$(PYTHON) -m pytest tests/ -v

.PHONY: test-cov
test-cov:
	$(PYTHON) -m pytest tests/ --cov=app --cov-report=html

# Database operations
.PHONY: db-init
db-init:
	$(PYTHON) scripts/init_db.py

.PHONY: db-seed
db-seed:
	$(PYTHON) scripts/seed_data.py

.PHONY: db-backup
db-backup:
	$(PYTHON) scripts/backup_db.py backup

.PHONY: db-list-backups
db-list-backups:
	$(PYTHON) scripts/backup_db.py list

# Docker operations
.PHONY: docker-up
docker-up:
	$(DOCKER_COMPOSE) up -d

.PHONY: docker-down
docker-down:
	$(DOCKER_COMPOSE) down

.PHONY: docker-logs
docker-logs:
	$(DOCKER_COMPOSE) logs -f

.PHONY: docker-build
docker-build:
	$(DOCKER_COMPOSE) build

# Code quality
.PHONY: format
format:
	black app/ tests/ scripts/
	isort app/ tests/ scripts/

.PHONY: lint
lint:
	flake8 app/ tests/ scripts/

.PHONY: mypy
mypy:
	mypy app/ tests/ scripts/

.PHONY: check
check: lint mypy
	@echo "Code quality checks passed!"

# Cleanup
.PHONY: clean
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
	rm -rf .mypy_cache/
	rm -rf htmlcov/
	rm -rf .coverage

# All-in-one development setup
.PHONY: dev-setup
dev-setup: setup db-init db-seed

# Production deployment
.PHONY: deploy
deploy: docker-build docker-up
