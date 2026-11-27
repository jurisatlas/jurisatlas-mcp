# JurisAtlas Unified MCP Server — Streamable HTTP Container (Live Pasteable https://.../mcp)
FROM python:3.12-slim

# Copy official Astral uv binary (fast, reproducible installs without curl|sh)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

ENV PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    JURISATLAS_COUNTRIES=all \
    JURISATLAS_TRANSPORT=streamable-http \
    JURISATLAS_HOST=0.0.0.0 \
    JURISATLAS_HTTP_PATH=/mcp \
    PORT=8000

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY src ./src

RUN uv pip install --system --no-cache . \
    && adduser --disabled-password --gecos "" jurisatlas \
    && chown -R jurisatlas:jurisatlas /app

USER jurisatlas

EXPOSE 8000

CMD ["sh", "-c", "exec jurisatlas-mcp --transport streamable-http --host 0.0.0.0 --port ${PORT:-8000} --path ${JURISATLAS_HTTP_PATH:-/mcp} --countries \"${JURISATLAS_COUNTRIES:-all}\""]
