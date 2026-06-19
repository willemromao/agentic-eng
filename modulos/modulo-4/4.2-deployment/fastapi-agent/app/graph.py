from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


class ChatState(TypedDict):
    """Estado mínimo do grafo: apenas o histórico de mensagens."""

    messages: Annotated[list[BaseMessage], add_messages]


SYSTEM_PROMPT = (
    "Você é um assistente didático em português. "
    "Responda com clareza, frases curtas e foco em material de aula."
)


def build_graph(llm, checkpointer):
    """Cria um grafo de uma etapa com persistência de checkpoints."""

    async def agent_node(state: ChatState) -> dict[str, list[AIMessage]]:
        # O prompt de sistema é inserido aqui para manter a explicação centralizada.
        conversation = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        answer = await llm.ainvoke(conversation)
        return {"messages": [answer]}

    builder = StateGraph(ChatState)
    builder.add_node("agent", agent_node)
    builder.add_edge(START, "agent")
    builder.add_edge("agent", END)
    return builder.compile(checkpointer=checkpointer)

