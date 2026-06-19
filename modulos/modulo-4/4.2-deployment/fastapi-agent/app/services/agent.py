from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, AsyncIterator
from uuid import uuid4

from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage
from langchain_openai import ChatOpenAI

from app.core.config import Settings
from app.graph import build_graph
from app.schemas.chat import ChatResponse


def resolve_thread_id(thread_id: str | None) -> tuple[str, bool]:
    """Garante que sempre exista um identificador de conversa."""

    if thread_id:
        return thread_id, False
    return uuid4().hex, True


def _message_content_to_text(content: Any) -> str:
    """Converte qualquer formato comum de conteúdo em texto."""

    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                parts.append(str(item.get("text", "")))
            else:
                parts.append(str(item))
        return "".join(parts)
    return str(content)


def extract_assistant_text(messages: list[Any]) -> str:
    """Pega a última mensagem do assistente no histórico retornado pelo grafo."""

    for message in reversed(messages):
        if isinstance(message, AIMessage):
            return _message_content_to_text(message.content)
    return ""


def format_sse_event(event: str, data: dict[str, Any]) -> str:
    """Serializa um evento SSE de forma consistente."""

    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _chunk_text(chunk: Any) -> str:
    """Extrai texto de chunks gerados pelo ChatOpenAI durante o streaming."""

    if isinstance(chunk, AIMessageChunk):
        return _message_content_to_text(chunk.content)
    return _message_content_to_text(chunk)


@dataclass(slots=True)
class AgentService:
    """Encapsula o grafo e a lógica de execução síncrona ou em streaming."""

    settings: Settings
    graph: Any

    def _config(self, thread_id: str) -> dict[str, dict[str, str]]:
        return {"configurable": {"thread_id": thread_id}}

    async def chat(self, message: str, thread_id: str | None) -> ChatResponse:
        resolved_thread_id, generated = resolve_thread_id(thread_id)
        state = await self.graph.ainvoke(
            {"messages": [HumanMessage(content=message)]},
            config=self._config(resolved_thread_id),
        )

        response_text = extract_assistant_text(state.get("messages", []))
        return ChatResponse(
            thread_id=resolved_thread_id,
            response=response_text,
            model=self.settings.openai_model,
            generated_thread_id=generated,
        )

    async def stream(self, message: str, thread_id: str | None) -> AsyncIterator[str]:
        resolved_thread_id, generated = resolve_thread_id(thread_id)
        payload = {"messages": [HumanMessage(content=message)]}
        config = self._config(resolved_thread_id)
        streamed_parts: list[str] = []

        yield format_sse_event(
            "meta",
            {
                "thread_id": resolved_thread_id,
                "generated_thread_id": generated,
                "model": self.settings.openai_model,
            },
        )

        try:
            async for event in self.graph.astream_events(payload, config=config, version="v2"):
                if event.get("event") == "on_chat_model_stream":
                    chunk = event.get("data", {}).get("chunk")
                    delta = _chunk_text(chunk)
                    if delta:
                        streamed_parts.append(delta)
                        yield format_sse_event("token", {"delta": delta})

            yield format_sse_event(
                "final",
                {
                    "thread_id": resolved_thread_id,
                    "generated_thread_id": generated,
                    "response": "".join(streamed_parts),
                    "model": self.settings.openai_model,
                },
            )
        except Exception as exc:  # pragma: no cover - erro de streaming precisa chegar ao cliente.
            yield format_sse_event("error", {"message": str(exc)})


def build_agent_service(settings: Settings, checkpointer: Any) -> AgentService:
    """Cria o cliente do modelo e o grafo já conectado ao saver do PostgreSQL."""

    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        temperature=settings.openai_temperature,
        streaming=True,
    )
    graph = build_graph(llm=llm, checkpointer=checkpointer)
    return AgentService(settings=settings, graph=graph)

