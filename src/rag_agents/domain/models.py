from dataclasses import dataclass
from typing import Literal, TypedDict


@dataclass(frozen=True)
class Chunk:
    source: str
    content: str


@dataclass(frozen=True)
class ScoredChunk:
    source: str
    content: str
    score: float


class Message(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass(frozen=True)
class Answer:
    text: str
    sources: list[str]
