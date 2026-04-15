import logging

import uvicorn
from fastapi import FastAPI

from app.api.routes import init_router, router
from app.config import settings
from app.services.llm_service import LLMService
from app.services.openai_provider import OpenAIProvider

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="LLM Agent Service", version="1.0.0")


@app.on_event("startup")
async def startup() -> None:
    provider = OpenAIProvider(
        api_key=settings.openai_api_key,
        model=settings.llm_model,
    )
    llm_service = LLMService(
        provider=provider,
        model=settings.llm_model,
        default_system_prompt=settings.default_system_prompt,
        max_context_messages=settings.max_context_messages,
    )
    init_router(llm_service)
    logger.info("LLM Agent Service started — model=%s", settings.llm_model)


app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )
