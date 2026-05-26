FROM python:3.13-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-cache

COPY src ./src

WORKDIR /app/src
CMD ["uv", "run", "main.py", "--port", "8000", "--host", "0.0.0.0"]
