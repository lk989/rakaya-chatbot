import json
import os

from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = os.getenv("APP_NAME", "chatbot")
    debug: bool = os.getenv("DEBUG", "True").lower() == "true"

    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen3:8b")

    databases: list[dict] = []

    @field_validator("databases", mode="before")
    @classmethod
    def parse_databases(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
