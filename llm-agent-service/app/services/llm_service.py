import logging
from collections import defaultdict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool

from app.api.schemas import ChatRequest, ChatResponse
from app.services.base_llm_provider import BaseLLMProvider

logger = logging.getLogger(__name__)

_TOOL_NUDGE = "Please use the available tools to answer this question accurately."

_NO_TOOL_INDICATORS = [
    "i don't have access",
    "i cannot check",
    "i'm unable to",
    "i am unable to",
    "i don't have real-time",
    "i can't access",
    "as an ai",
]


class LLMService:
    """Orchestrates conversation history, agent tool dispatch, and retry logic."""

    def __init__(
        self,
        provider: BaseLLMProvider,
        model: str,
        default_system_prompt: str,
        max_context_messages: int,
        tools: list[BaseTool] | None = None,
        max_agent_iterations: int = 5,
        max_agent_retries: int = 2,
    ):
        self._provider = provider
        self._model = model
        self._default_system_prompt = default_system_prompt
        self._max_context_messages = max_context_messages
        self._tools = tools or []
        self._max_agent_iterations = max_agent_iterations
        self._max_agent_retries = max_agent_retries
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

    @staticmethod
    def _looks_like_tool_refusal(text: str) -> bool:
        lower = text.lower()
        return any(indicator in lower for indicator in _NO_TOOL_INDICATORS)

    async def chat(self, request: ChatRequest) -> ChatResponse:
        self._history[request.chat_id].append(
            HumanMessage(content=request.message)
        )
        self._trim_history(request.chat_id)

        messages = self._build_messages(request.chat_id, request.system_prompt)

        try:
            if self._tools:
                response = await self._agent_with_retry(messages)
            else:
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

    async def _agent_with_retry(self, messages: list[BaseMessage]) -> ChatResponse:
        """Run agent execution with retries when the model ignores available tools."""
        attempt_messages = list(messages)

        for attempt in range(1, self._max_agent_retries + 1):
            logger.info("Agent attempt %d/%d", attempt, self._max_agent_retries)

            response = await self._provider.agent_completion(
                attempt_messages,
                self._tools,
                max_iterations=self._max_agent_iterations,
            )

            if not self._looks_like_tool_refusal(response.response):
                return response

            logger.warning(
                "Agent attempt %d produced a tool-refusal response, retrying with nudge",
                attempt,
            )
            attempt_messages = list(messages)
            last_human_idx = None
            for i in range(len(attempt_messages) - 1, -1, -1):
                if isinstance(attempt_messages[i], HumanMessage):
                    last_human_idx = i
                    break

            if last_human_idx is not None:
                original = attempt_messages[last_human_idx].content
                attempt_messages[last_human_idx] = HumanMessage(
                    content=f"{original}\n\n{_TOOL_NUDGE}"
                )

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
