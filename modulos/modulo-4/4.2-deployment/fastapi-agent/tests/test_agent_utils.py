from app.services.agent import extract_assistant_text, format_sse_event, resolve_thread_id


def test_resolve_thread_id_generates_value_when_missing():
    thread_id, generated = resolve_thread_id(None)

    assert generated is True
    assert thread_id


def test_resolve_thread_id_keeps_provided_value():
    thread_id, generated = resolve_thread_id("aula-001")

    assert generated is False
    assert thread_id == "aula-001"


def test_extract_assistant_text_returns_last_ai_message():
    class FakeMessage:
        def __init__(self, content):
            self.content = content

    from langchain_core.messages import AIMessage, HumanMessage

    messages = [
        HumanMessage(content="Olá"),
        FakeMessage("ignorar"),
        AIMessage(content="Resposta final"),
    ]

    assert extract_assistant_text(messages) == "Resposta final"


def test_format_sse_event_serializes_event():
    payload = format_sse_event("token", {"delta": "oi"})

    assert payload.startswith("event: token\n")
    assert '"delta": "oi"' in payload

