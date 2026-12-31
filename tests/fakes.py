from rag_agents.domain.models import Chunk, ScoredChunk


class FakeEmbedder:
    def embed(self, text: str) -> list[float]:
        return [float(len(text))] + [0.0] * 767


class FakeRepo:
    def __init__(self, hits: list[ScoredChunk] | None = None) -> None:
        self.hits = hits or []
        self.stored: list[tuple[Chunk, list[float]]] = []

    def add_many(self, items) -> None:
        self.stored.extend(items)

    def replace_all(self, items) -> None:
        self.stored = list(items)

    def search(self, embedding, k):
        return self.hits[:k]

    def ping(self) -> bool:
        return True


class FakeChat:
    """Returns `router` for json calls and `reply` for normal calls. Records every call."""

    def __init__(self, router: str = '{"small_talk": false}', reply: str = "ok") -> None:
        self.router = router
        self.reply = reply
        self.calls: list[tuple[list, bool]] = []

    def chat(self, messages, json_mode: bool = False) -> str:
        self.calls.append((list(messages), json_mode))
        return self.router if json_mode else self.reply
