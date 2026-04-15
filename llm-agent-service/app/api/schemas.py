from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    chat_id: str
    message: str
    system_prompt: str | None = None


class UsageInfo(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    chat_id: str
    response: str
    model: str
    usage: UsageInfo = Field(default_factory=UsageInfo)


class ClearRequest(BaseModel):
    chat_id: str


class ClearResponse(BaseModel):
    chat_id: str
    cleared: bool


class HealthResponse(BaseModel):
    status: str
    llm_reachable: bool


class ModelsResponse(BaseModel):
    models: list[str]
