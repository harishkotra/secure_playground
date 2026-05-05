from functools import lru_cache
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()


class Settings(BaseModel):
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    featherless_api_key: str | None = os.getenv("FEATHERLESS_API_KEY")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1")

    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    featherless_model: str = os.getenv("FEATHERLESS_MODEL", "meta-llama/Meta-Llama-3.1-8B-Instruct")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.1")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
