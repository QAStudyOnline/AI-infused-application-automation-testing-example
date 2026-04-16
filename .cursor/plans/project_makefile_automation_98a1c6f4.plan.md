---
name: Project Makefile Automation
overview: Create a root-level Makefile wrapping docker-compose, pytest, and coverage commands into short `make` targets.
todos:
  - id: create-makefile
    content: Create root Makefile with all targets
    status: completed
isProject: false
---

# Project Makefile Automation

Create a single `Makefile` at the project root (`/Users/yehormaksymchuk/sources/Epam/Demo_16_04_2026_AI_Conf/Makefile`).

## Targets

| Target | Command | Description |
|--------|---------|-------------|
| `make up` | `docker-compose up --build` | Build and start all services |
| `make down` | `docker-compose down -v` | Stop services and remove volumes |
| `make restart` | `down` then `up` | Full rebuild cycle |
| `make test` | `pytest` (all 46 tests) | Run entire test suite |
| `make test-unit` | `pytest -m "not llm_eval"` with coverage | Unit + integration tests with coverage report |
| `make test-llm` | `pytest -m "llm_eval"` | DeepEval LLM-as-judge tests only |
| `make test-deps` | `pip install -r requirements-test.txt` | Install test dependencies |
| `make help` | Print available targets | Default target |

All pytest commands run from `llm-agent-service/` and include `-v` for verbose output. The `test-unit` target includes `--cov=app --cov-report=term-missing --cov-report=html:reports/coverage_html`.
