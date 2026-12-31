import logging
from dataclasses import dataclass
from pathlib import Path

from rag_agents.domain.models import Chunk
from rag_agents.domain.ports import ChunkRepository, Embedder

from .chunking import split_text

log = logging.getLogger(__name__)
SUPPORTED = {".txt", ".md"}


@dataclass(frozen=True)
class IngestStats:
    files: int
    chunks: int


class IngestionService:
    def __init__(
        self, embedder: Embedder, repo: ChunkRepository, chunk_size: int, chunk_overlap: int
    ) -> None:
        self._embedder = embedder
        self._repo = repo
        self._size = chunk_size
        self._overlap = chunk_overlap

    def ingest_directory(self, directory: Path) -> IngestStats:
        files = sorted(p for p in directory.rglob("*") if p.suffix.lower() in SUPPORTED)
        items = []
        for path in files:
            text = path.read_text(encoding="utf-8")
            for piece in split_text(text, self._size, self._overlap):
                chunk = Chunk(source=str(path.relative_to(directory)), content=piece)
                items.append((chunk, self._embedder.embed(piece)))
            log.info("embedded %s", path.name)
        # Embeddings are computed first. The table is only touched once everything worked.
        self._repo.replace_all(items)
        return IngestStats(files=len(files), chunks=len(items))
