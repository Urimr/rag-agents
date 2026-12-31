import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from rag_agents.adapters.db.pgvector_repo import PgVectorRepository, create_pool
from rag_agents.adapters.llm.factory import build_chat_model, build_embedder
from rag_agents.agents.chat_agent import ChatAgent
from rag_agents.agents.search_agent import SearchAgent
from rag_agents.config import get_settings
from rag_agents.domain.errors import LLMError
from rag_agents.logging import setup_logging

log = logging.getLogger(__name__)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class AskResponse(BaseModel):
    answer: str
    sources: list[str]


def create_app(chat_agent: ChatAgent | None = None) -> FastAPI:
    """App factory. Tests pass a fake `chat_agent`; production builds the real one."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if chat_agent is not None:
            app.state.chat_agent = chat_agent
            app.state.repo = None
            yield
            return
        settings = get_settings()
        setup_logging(settings.log_level)
        pool = create_pool(settings.database_url, settings.db_pool_max)
        repo = PgVectorRepository(pool)
        searcher = SearchAgent(
            build_embedder(settings), repo, settings.top_k, settings.min_score
        )
        app.state.chat_agent = ChatAgent(build_chat_model(settings), searcher)
        app.state.repo = repo
        yield
        pool.close()

    app = FastAPI(title="RAG with two agents", version="0.1.0", lifespan=lifespan)

    @app.exception_handler(LLMError)
    async def llm_error_handler(_: Request, exc: LLMError) -> JSONResponse:
        log.error("LLM error: %s", exc)
        return JSONResponse(
            status_code=502, content={"detail": "The language model is unavailable."}
        )

    @app.post("/chat", response_model=AskResponse)
    def chat(body: AskRequest, request: Request) -> AskResponse:
        result = request.app.state.chat_agent.answer(body.question)
        return AskResponse(answer=result.text, sources=result.sources)

    @app.get("/health")
    def health() -> dict[str, bool]:
        return {"ok": True}

    @app.get("/ready")
    def ready(request: Request) -> JSONResponse:
        repo = request.app.state.repo
        ok = repo.ping() if repo is not None else True
        return JSONResponse(status_code=200 if ok else 503, content={"database": ok})

    return app
