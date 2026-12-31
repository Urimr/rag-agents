from rag_agents.config import Settings
from rag_agents.domain.errors import ConfigError
from rag_agents.domain.ports import ChatModel, Embedder

from .ollama import OllamaChat, OllamaEmbedder


def build_embedder(settings: Settings) -> Embedder:
    # Claude has no embeddings, so this is always Ollama.
    return OllamaEmbedder(settings.ollama_embed_model, settings.ollama_host)


def build_chat_model(settings: Settings) -> ChatModel:
    if settings.llm_provider == "anthropic":
        if settings.anthropic_api_key is None:
            raise ConfigError("LLM_PROVIDER=anthropic needs ANTHROPIC_API_KEY")
        from .anthropic import AnthropicChat

        key = settings.anthropic_api_key.get_secret_value()
        return AnthropicChat(key, settings.anthropic_model)
    return OllamaChat(settings.ollama_chat_model, settings.ollama_host)
