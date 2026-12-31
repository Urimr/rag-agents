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
ollama pull llama3.2:3b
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

## Run everything in Docker (Windows, Mac, Linux)

Nothing to install except [Docker Desktop](https://www.docker.com/products/docker-desktop/).
On Windows, use PowerShell. Do not install Python or Ollama.

```bash
git clone https://github.com/Urimr/rag-agents.git
cd rag-agents
docker compose --profile app up -d --build     # db + ollama + models + api
docker compose --profile ingest run --rm ingest   # load files from docs/
curl http://127.0.0.1:8000/ready   # busy port? set API_PORT in .env
```

Ask a question (PowerShell: use `curl.exe`):

```bash
curl -s http://127.0.0.1:8000/chat -H "content-type: application/json" -d "{\"question\":\"¿Cuántos días de vacaciones tengo?\"}"
```

- First start downloads about 3 GB of models. Later starts are fast. Watch it: `docker compose logs -f ollama-init`.
- Models run on CPU inside Docker. Expect slow answers without a GPU.
- Different model: set `OLLAMA_CHAT_MODEL` in a `.env` file before `up`.
- Stop: `docker compose --profile app down`. Delete data and models too: add `-v`.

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
make test-int   # needs `make up`; uses its own rag_test database
make lint
```

## Notes

- Changing the embedding model changes the vector size: add a migration (`migrations/002_*.sql`) and re-run `make ingest`.
- Database port is bound to `127.0.0.1` only. Change the default password before any shared server.
- Full container mode: `docker compose --profile app up -d --build`.
- To scale: run several API containers behind a load balancer. The API holds no state.
