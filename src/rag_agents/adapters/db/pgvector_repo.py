from collections.abc import Sequence

from pgvector.psycopg import register_vector
from psycopg_pool import ConnectionPool

from rag_agents.domain.models import Chunk, ScoredChunk


def create_pool(database_url: str, max_size: int = 10) -> ConnectionPool:
    pool = ConnectionPool(
        database_url,
        min_size=1,
        max_size=max_size,
        configure=register_vector,
        open=False,
    )
    pool.open(wait=True, timeout=10)
    return pool


class PgVectorRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def add_many(self, items: Sequence[tuple[Chunk, list[float]]]) -> None:
        with self._pool.connection() as conn:
            self._insert(conn, items)

    def replace_all(self, items: Sequence[tuple[Chunk, list[float]]]) -> None:
        """Swap the whole table in one transaction: readers never see a half-empty table."""
        with self._pool.connection() as conn:
            conn.execute("DELETE FROM chunks")
            self._insert(conn, items)

    def search(self, embedding: list[float], k: int) -> list[ScoredChunk]:
        with self._pool.connection() as conn:
            rows = conn.execute(
                "SELECT source, content, 1 - (embedding <=> %s::vector) AS score "
                "FROM chunks ORDER BY embedding <=> %s::vector LIMIT %s",
                (embedding, embedding, k),
            ).fetchall()
        return [ScoredChunk(source=r[0], content=r[1], score=float(r[2])) for r in rows]

    def ping(self) -> bool:
        try:
            with self._pool.connection() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception:
            return False

    @staticmethod
    def _insert(conn, items: Sequence[tuple[Chunk, list[float]]]) -> None:
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO chunks (source, content, embedding) VALUES (%s, %s, %s)",
                [(c.source, c.content, emb) for c, emb in items],
            )
