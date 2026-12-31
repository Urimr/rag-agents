"""Integration tests use their own database (rag_test), never the real one."""
from pathlib import Path

import psycopg
import pytest

from rag_agents.config import get_settings

MIGRATIONS = Path(__file__).resolve().parents[2] / "migrations"


@pytest.fixture(scope="session")
def test_database_url() -> str:
    base = get_settings().database_url
    admin_url = base.rsplit("/", 1)[0] + "/postgres"
    test_url = base.rsplit("/", 1)[0] + "/rag_test"
    with psycopg.connect(admin_url, autocommit=True) as admin:
        exists = admin.execute("SELECT 1 FROM pg_database WHERE datname='rag_test'").fetchone()
        if not exists:
            admin.execute("CREATE DATABASE rag_test")
    with psycopg.connect(test_url, autocommit=True) as conn:
        for sql in sorted(MIGRATIONS.glob("*.sql")):
            conn.execute(sql.read_text())
    return test_url
