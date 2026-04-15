import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.config import settings
from app.handlers.command_handler import CommandHandler
from app.handlers.message_handler import MessageHandler
from app.services.llm_client import LLMClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    bot = Bot(token=settings.telegram_token)
    dp = Dispatcher()

    llm_client = LLMClient(
        base_url=settings.llm_agent_url,
        timeout=settings.request_timeout,
    )

    command_handler = CommandHandler(llm_client=llm_client)
    message_handler = MessageHandler(llm_client=llm_client)

    dp.include_router(command_handler.router)
    dp.include_router(message_handler.router)

    logger.info("Telegram Bot Service started — polling for updates")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
