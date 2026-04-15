import logging

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    ChatRequest,
    ChatResponse,
    ClearRequest,
    ClearResponse,
    HealthResponse,
    ModelsResponse,
)
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")

_llm_service: LLMService | None = None


def init_router(llm_service: LLMService) -> None:
    global _llm_service
    _llm_service = llm_service


def _get_service() -> LLMService:
    if _llm_service is None:
        raise HTTPException(status_code=503, detail="LLM service not initialized")
    return _llm_service


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    service = _get_service()
    try:
        return await service.chat(request)
    except Exception as exc:
        logger.error("Chat error: %s", exc)
        raise HTTPException(status_code=502, detail=f"LLM request failed: {exc}")


@router.post("/clear", response_model=ClearResponse)
async def clear(request: ClearRequest) -> ClearResponse:
    service = _get_service()
    cleared = service.clear_history(request.chat_id)
    return ClearResponse(chat_id=request.chat_id, cleared=cleared)


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    service = _get_service()
    reachable = await service.health_check()
    status = "ok" if reachable else "degraded"
    return HealthResponse(status=status, llm_reachable=reachable)


@router.get("/models", response_model=ModelsResponse)
async def models() -> ModelsResponse:
    service = _get_service()
    model_list = await service.list_models()
    return ModelsResponse(models=model_list)
