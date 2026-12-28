# Personal assistant

MCP server that stores one user's goals, tasks, plans and history. Python 3.13 on AWS Lambda with Aurora DSQL.

## Commands

```bash
uv sync
docker compose up -d                   # local Postgres
uv run alembic upgrade head
uv run pytest tests/path/test_file.py  # one test file
uv run pytest
uv run ruff check --fix .
uv run ruff format .
uv run mypy app
terraform -chdir=infra validate
```

Ruff, mypy and the tests for the change must pass before it is done.

## Rules

- Imports go one way: `entrypoints -> services -> models`. Services never import FastMCP or FastAPI.
- Tools hold no rules or queries. They call one service.
- Write integration tests only, no unit tests.
- Repeating a call must not create a duplicate.
- Calculate "today" and "overdue" in the user's time zone, not UTC.
- Code and commits are in English.
- A change that matters to whoever uses or operates the server adds a line under `Unreleased` in `CHANGELOG.md`.

## Aurora DSQL

Local Postgres does not show these limits:

- One schema change per migration, never mixed with data changes. Alembic runs in `AUTOCOMMIT`.
- Retry the whole transaction on SQLSTATE `40001`.
- No enum type: use `text` and check the values in code.
- `jsonb` cannot be indexed.

## Boundaries

- Never deploy, run `terraform apply` or migrate production.
- Never commit `.env`, secrets or Terraform state.
- Never store the content of work emails or meetings, only title, date and link.
- Ask before changing a technology, adding a table or defining MCP tools.
