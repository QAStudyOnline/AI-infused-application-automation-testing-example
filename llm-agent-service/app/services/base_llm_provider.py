from abc import ABC, abstractmethod

from langchain_core.messages import BaseMessage
from langchain_core.tools import BaseTool

from app.api.schemas import ChatResponse


class BaseLLMProvider(ABC):
    """Abstract base class defining the contract for LLM providers."""

    @abstractmethod
    async def chat_completion(
        self, messages: list[BaseMessage]
    ) -> ChatResponse:
        ...

    @abstractmethod
    async def agent_completion(
        self,
        messages: list[BaseMessage],
        tools: list[BaseTool],
        max_iterations: int = 5,
    ) -> ChatResponse:
        ...

    @abstractmethod
    async def list_models(self) -> list[str]:
        ...

    @abstractmethod
    async def health_check(self) -> bool:
        ...
