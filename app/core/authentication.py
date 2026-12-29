from hmac import compare_digest

from pydantic import SecretStr
from starlette.datastructures import Headers
from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Receive, Scope, Send


class ApiKeyMiddleware:
    def __init__(self, app: ASGIApp, api_key: SecretStr) -> None:
        self.app = app
        self.expected_authorization = f"Bearer {api_key.get_secret_value()}".encode()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and not self.is_authorized(Headers(scope=scope)):
            response = PlainTextResponse(
                "Unauthorized",
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"},
            )
            await response(scope, receive, send)
            return
        await self.app(scope, receive, send)

    def is_authorized(self, headers: Headers) -> bool:
        authorization = headers.get("Authorization", "").encode()
        return compare_digest(authorization, self.expected_authorization)
