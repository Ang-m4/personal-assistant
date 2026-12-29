FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM public.ecr.aws/awsguru/aws-lambda-adapter:1.1.0 AS lambda-adapter

FROM python:3.13.18-slim AS base
WORKDIR /server

FROM base AS dependencies
COPY --from=uv /uv /usr/local/bin/
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --compile-bytecode

FROM base
COPY --from=lambda-adapter /lambda-adapter /opt/extensions/
COPY --from=dependencies /server/.venv .venv
COPY app app
ENV PATH="/server/.venv/bin:$PATH"
CMD ["uvicorn", "app.entrypoints.mcp.server:app", "--host", "0.0.0.0", "--port", "8080"]
