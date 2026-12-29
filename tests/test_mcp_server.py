from collections.abc import Iterator
from typing import Any

import pytest
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport
from fastmcp.utilities.asgi_transport import StreamingASGITransport
from httpx2 import AsyncClient
from starlette.testclient import TestClient

from app.core.database import create_database_engine
from app.core.settings import settings
from app.entrypoints.mcp.server import app
from app.services import health

API_KEY = settings.api_key.get_secret_value()
AUTHORIZATION = {"Authorization": f"Bearer {API_KEY}"}
UNREACHABLE_DATABASE = "postgresql+psycopg://postgres@127.0.0.1:1/postgres"


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def http_client() -> Iterator[TestClient]:
    with TestClient(
        app, headers=AUTHORIZATION, raise_server_exceptions=False
    ) as client:
        yield client


def create_app_client(**options: Any) -> AsyncClient:
    return AsyncClient(transport=StreamingASGITransport(app), **options)


@pytest.mark.anyio
async def test_client_lists_and_calls_a_tool() -> None:
    transport = StreamableHttpTransport(
        "http://127.0.0.1/mcp",
        headers=AUTHORIZATION,
        httpx_client_factory=create_app_client,
    )

    async with app.router.lifespan_context(app), Client(transport) as client:
        tools = await client.list_tools()
        result = await client.call_tool("ping")

    assert [tool.name for tool in tools] == ["ping"]
    assert result.data == "pong"


def test_tool_call_needs_no_earlier_call(http_client: TestClient) -> None:
    response = http_client.post(
        "/mcp",
        headers={"Accept": "application/json, text/event-stream"},
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "ping", "arguments": {}},
        },
    )

    assert response.status_code == 200
    assert "pong" in response.text


def test_health_succeeds_when_the_database_answers(http_client: TestClient) -> None:
    assert http_client.get("/health").status_code == 200


def test_health_fails_when_the_database_is_down(
    http_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(health, "engine", create_database_engine(UNREACHABLE_DATABASE))

    assert http_client.get("/health").status_code == 500


@pytest.mark.parametrize("path", ["/mcp", "/health"])
@pytest.mark.parametrize(
    ("headers", "query"),
    [
        pytest.param({}, {}, id="no key"),
        pytest.param({"Authorization": "Bearer wrong"}, {}, id="wrong key"),
        pytest.param({}, {"api_key": API_KEY}, id="key in the URL"),
    ],
)
def test_request_without_the_key_is_rejected(
    path: str, headers: dict[str, str], query: dict[str, str]
) -> None:
    response = TestClient(app).post(path, headers=headers, params=query)

    assert response.status_code == 401
