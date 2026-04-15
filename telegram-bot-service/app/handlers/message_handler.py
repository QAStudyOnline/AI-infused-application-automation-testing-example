import logging

from aiogram import F, types

from app.handlers.base_handler import BaseHandler
from app.services.llm_client import LLMClient

logger = logging.getLogger(__name__)


class MessageHandler(BaseHandler):
    """Handles regular text messages by forwarding them to the LLM Agent Service."""

    def __init__(self, llm_client: LLMClient) -> None:
        self._llm_client = llm_client
        super().__init__()

    def _register_handlers(self) -> None:
        self._router.message.register(self._handle_text, F.text)

    async def _handle_text(self, message: types.Message) -> None:
        if not message.text:
            return

        chat_id = str(message.chat.id)
        processing_msg = await message.answer("Thinking...")

        try:
            response = await self._llm_client.get_response(message.text, chat_id)
            await processing_msg.edit_text(response)
        except Exception as exc:
            logger.error("LLM request failed for chat %s: %s", chat_id, exc)
            await processing_msg.edit_text(
                "Sorry, something went wrong. Please try again later."
            )
