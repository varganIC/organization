FROM python:3.13-slim AS base

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | sh \
    && mv /root/.local/bin/uv /usr/local/bin/uv \
    && mv /root/.local/bin/uvx /usr/local/bin/uvx


WORKDIR /app
COPY pyproject.toml uv.lock* ./

RUN uv sync --no-cache --frozen --no-dev
COPY . .

CMD ["uv", "run", "uvicorn", "organization.main:app", "--host", "0.0.0.0", "--port", "8000"]
