"""Command line: `rag-ingest [folder]` loads .md/.txt files into PostgreSQL."""
import argparse
from pathlib import Path

from rag_agents.adapters.db.pgvector_repo import PgVectorRepository, create_pool
from rag_agents.adapters.llm.factory import build_embedder
from rag_agents.config import get_settings
from rag_agents.logging import setup_logging
from rag_agents.services.ingestion import IngestionService


def main() -> None:
    parser = argparse.ArgumentParser(description="Load documents into the vector database")
    parser.add_argument("folder", nargs="?", type=Path, help="default: DOCS_DIR (docs/)")
    args = parser.parse_args()

    settings = get_settings()
    setup_logging(settings.log_level)
    folder = args.folder or settings.docs_dir

    pool = create_pool(settings.database_url, settings.db_pool_max)
    try:
        service = IngestionService(
            build_embedder(settings),
            PgVectorRepository(pool),
            settings.chunk_size,
            settings.chunk_overlap,
        )
        stats = service.ingest_directory(folder)
    finally:
        pool.close()
    print(f"{stats.files} files, {stats.chunks} chunks saved")


if __name__ == "__main__":
    main()
