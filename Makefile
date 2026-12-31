.PHONY: setup up down ingest run test test-int lint fmt

setup:
	uv venv --python 3.12 .venv
	uv pip install --python .venv/bin/python -e ".[dev,claude]"
	@test -f .env || cp .env.example .env

up:
	docker compose up -d --wait db

down:
	docker compose down

ingest:
	.venv/bin/rag-ingest

run:
	.venv/bin/uvicorn rag_agents.api.main:create_app --factory --host 127.0.0.1 --port 8000 --reload

test:
	.venv/bin/pytest -m "not integration"

test-int:
	.venv/bin/pytest -m integration

lint:
	.venv/bin/ruff check src tests

fmt:
	.venv/bin/ruff check --fix src tests
