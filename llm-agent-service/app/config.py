from pathlib import Path

from pydantic_settings import BaseSettings

_PROMPT_FILE = Path(__file__).resolve().parent.parent / "system_prompt.txt"


def _load_system_prompt() -> str:
    try:
        return _PROMPT_FILE.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return "You are a helpful assistant."


class Settings(BaseSettings):
    openai_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    max_context_messages: int = 20
    max_agent_iterations: int = 5
    max_agent_retries: int = 2
    system_prompt_file: str = str(_PROMPT_FILE)
    host: str = "0.0.0.0"
    port: int = 8001

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @property
    def default_system_prompt(self) -> str:
        path = Path(self.system_prompt_file)
        try:
            return path.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            return "You are a helpful assistant."


settings = Settings()
