import logging

from aiogram import types
from aiogram.filters import Command

from app.handlers.base_handler import BaseHandler
from app.services.llm_client import LLMClient

logger = logging.getLogger(__name__)

WELCOME_TEXT = (
    "Welcome! I'm an AI-powered bot.\n\n"
    "Send me any message and I'll respond using an LLM.\n"
    "Use /help to see available commands."
)

HELP_TEXT = (
    "Available commands:\n"
    "/start  — Welcome message\n"
    "/help   — Show this help\n"
    "/model  — Show current model info\n"
    "/clear  — Clear conversation history"
)


class CommandHandler(BaseHandler):
    """Handles bot commands: /start, /help, /model, /clear."""

    def __init__(self, llm_client: LLMClient) -> None:
        self._llm_client = llm_client
        super().__init__()

    def _register_handlers(self) -> None:
        self._router.message.register(self._cmd_start, Command("start"))
        self._router.message.register(self._cmd_help, Command("help"))
        self._router.message.register(self._cmd_model, Command("model"))
        self._router.message.register(self._cmd_clear, Command("clear"))

    async def _cmd_start(self, message: types.Message) -> None:
        await message.answer(WELCOME_TEXT)

    async def _cmd_help(self, message: types.Message) -> None:
        await message.answer(HELP_TEXT)

    async def _cmd_model(self, message: types.Message) -> None:
        try:
            model_info = await self._llm_client.get_model_info()
            await message.answer(f"Available models: {model_info}")
        except Exception as exc:
            logger.error("Failed to get model info: %s", exc)
            await message.answer("Could not retrieve model information.")

    async def _cmd_clear(self, message: types.Message) -> None:
        chat_id = str(message.chat.id)
        try:
            await self._llm_client.clear_history(chat_id)
            await message.answer("Conversation history cleared.")
        except Exception as exc:
            logger.error("Failed to clear history: %s", exc)
            await message.answer("Could not clear conversation history.")
