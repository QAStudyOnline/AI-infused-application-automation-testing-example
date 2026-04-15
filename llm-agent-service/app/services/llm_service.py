import logging
from collections import defaultdict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from app.api.schemas import ChatRequest, ChatResponse
from app.services.base_llm_provider import BaseLLMProvider

logger = logging.getLogger(__name__)


class LLMService:
    """Orchestrates conversation history and delegates to an LLM provider."""

    def __init__(
        self,
        provider: BaseLLMProvider,
        model: str,
        default_system_prompt: str,
        max_context_messages: int,
    ):
        self._provider = provider
        self._model = model
        self._default_system_prompt = default_system_prompt
        self._max_context_messages = max_context_messages
        self._history: dict[str, list[BaseMessage]] = defaultdict(list)

    @property
    def model(self) -> str:
        return self._model

    def _build_messages(self, chat_id: str, system_prompt: str | None) -> list[BaseMessage]:
        prompt = system_prompt or self._default_system_prompt
        messages: list[BaseMessage] = [SystemMessage(content=prompt)]
        messages.extend(self._history[chat_id])
        return messages

    def _trim_history(self, chat_id: str) -> None:
        history = self._history[chat_id]
        if len(history) > self._max_context_messages:
            self._history[chat_id] = history[-self._max_context_messages:]

    async def chat(self, request: ChatRequest) -> ChatResponse:
        self._history[request.chat_id].append(
            HumanMessage(content=request.message)
        )
        self._trim_history(request.chat_id)

        messages = self._build_messages(request.chat_id, request.system_prompt)

        try:
            response = await self._provider.chat_completion(messages)
        except Exception as exc:
            self._history[request.chat_id].pop()
            logger.error("LLM call failed for chat %s: %s", request.chat_id, exc)
            raise

        self._history[request.chat_id].append(
            AIMessage(content=response.response)
        )
        self._trim_history(request.chat_id)

        response.chat_id = request.chat_id
        return response

    def clear_history(self, chat_id: str) -> bool:
        if chat_id in self._history:
            del self._history[chat_id]
            return True
        return True

    async def list_models(self) -> list[str]:
        return await self._provider.list_models()

    async def health_check(self) -> bool:
        return await self._provider.health_check()
