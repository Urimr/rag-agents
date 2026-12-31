from fakes import FakeEmbedder, FakeRepo
from rag_agents.services.ingestion import IngestionService


def test_ingest_reads_supported_files_only(tmp_path):
    (tmp_path / "a.md").write_text("hola mundo", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("otro texto", encoding="utf-8")
    (tmp_path / "ignore.png").write_bytes(b"\x89PNG")

    repo = FakeRepo()
    stats = IngestionService(FakeEmbedder(), repo, 800, 100).ingest_directory(tmp_path)

    assert (stats.files, stats.chunks) == (2, 2)
    assert {c.source for c, _ in repo.stored} == {"a.md", "sub/b.txt"}


def test_rerun_replaces_instead_of_duplicating(tmp_path):
    (tmp_path / "a.md").write_text("hola", encoding="utf-8")
    repo = FakeRepo()
    service = IngestionService(FakeEmbedder(), repo, 800, 100)
    service.ingest_directory(tmp_path)
    service.ingest_directory(tmp_path)
    assert len(repo.stored) == 1
