from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Payload de entrada da rota síncrona."""

    message: str = Field(
        min_length=1,
        examples=["Explique FastAPI em uma frase"],
        description="Mensagem do usuário enviada ao agente.",
    )
    thread_id: str | None = Field(
        default=None,
        examples=["aula-001"],
        description="Identificador da conversa. Se omitido, o servidor gera um valor.",
    )


class ChatResponse(BaseModel):
    """Resposta de saída da rota síncrona."""

    thread_id: str
    response: str
    model: str
    generated_thread_id: bool = Field(
        description="Indica se o servidor criou o thread_id automaticamente."
    )

