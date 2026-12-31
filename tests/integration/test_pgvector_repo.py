"""Needs the database: `make up`. Uses the real pgvector index."""
import pytest

from rag_agents.adapters.db.pgvector_repo import PgVectorRepository, create_pool
from rag_agents.config import get_settings
from rag_agents.domain.models import Chunk

pytestmark = pytest.mark.integration


def vec(first: float) -> list[float]:
    return [first] + [0.0] * 767


@pytest.fixture
def repo():
    pool = create_pool(get_settings().database_url, max_size=2)
    repo = PgVectorRepository(pool)
    repo.replace_all([])
    yield repo
    repo.replace_all([])
    pool.close()


def test_search_returns_nearest_first(repo):
    repo.replace_all(
        [
            (Chunk("a.md", "cerca"), vec(1.0)),
            (Chunk("b.md", "lejos"), [0.0, 1.0] + [0.0] * 766),
        ]
    )
    hits = repo.search(vec(1.0), k=2)
    assert [h.content for h in hits] == ["cerca", "lejos"]
    assert hits[0].score > hits[1].score


def test_replace_all_does_not_duplicate(repo):
    repo.replace_all([(Chunk("a.md", "x"), vec(1.0))])
    repo.replace_all([(Chunk("a.md", "x"), vec(1.0))])
    assert len(repo.search(vec(1.0), k=10)) == 1


def test_ping(repo):
    assert repo.ping() is True
