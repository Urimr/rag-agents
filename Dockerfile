FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[claude]"

RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "rag_agents.api.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
