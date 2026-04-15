from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    telegram_token: str
    llm_agent_url: str = "http://llm-agent-service:8001"
    request_timeout: int = 120

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
