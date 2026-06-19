from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Resposta simples para o health check."""

    status: str
    service: str

