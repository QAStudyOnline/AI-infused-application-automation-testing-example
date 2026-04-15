import logging

from langchain_core.messages import BaseMessage
from langchain_openai import ChatOpenAI

from app.api.schemas import ChatResponse, UsageInfo
from app.services.base_llm_provider import BaseLLMProvider

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseLLMProvider):
    """LLM provider using LangChain ChatOpenAI."""

    def __init__(self, api_key: str, model: str):
        self._model_name = model
        self._llm = ChatOpenAI(
            model=model,
            api_key=api_key,
        )

    async def chat_completion(
        self, messages: list[BaseMessage]
    ) -> ChatResponse:
        result = await self._llm.ainvoke(messages)

        token_usage = result.response_metadata.get("token_usage", {})

        return ChatResponse(
            chat_id="",
            response=result.content if isinstance(result.content, str) else str(result.content),
            model=result.response_metadata.get("model_name", self._model_name),
            usage=UsageInfo(
                prompt_tokens=token_usage.get("prompt_tokens", 0),
                completion_tokens=token_usage.get("completion_tokens", 0),
                total_tokens=token_usage.get("total_tokens", 0),
            ),
        )

    async def list_models(self) -> list[str]:
        return [self._model_name]

    async def health_check(self) -> bool:
        try:
            from langchain_core.messages import HumanMessage

            await self._llm.ainvoke([HumanMessage(content="ping")])
            return True
        except Exception as exc:
            logger.warning("LLM health check failed: %s", exc)
            return False
