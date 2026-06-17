from enum import StrEnum

from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMProvider(StrEnum):
    OPENAI = "openai"
    CLAUDE = "claude"
    GEMINI = "gemini"
    GROQ = "groq"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # LLM
    llm_provider: LLMProvider = LLMProvider.OPENAI
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    groq_api_key: str = ""

    # Database
    database_url: str = "sqlite:///./data.db"

    # Safety
    allow_write: bool = False
    query_timeout: int = 30
    max_rows: int = 1000

    # Server
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: list[str] = ["http://localhost:5173"]

    def get_api_key(self) -> str:
        key_map = {
            LLMProvider.OPENAI: self.openai_api_key,
            LLMProvider.CLAUDE: self.anthropic_api_key,
            LLMProvider.GEMINI: self.google_api_key,
            LLMProvider.GROQ: self.groq_api_key,
        }
        key = key_map[self.llm_provider]
        if not key or key.endswith("..."):
            raise ValueError(f"API key for {self.llm_provider.value} not configured")
        return key


settings = Settings()
