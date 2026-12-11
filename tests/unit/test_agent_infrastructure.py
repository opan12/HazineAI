import pytest

from backend.app.infrastructure.mcp.tool_registry import ControlledToolRegistry
from backend.app.infrastructure.llm.ollama_client import OllamaClient


class FakeResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, str]:
        return {"response": "yerel model yanıtı"}


class FakeSession:
    def __init__(self) -> None:
        self.payload = None

    def post(self, url, *, json, timeout):
        self.payload = (url, json, timeout)
        return FakeResponse()


def test_tool_registry_exposes_only_registered_tools():
    registry = ControlledToolRegistry()
    registry.register(
        {
            "type": "function",
            "function": {"name": "safe_tool"},
        },
        lambda payload: {"ok": payload["value"]},
    )

    assert registry.execute("safe_tool", {"value": "yes"}) == {"ok": "yes"}
    with pytest.raises(PermissionError):
        registry.execute("unknown_tool", {})


def test_ollama_client_uses_local_generate_endpoint():
    session = FakeSession()
    client = OllamaClient(
        base_url="http://ollama:11434/",
        model="llama3.2",
        session=session,
    )

    assert client.generate("nakit akışı") == "yerel model yanıtı"
    assert session.payload[0] == "http://ollama:11434/api/generate"
    assert session.payload[1]["stream"] is False
