from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações carregadas do ambiente e do arquivo `.env`."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "FastAPI Agent"
    app_description: str = "Exemplo de FastAPI, LangGraph, PostgreSQL e SSE."
    app_version: str = "0.1.0"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "info"

    openai_base_url: str = Field(
        default="https://<seu-recurso>.openai.azure.com/openai/v1/",
        description="Endpoint OpenAI-compatible do Azure Foundry.",
    )
    openai_api_key: str = Field(default="change-me")
    openai_model: str = Field(default="gpt-4o-mini")
    openai_temperature: float = 0.2

    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/fastapi_agent",
        description="String de conexão usada pelo AsyncPostgresSaver.",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Evita recriar o objeto de configuração a cada request."""

    return Settings()

