# rag-agents

RAG with two agents on PostgreSQL (pgvector). Free local LLM (Ollama) by default. Claude is optional.

```
User -> FastAPI -> ChatAgent (agent 1) -> SearchAgent (agent 2, read-only) -> PostgreSQL
                        |                          |
                        +---- ChatModel port       +---- Embedder port
                              Ollama | Claude            Ollama
```

## Layers

| Folder | Job | Knows about |
|---|---|---|
| `domain/` | Models, errors, ports (interfaces) | nothing |
| `services/` | Chunking, ingestion | domain |
| `agents/` | ChatAgent, SearchAgent | domain |
| `adapters/` | Ollama, Claude, pgvector | domain + libraries |
| `api/`, `cli.py` | HTTP and command line | everything |

Rule: `domain`, `services` and `agents` never import Ollama, Anthropic or psycopg. That is why tests use fakes and a new LLM is one new adapter.

## Run

Needs: Docker, [Ollama](https://ollama.com/download), [uv](https://docs.astral.sh/uv/).

```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
make setup     # venv + dependencies + .env
make up        # PostgreSQL with pgvector
make ingest    # load files from docs/
make run       # API on http://127.0.0.1:8000  (docs at /docs)
```

```bash
curl -s localhost:8000/chat -H 'content-type: application/json' \
  -d '{"question":"¿Cuántos días de vacaciones tengo?"}'
```

## Use Claude

Your claude.ai account has no API access. Create a key at console.anthropic.com (paid per use), then in `.env`:

```
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=...
```

Embeddings stay on Ollama (Claude has none).

## Test

```bash
make test       # fast, no services needed
make test-int   # needs `make up`
make lint
```

## Notes

- Changing the embedding model changes the vector size: add a migration (`migrations/002_*.sql`) and re-run `make ingest`.
- Database port is bound to `127.0.0.1` only. Change the default password before any shared server.
- Full container mode: `docker compose --profile app up -d --build`.
- To scale: run several API containers behind a load balancer. The API holds no state.
