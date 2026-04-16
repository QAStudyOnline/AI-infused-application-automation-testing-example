---
name: OpenAPI Spec Integration
overview: Enrich the FastAPI OpenAPI metadata, add endpoint descriptions and error response schemas, export a static openapi.json, and add a Makefile target for spec generation.
todos:
  - id: enrich-metadata
    content: Add description, tags, and openapi_tags to FastAPI app in main.py
    status: completed
  - id: enrich-routes
    content: Add tags, summaries, descriptions, and error responses to all route decorators
    status: completed
  - id: enrich-schemas
    content: Add ErrorResponse model and json_schema_extra examples to all schemas
    status: completed
  - id: export-script
    content: Create export_openapi.py script and add make openapi target
    status: completed
  - id: swagger-demo
    content: Configure Swagger UI for demo presentation (custom docs_url, try-it-out enabled, expanded operations)
    status: completed
  - id: makefile-docs
    content: Add make docs target to open Swagger UI in browser for demo
    status: completed
  - id: verify-spec
    content: Run make openapi, make docs, verify spec and Swagger UI work
    status: completed
isProject: false
---

# OpenAPI Spec for Third-Party Integration

FastAPI already auto-generates an OpenAPI spec at `/docs` (Swagger UI) and `/openapi.json`. The current spec is bare-bones -- it lacks descriptions, tags, error schemas, and there is no static file for third-party consumers. This plan enriches the spec and adds an export workflow.

## 1. Enrich FastAPI App Metadata -- [app/main.py](llm-agent-service/app/main.py)

Add `description`, `contact`, `license_info`, and tag metadata to the `FastAPI(...)` constructor:

```python
app = FastAPI(
    title="LLM Agent Service",
    version="1.0.0",
    description=(
        "AI agent service with tool-calling capabilities. "
        "Provides chat completion with conversation history, "
        "weather-based clothing recommendations via Open-Meteo integration, "
        "and model management endpoints."
    ),
    openapi_tags=[
        {"name": "Chat", "description": "Conversation and chat history operations"},
        {"name": "System", "description": "Health checks and model information"},
    ],
)
```

## 2. Add Tags, Summaries, Error Responses to Endpoints -- [app/api/routes.py](llm-agent-service/app/api/routes.py)

Add `tags`, `summary`, `description`, and `responses` kwargs to each route decorator. Example:

```python
@router.post(
    "/chat",
    response_model=ChatResponse,
    tags=["Chat"],
    summary="Send a message to the AI agent",
    description="Send a user message and receive an AI-generated response. "
                "The agent may use tools (e.g. weather lookup) to answer.",
    responses={
        502: {"description": "LLM provider request failed", "model": ErrorResponse},
        503: {"description": "Service not initialized"},
    },
)
```

Apply similar enrichment to `/clear`, `/health`, and `/models`.

## 3. Add ErrorResponse Schema -- [app/api/schemas.py](llm-agent-service/app/api/schemas.py)

Add a Pydantic model for error responses so they appear in the spec:

```python
class ErrorResponse(BaseModel):
    detail: str
```

## 4. Add Pydantic `json_schema_extra` Examples -- [app/api/schemas.py](llm-agent-service/app/api/schemas.py)

Add `model_config` with `json_schema_extra` examples to `ChatRequest`, `ChatResponse`, and other schemas so the OpenAPI spec includes sample payloads:

```python
class ChatRequest(BaseModel):
    chat_id: str
    message: str
    system_prompt: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"chat_id": "user-123", "message": "What should I wear in Kyiv today?"}
            ]
        }
    }
```

## 5. Export Static `openapi.json` -- [llm-agent-service/export_openapi.py](llm-agent-service/export_openapi.py)

A small script that imports the app and writes the spec to a file:

```python
import json
from app.main import app

with open("openapi.json", "w") as f:
    json.dump(app.openapi(), f, indent=2)
```

This avoids needing a running server -- it just imports the FastAPI app object.

## 6. Configure Swagger UI for Demo -- [app/main.py](llm-agent-service/app/main.py)

Customize the FastAPI Swagger UI parameters so it is ready for live demo presentation:

```python
app = FastAPI(
    ...
    docs_url="/docs",
    redoc_url="/redoc",
    swagger_ui_parameters={
        "tryItOutEnabled": True,
        "docExpansion": "list",
        "defaultModelsExpandDepth": 2,
        "filter": True,
        "persistAuthorization": True,
    },
)
```

- `tryItOutEnabled: True` -- "Try it out" is pre-activated on all endpoints, no extra click needed during demo
- `docExpansion: "list"` -- all endpoints are visible (collapsed to summaries) on page load
- `defaultModelsExpandDepth: 2` -- schema models are expanded so fields are visible
- `filter: True` -- adds a search bar to quickly find endpoints
- `persistAuthorization: True` -- keeps auth tokens across page reloads

Swagger UI will be available at `http://localhost:8001/docs` and ReDoc at `http://localhost:8001/redoc`.

## 7. Add Makefile Targets -- [Makefile](Makefile)

Add two targets:

```makefile
openapi: ## Export OpenAPI spec to llm-agent-service/openapi.json
	cd $(SERVICE_DIR) && python export_openapi.py

docs: ## Open Swagger UI in browser (service must be running)
	open http://localhost:8001/docs || xdg-open http://localhost:8001/docs
```

`make docs` opens the Swagger UI in the default browser for a quick demo. Requires `make up` to be running.

## Files Changed Summary

- [llm-agent-service/app/main.py](llm-agent-service/app/main.py) -- enrich FastAPI metadata, tags, and Swagger UI parameters
- [llm-agent-service/app/api/routes.py](llm-agent-service/app/api/routes.py) -- add tags, summaries, error responses to all endpoints
- [llm-agent-service/app/api/schemas.py](llm-agent-service/app/api/schemas.py) -- add `ErrorResponse` model and `json_schema_extra` examples
- [llm-agent-service/export_openapi.py](llm-agent-service/export_openapi.py) -- new script to export static spec
- [Makefile](Makefile) -- add `openapi` and `docs` targets
