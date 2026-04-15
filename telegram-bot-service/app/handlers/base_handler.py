from abc import ABC, abstractmethod

from aiogram import Router


class BaseHandler(ABC):
    """Abstract base class for Telegram bot handlers."""

    def __init__(self) -> None:
        self._router = Router()
        self._register_handlers()

    @property
    def router(self) -> Router:
        return self._router

    @abstractmethod
    def _register_handlers(self) -> None:
        ...
