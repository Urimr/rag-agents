from collections.abc import Sequence

import ollama

from rag_agents.domain.errors import LLMError
from rag_agents.domain.models import Message


class OllamaEmbedder:
    def __init__(self, model: str, host: str) -> None:
        self._model = model
        self._client = ollama.Client(host=host)

    def embed(self, text: str) -> list[float]:
        try:
            return list(self._client.embeddings(model=self._model, prompt=text)["embedding"])
        except Exception as exc:  # network or model errors
            raise LLMError(f"Ollama embeddings failed: {exc}") from exc


class OllamaChat:
    def __init__(self, model: str, host: str) -> None:
        self._model = model
        self._client = ollama.Client(host=host)

    def chat(self, messages: Sequence[Message], json_mode: bool = False) -> str:
        try:
            reply = self._client.chat(
                model=self._model,
                messages=list(messages),
                format="json" if json_mode else None,
            )
            return reply["message"]["content"]
        except Exception as exc:
            raise LLMError(f"Ollama chat failed: {exc}") from exc
