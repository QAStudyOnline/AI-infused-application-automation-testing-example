from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    chat_id: str
    message: str
    system_prompt: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "chat_id": "user-123",
                    "message": "What should I wear in Kyiv today?",
                }
            ]
        }
    }


class UsageInfo(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    chat_id: str
    response: str
    model: str
    usage: UsageInfo = Field(default_factory=UsageInfo)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "chat_id": "user-123",
                    "response": "It's 14°C and overcast in Kyiv. Wear a light jacket and comfortable shoes.",
                    "model": "gpt-4o-mini",
                    "usage": {
                        "prompt_tokens": 650,
                        "completion_tokens": 120,
                        "total_tokens": 770,
                    },
                }
            ]
        }
    }


class ClearRequest(BaseModel):
    chat_id: str

    model_config = {
        "json_schema_extra": {
            "examples": [{"chat_id": "user-123"}]
        }
    }


class ClearResponse(BaseModel):
    chat_id: str
    cleared: bool

    model_config = {
        "json_schema_extra": {
            "examples": [{"chat_id": "user-123", "cleared": True}]
        }
    }


class HealthResponse(BaseModel):
    status: str
    llm_reachable: bool

    model_config = {
        "json_schema_extra": {
            "examples": [{"status": "ok", "llm_reachable": True}]
        }
    }


class ModelsResponse(BaseModel):
    models: list[str]

    model_config = {
        "json_schema_extra": {
            "examples": [{"models": ["gpt-4o-mini"]}]
        }
    }


class ErrorResponse(BaseModel):
    detail: str

    model_config = {
        "json_schema_extra": {
            "examples": [{"detail": "LLM request failed: connection timeout"}]
        }
    }
