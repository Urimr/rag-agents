from fastapi.testclient import TestClient

from fakes import FakeChat, FakeEmbedder, FakeRepo
from rag_agents.agents.chat_agent import ChatAgent
from rag_agents.agents.search_agent import SearchAgent
from rag_agents.api.main import create_app
from rag_agents.domain.errors import LLMError


def make_client(chat) -> TestClient:
    agent = ChatAgent(chat, SearchAgent(FakeEmbedder(), FakeRepo(), top_k=4))
    return TestClient(create_app(chat_agent=agent))


def test_chat_ok():
    with make_client(FakeChat(reply="hola")) as client:
        r = client.post("/chat", json={"question": "hi"})
    assert r.status_code == 200
    assert r.json() == {"answer": "hola", "sources": []}


def test_empty_question_is_rejected():
    with make_client(FakeChat()) as client:
        assert client.post("/chat", json={"question": ""}).status_code == 422


def test_too_long_question_is_rejected():
    with make_client(FakeChat()) as client:
        assert client.post("/chat", json={"question": "x" * 2001}).status_code == 422


def test_llm_down_gives_502_without_details():
    class Broken(FakeChat):
        def chat(self, messages, json_mode=False):
            raise LLMError("secret internal detail")

    with make_client(Broken()) as client:
        r = client.post("/chat", json={"question": "hi"})
    assert r.status_code == 502
    assert "secret" not in r.text


def test_health():
    with make_client(FakeChat()) as client:
        assert client.get("/health").json() == {"ok": True}
