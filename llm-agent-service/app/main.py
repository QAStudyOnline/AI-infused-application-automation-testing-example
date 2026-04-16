import logging

import uvicorn
from fastapi import FastAPI

from app.api.routes import init_router, router
from app.config import settings
from app.services.llm_service import LLMService
from app.services.openai_provider import OpenAIProvider
from app.tools.weather_tool import get_weather_recommendation

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LLM Agent Service",
    version="1.0.0",
    description=(
        "AI agent service with tool-calling capabilities. "
        "Provides chat completion with conversation history, "
        "weather-based clothing recommendations via Open-Meteo integration, "
        "and model management endpoints."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "Chat", "description": "Conversation and chat history operations"},
        {"name": "System", "description": "Health checks and model information"},
    ],
    swagger_ui_parameters={
        "tryItOutEnabled": True,
        "docExpansion": "list",
        "defaultModelsExpandDepth": 2,
        "filter": True,
        "persistAuthorization": True,
    },
)


@app.on_event("startup")
async def startup() -> None:
    provider = OpenAIProvider(
        api_key=settings.openai_api_key,
        model=settings.llm_model,
    )

    tools = [get_weather_recommendation]

    llm_service = LLMService(
        provider=provider,
        model=settings.llm_model,
        default_system_prompt=settings.default_system_prompt,
        max_context_messages=settings.max_context_messages,
        tools=tools,
        max_agent_iterations=settings.max_agent_iterations,
        max_agent_retries=settings.max_agent_retries,
    )
    init_router(llm_service)
    logger.info(
        "LLM Agent Service started — model=%s, tools=%s",
        settings.llm_model,
        [t.name for t in tools],
    )


app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )
