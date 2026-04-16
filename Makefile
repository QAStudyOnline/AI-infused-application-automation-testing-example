.PHONY: help up down restart test test-unit test-llm test-deps openapi docs test-e2e-openai test-e2e-local test-e2e-smoke allure-report

SERVICE_DIR := llm-agent-service

help: ## Show available targets
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'

up: ## Build and start all services
	docker-compose up --build

down: ## Stop services and remove volumes
	docker-compose down -v

restart: down up ## Full rebuild cycle (down + up)

test-deps: ## Install test dependencies
	pip install -r $(SERVICE_DIR)/requirements.txt -r $(SERVICE_DIR)/requirements-test.txt

test: ## Run entire test suite (unit + integration + llm_eval)
	cd $(SERVICE_DIR) && python -m pytest --cov=app --cov-report=term-missing --cov-report=html:reports/coverage_html -v

test-unit: ## Run unit + integration tests with coverage (no API key needed)
	cd $(SERVICE_DIR) && python -m pytest -m "not llm_eval" --cov=app --cov-report=term-missing --cov-report=html:reports/coverage_html -v

test-llm: ## Run DeepEval LLM-as-judge tests only (requires OPENAI_API_KEY)
	cd $(SERVICE_DIR) && python -m pytest -m "llm_eval" -v

openapi: ## Export OpenAPI spec to llm-agent-service/openapi.json
	cd $(SERVICE_DIR) && python export_openapi.py

docs: ## Open Swagger UI in browser (service must be running)
	open http://localhost:8001/docs || xdg-open http://localhost:8001/docs

# ── E2E Acceptance Tests (Java / Cucumber / Spring AI) ──────────────

E2E_DIR := e2e-tests

test-e2e-openai: ## Run E2E tests with OpenAI (requires OPENAI_API_KEY)
	cd $(E2E_DIR) && mvn clean test -Dspring.profiles.active=openai

test-e2e-local: ## Run E2E tests with local Lemonade LLM
	cd $(E2E_DIR) && mvn clean test -Dspring.profiles.active=local-llm

test-e2e-smoke: ## Run only @smoke E2E scenarios (OpenAI)
	cd $(E2E_DIR) && mvn clean test -Dspring.profiles.active=openai -Dcucumber.filter.tags="@smoke"

allure-report: ## Generate and open Allure HTML report
	cd $(E2E_DIR) && mvn allure:serve
