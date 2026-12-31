from rag_agents.domain.models import ScoredChunk
from rag_agents.domain.ports import ChunkRepository, Embedder


class SearchAgent:
    """Agent 2. Its only tool is a read-only vector search. It cannot write or run commands."""

    def __init__(self, embedder: Embedder, repo: ChunkRepository, top_k: int) -> None:
        self._embedder = embedder
        self._repo = repo
        self._top_k = top_k

    def search(self, question: str) -> list[ScoredChunk]:
        return self._repo.search(self._embedder.embed(question), self._top_k)
