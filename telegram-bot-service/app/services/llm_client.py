import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class LLMClient:
    """Async HTTP client for the LLM Agent Service REST API."""

    def __init__(self, base_url: str, timeout: int = 120):
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def _url(self, path: str) -> str:
        return f"{self._base_url}{path}"

    async def get_response(self, message: str, chat_id: str) -> str:
        payload = {"chat_id": chat_id, "message": message}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(
                self._url("/api/v1/chat"), json=payload
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()
            return data.get("response", "No response from LLM.")

    async def clear_history(self, chat_id: str) -> bool:
        payload = {"chat_id": chat_id}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(
                self._url("/api/v1/clear"), json=payload
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()
            return data.get("cleared", False)

    async def get_model_info(self) -> str:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.get(self._url("/api/v1/models"))
            response.raise_for_status()
            data: dict[str, Any] = response.json()
            models = data.get("models", [])
            return ", ".join(models) if models else "No models available"
