.PHONY: help up down logs build migrate test lint fmt clean

# ─── Default ─────────────────────────────────────────────────
help:
	@echo "FinAgents – Available targets:"
	@echo "  make up          Start all services (detached)"
	@echo "  make up-ollama   Start all services including Ollama"
	@echo "  make down        Stop and remove containers"
	@echo "  make build       Rebuild all images"
	@echo "  make logs        Follow logs for all services"
	@echo "  make migrate     Run Alembic migrations on all services"
	@echo "  make test        Run tests on all services"
	@echo "  make lint        Run ruff on all services"
	@echo "  make fmt         Auto-format all services with ruff"
	@echo "  make clean       Remove containers, volumes, and networks"
	@echo "  make init-env    Copy .env.example to .env"

# ─── Docker Compose ──────────────────────────────────────────
init-env:
	@if [ ! -f .env ]; then cp .env.example .env && echo ".env created"; else echo ".env already exists"; fi

up: init-env
	docker compose up -d

up-ollama: init-env
	docker compose --profile ollama up -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

clean:
	docker compose down -v --remove-orphans

# ─── Migrations ──────────────────────────────────────────────
migrate:
	@for svc in service-auth service-transactions service-risk-engine service-llm-agents service-reporting; do \
		echo "→ Migrating $$svc..."; \
		docker compose exec $$svc alembic upgrade head; \
	done

# ─── Testing ─────────────────────────────────────────────────
test:
	@for svc in api-gateway service-auth service-transactions service-risk-engine service-llm-agents service-reporting; do \
		echo "→ Testing $$svc..."; \
		cd $$svc && python -m pytest tests/ -v --tb=short; cd ..; \
	done

# ─── Code Quality ────────────────────────────────────────────
lint:
	@for svc in api-gateway service-auth service-transactions service-risk-engine service-llm-agents service-reporting; do \
		echo "→ Linting $$svc..."; \
		cd $$svc && python -m ruff check app/ && python -m mypy app/; cd ..; \
	done

fmt:
	@for svc in api-gateway service-auth service-transactions service-risk-engine service-llm-agents service-reporting; do \
		echo "→ Formatting $$svc..."; \
		cd $$svc && python -m ruff format app/; cd ..; \
	done

# ─── Health checks ───────────────────────────────────────────
health:
	@echo "Checking all services..."
	@curl -sf http://localhost:8000/health | python3 -m json.tool || echo "api-gateway: DOWN"
	@curl -sf http://localhost:8001/health | python3 -m json.tool || echo "service-auth: DOWN"
	@curl -sf http://localhost:8002/health | python3 -m json.tool || echo "service-transactions: DOWN"
	@curl -sf http://localhost:8003/health | python3 -m json.tool || echo "service-risk-engine: DOWN"
	@curl -sf http://localhost:8004/health | python3 -m json.tool || echo "service-llm-agents: DOWN"
	@curl -sf http://localhost:8005/health | python3 -m json.tool || echo "service-reporting: DOWN"
