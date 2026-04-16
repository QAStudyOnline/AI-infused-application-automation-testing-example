import logging

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    ChatRequest,
    ChatResponse,
    ClearRequest,
    ClearResponse,
    ErrorResponse,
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


@router.post(
    "/chat",
    response_model=ChatResponse,
    tags=["Chat"],
    summary="Send a message to the AI agent",
    description=(
        "Send a user message and receive an AI-generated response. "
        "The agent may use tools (e.g. weather lookup) to provide "
        "real-time data in its answer. Conversation history is maintained "
        "per chat_id."
    ),
    responses={
        502: {"description": "LLM provider request failed", "model": ErrorResponse},
        503: {"description": "Service not initialized", "model": ErrorResponse},
    },
)
async def chat(request: ChatRequest) -> ChatResponse:
    service = _get_service()
    try:
        return await service.chat(request)
    except Exception as exc:
        logger.error("Chat error: %s", exc)
        raise HTTPException(status_code=502, detail=f"LLM request failed: {exc}")


@router.post(
    "/clear",
    response_model=ClearResponse,
    tags=["Chat"],
    summary="Clear conversation history",
    description="Delete all stored messages for the given chat_id.",
    responses={
        503: {"description": "Service not initialized", "model": ErrorResponse},
    },
)
async def clear(request: ClearRequest) -> ClearResponse:
    service = _get_service()
    cleared = service.clear_history(request.chat_id)
    return ClearResponse(chat_id=request.chat_id, cleared=cleared)


@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Health check",
    description=(
        "Check service health and LLM provider reachability. "
        "Returns 'ok' if the LLM is reachable, 'degraded' otherwise."
    ),
    responses={
        503: {"description": "Service not initialized", "model": ErrorResponse},
    },
)
async def health() -> HealthResponse:
    service = _get_service()
    reachable = await service.health_check()
    status = "ok" if reachable else "degraded"
    return HealthResponse(status=status, llm_reachable=reachable)


@router.get(
    "/models",
    response_model=ModelsResponse,
    tags=["System"],
    summary="List available models",
    description="Return the list of LLM models configured in the service.",
    responses={
        503: {"description": "Service not initialized", "model": ErrorResponse},
    },
)
async def models() -> ModelsResponse:
    service = _get_service()
    model_list = await service.list_models()
    return ModelsResponse(models=model_list)
