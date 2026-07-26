# =============================================================================
# ECO-LOOP PLATFORM — MAKEFILE
# =============================================================================
# Top-level developer commands for managing the full platform.
# Run `make help` to see all available targets.

.DEFAULT_GOAL := help
.PHONY: help up down logs restart infra-up infra-down \
        service-up service-down build build-all \
        test test-all lint lint-all format \
        setup clean docs-serve migrate

# ---------------------------------------------------------------------------
# Variables
# ---------------------------------------------------------------------------
COMPOSE        := docker compose
COMPOSE_FILE   := docker-compose.yml
COMPOSE_DEV    := -f docker-compose.yml -f docker-compose.override.yml
SERVICE        ?= simulation-service
PYTHON         := python3
PIP            := pip3

# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------
help: ## Show this help message
	@echo ""
	@echo "  ╔═══════════════════════════════════════╗"
	@echo "  ║   Eco-Loop Platform — Make Targets    ║"
	@echo "  ╚═══════════════════════════════════════╝"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-25s\033[0m %s\n", $$1, $$2}'
	@echo ""

# ---------------------------------------------------------------------------
# Platform Lifecycle
# ---------------------------------------------------------------------------
up: ## Start the complete platform (development mode)
	$(COMPOSE) $(COMPOSE_DEV) up -d
	@echo "✅ Platform started. API Gateway: http://localhost:8000 | Dashboard: http://localhost:3000"

down: ## Stop all services
	$(COMPOSE) $(COMPOSE_DEV) down

restart: ## Restart all services
	$(COMPOSE) $(COMPOSE_DEV) restart

logs: ## Tail logs for all services (CTRL+C to stop)
	$(COMPOSE) $(COMPOSE_DEV) logs -f

logs-service: ## Tail logs for a specific SERVICE (e.g. make logs-service SERVICE=agent-service)
	$(COMPOSE) $(COMPOSE_DEV) logs -f $(SERVICE)

# ---------------------------------------------------------------------------
# Infrastructure Only
# ---------------------------------------------------------------------------
infra-up: ## Start only infrastructure (Redis, PostgreSQL, Ollama)
	$(COMPOSE) $(COMPOSE_DEV) up -d redis postgres-sim postgres-agent postgres-analytics ollama
	@echo "✅ Infrastructure started."

infra-down: ## Stop infrastructure services
	$(COMPOSE) $(COMPOSE_DEV) stop redis postgres-sim postgres-agent postgres-analytics ollama

# ---------------------------------------------------------------------------
# Individual Services
# ---------------------------------------------------------------------------
service-up: ## Start a specific service (e.g. make service-up SERVICE=simulation-service)
	$(COMPOSE) $(COMPOSE_DEV) up -d $(SERVICE)

service-down: ## Stop a specific service
	$(COMPOSE) $(COMPOSE_DEV) stop $(SERVICE)

service-restart: ## Restart a specific service
	$(COMPOSE) $(COMPOSE_DEV) restart $(SERVICE)

# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
build: ## Build a specific service Docker image (e.g. make build SERVICE=gateway)
	$(COMPOSE) build $(SERVICE)

build-all: ## Build all service Docker images
	$(COMPOSE) build

build-no-cache: ## Build all images without cache
	$(COMPOSE) build --no-cache

# ---------------------------------------------------------------------------
# Testing
# ---------------------------------------------------------------------------
test: ## Run tests for a specific service (e.g. make test SERVICE=agent-service)
	$(COMPOSE) run --rm $(SERVICE) pytest tests/ -v --tb=short

test-all: ## Run tests across all Python services
	@echo "Running tests for all services..."
	@for svc in gateway simulation-service agent-service analytics-service; do \
		echo "\n--- Testing: $$svc ---"; \
		$(COMPOSE) run --rm $$svc pytest tests/ -v --tb=short || exit 1; \
	done
	@echo "\n✅ All tests passed."

test-coverage: ## Run tests with coverage report for a specific service
	$(COMPOSE) run --rm $(SERVICE) pytest tests/ --cov=src --cov-report=term-missing --cov-report=xml

# ---------------------------------------------------------------------------
# Code Quality
# ---------------------------------------------------------------------------
lint: ## Lint a specific service (e.g. make lint SERVICE=agent-service)
	$(COMPOSE) run --rm $(SERVICE) ruff check src/ tests/
	$(COMPOSE) run --rm $(SERVICE) mypy src/

lint-all: ## Lint all Python services
	@for svc in gateway simulation-service agent-service analytics-service; do \
		echo "\n--- Linting: $$svc ---"; \
		$(COMPOSE) run --rm $$svc ruff check src/ tests/ || exit 1; \
		$(COMPOSE) run --rm $$svc mypy src/ || exit 1; \
	done
	@echo "\n✅ All linting passed."

format: ## Auto-format a specific service
	$(COMPOSE) run --rm $(SERVICE) black src/ tests/
	$(COMPOSE) run --rm $(SERVICE) isort src/ tests/

format-all: ## Auto-format all Python services
	@for svc in gateway simulation-service agent-service analytics-service; do \
		echo "Formatting: $$svc..."; \
		$(COMPOSE) run --rm $$svc black src/ tests/; \
		$(COMPOSE) run --rm $$svc isort src/ tests/; \
	done

format-check: ## Check formatting without modifying files
	$(COMPOSE) run --rm $(SERVICE) black --check src/ tests/
	$(COMPOSE) run --rm $(SERVICE) isort --check-only src/ tests/

# ---------------------------------------------------------------------------
# Development Setup
# ---------------------------------------------------------------------------
setup: ## Set up local development environment (pre-commit hooks, shared lib)
	@echo "Installing pre-commit hooks..."
	$(PIP) install pre-commit
	pre-commit install
	@echo "Installing shared library in editable mode..."
	$(PIP) install -e shared/
	@echo "✅ Setup complete. Run 'make infra-up' to start infrastructure."

setup-venv: ## Create virtual environments for all Python services
	@for svc in gateway simulation-service agent-service analytics-service; do \
		echo "Creating venv for services/$$svc..."; \
		cd services/$$svc && $(PYTHON) -m venv .venv && cd ../..; \
	done

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
migrate: ## Run Alembic migrations for a specific service
	$(COMPOSE) run --rm $(SERVICE) alembic upgrade head

migrate-all: ## Run migrations for all data-owning services
	@for svc in simulation-service agent-service analytics-service; do \
		echo "Migrating: $$svc..."; \
		$(COMPOSE) run --rm $$svc alembic upgrade head || exit 1; \
	done

migrate-create: ## Create a new migration (e.g. make migrate-create MSG="add zone table")
	$(COMPOSE) run --rm $(SERVICE) alembic revision --autogenerate -m "$(MSG)"

# ---------------------------------------------------------------------------
# Documentation
# ---------------------------------------------------------------------------
docs-serve: ## Serve MkDocs documentation locally
	mkdocs serve --dev-addr=0.0.0.0:8080

docs-build: ## Build documentation site
	mkdocs build

# ---------------------------------------------------------------------------
# Cleanup
# ---------------------------------------------------------------------------
clean: ## Remove all Docker containers, volumes, and build artifacts
	$(COMPOSE) down -v --remove-orphans
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	find . -name ".coverage" -delete 2>/dev/null || true
	@echo "✅ Cleaned."

clean-volumes: ## WARNING: Remove all Docker volumes (destroys database data)
	$(COMPOSE) down -v
	@echo "⚠️  All volumes deleted. Database data has been erased."

ps: ## Show status of all running services
	$(COMPOSE) $(COMPOSE_DEV) ps

pull-model: ## Pull the Qwen2.5 LLM model into Ollama
	docker exec eco-loop-ollama ollama pull qwen2.5:7b

shell: ## Open a shell in a running service container (e.g. make shell SERVICE=agent-service)
	$(COMPOSE) exec $(SERVICE) /bin/bash
