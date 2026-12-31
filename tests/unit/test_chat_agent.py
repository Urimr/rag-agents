from fakes import FakeChat, FakeEmbedder, FakeRepo
from rag_agents.agents.chat_agent import ChatAgent
from rag_agents.agents.search_agent import SearchAgent
from rag_agents.domain.models import ScoredChunk

HITS = [ScoredChunk("vacaciones.md", "12 días al año", 0.9)]


def build(router: str, reply: str = "12 días"):
    chat = FakeChat(router=router, reply=reply)
    agent = ChatAgent(chat, SearchAgent(FakeEmbedder(), FakeRepo(HITS), top_k=4))
    return agent, chat


def test_search_true_uses_context_and_returns_sources():
    agent, chat = build('{"search": true}')
    result = agent.answer("¿Cuántos días de vacaciones?")
    assert result.text == "12 días"
    assert result.sources == ["vacaciones.md"]
    final_user_message = chat.calls[-1][0][-1]["content"]
    assert "12 días al año" in final_user_message


def test_search_false_skips_the_database():
    agent, chat = build('{"search": false}', reply="Hola")
    result = agent.answer("hola")
    assert result.sources == []
    assert "CONTEXT" not in chat.calls[-1][0][-1]["content"]


def test_bad_router_json_falls_back_to_search():
    agent, _ = build("not json at all")
    assert agent.answer("pregunta").sources == ["vacaciones.md"]
