from fastmcp import FastMCP
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.services.health import require_database

mcp = FastMCP("personal-assistant")


@mcp.tool(description="Check that the server answers.")
def ping() -> str:
    return "pong"


@mcp.custom_route("/health", methods=["GET"])
async def report_health(request: Request) -> JSONResponse:
    await run_in_threadpool(require_database)
    return JSONResponse({"status": "ok"})


app = mcp.http_app(stateless_http=True)
