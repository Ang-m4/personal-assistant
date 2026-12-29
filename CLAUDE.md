# Personal assistant

MCP server that stores one user's goals, tasks, plans and history. Python 3.13 on AWS Lambda with Aurora DSQL.

## Commands

```bash
uv sync
docker compose up -d                   # local Postgres
uv run alembic upgrade head
uv run uvicorn app.entrypoints.mcp.server:app  # local server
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
- Everything has its place. Before creating a file, choose its folder by what the file does, not by what uses it.
- Write integration tests only, no unit tests. Each test checks one behavior the system guarantees, through the service or tool that offers it. Test first what is most likely to fail and does the most damage, above all failures nobody would notice. Do not test code without logic of its own, and do not chase coverage.
- Repeating a call must not create a duplicate.
- Calculate "today" and "overdue" in the user's time zone, not UTC.
- Code and commits are in English.
- `CHANGELOG.md` follows [Keep a Changelog 2.0.0](https://keepachangelog.com/en/2.0.0/). Add a line under `Unreleased` only for a change that whoever uses or operates the server would notice. Say what changed in one short sentence, without implementation details. Development tooling and refactors stay out.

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
