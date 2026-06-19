from collections.abc import AsyncIterator

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: Request, payload: ChatRequest) -> ChatResponse:
    """Executa uma conversa síncrona e devolve a resposta completa."""

    service = request.app.state.agent_service
    return await service.chat(message=payload.message, thread_id=payload.thread_id)


@router.get("/chat/stream")
async def chat_stream(
    request: Request,
    message: str = Query(min_length=1, description="Mensagem enviada ao agente."),
    thread_id: str | None = Query(
        default=None,
        description="Identificador da conversa. Se omitido, o servidor cria um valor novo.",
    ),
) -> StreamingResponse:
    """Entrega a resposta por SSE para demonstrar streaming incremental."""

    service = request.app.state.agent_service

    async def event_stream() -> AsyncIterator[str]:
        async for event in service.stream(message=message, thread_id=thread_id):
            yield event

    headers = {
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no",
    }
    return StreamingResponse(event_stream(), media_type="text/event-stream", headers=headers)

