"""Interfaces the core depends on. Adapters implement them (Ollama, Claude, pgvector)."""
from collections.abc import Sequence
from typing import Protocol

from .models import Chunk, Message, ScoredChunk


class Embedder(Protocol):
    def embed(self, text: str) -> list[float]: ...


class ChatModel(Protocol):
    def chat(self, messages: Sequence[Message], json_mode: bool = False) -> str: ...


class ChunkRepository(Protocol):
    def add_many(self, items: Sequence[tuple[Chunk, list[float]]]) -> None: ...

    def replace_all(self, items: Sequence[tuple[Chunk, list[float]]]) -> None: ...

    def search(self, embedding: list[float], k: int) -> list[ScoredChunk]: ...

    def ping(self) -> bool: ...
