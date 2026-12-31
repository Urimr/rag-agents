class LLMError(Exception):
    """The language model or embedding service failed or is unreachable."""


class ConfigError(Exception):
    """Configuration is missing or invalid."""
