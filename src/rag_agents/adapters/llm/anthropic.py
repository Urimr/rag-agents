"""Claude through the Anthropic API. Needs: pip install ".[claude]" and ANTHROPIC_API_KEY."""
from collections.abc import Sequence

from rag_agents.domain.errors import ConfigError, LLMError
from rag_agents.domain.models import Message


class AnthropicChat:
    def __init__(self, api_key: str, model: str, max_tokens: int = 1024) -> None:
        try:
            import anthropic
        except ImportError as exc:
            raise ConfigError('Install the Claude extra: pip install ".[claude]"') from exc
        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model
        self._max_tokens = max_tokens

    def chat(self, messages: Sequence[Message], json_mode: bool = False) -> str:
        system = "\n".join(m["content"] for m in messages if m["role"] == "system")
        if json_mode:
            system += "\nReply with valid JSON only, no other text."
        turns = [
            {"role": m["role"], "content": m["content"]} for m in messages if m["role"] != "system"
        ]
        try:
            reply = self._client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                system=system,
                messages=turns,
            )
            return "".join(block.text for block in reply.content if block.type == "text")
        except Exception as exc:
            raise LLMError(f"Claude request failed: {exc}") from exc
