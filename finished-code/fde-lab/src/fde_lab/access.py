import os
from pathlib import Path
from typing import Any

import jwt
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import AnyHttpUrl

ISSUER = os.environ.get("HUB_ISSUER", "https://login.example.com")
AUDIENCE = os.environ.get("HUB_URL", "http://localhost:8080/mcp")
KEY_FILE = Path(os.environ.get("HUB_PUBLIC_KEY", "keys/public.pem"))


class Checker:
    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            claims = jwt.decode(token, KEY_FILE.read_text(), algorithms=["RS256"], audience=AUDIENCE, issuer=ISSUER,
                                options={"require": ["exp", "iss", "aud", "sub"]})
        except (jwt.InvalidTokenError, OSError):
            return None
        return AccessToken(token=token, client_id=claims.get("client_id", "unknown"), subject=claims["sub"],
                           scopes=claims.get("scope", "").split(), expires_at=claims["exp"], resource=AUDIENCE)


def options() -> dict[str, Any]:
    return {"token_verifier": Checker(), "auth": AuthSettings(
        issuer_url=AnyHttpUrl(ISSUER), resource_server_url=AnyHttpUrl(AUDIENCE),
        validate_token_resource=True, required_scopes=["claims.read"])}


def person(scope: str) -> str:
    """Who is calling, after checking that they may do this."""
    token = get_access_token()
    if token is None:
        local = os.environ.get("HUB_USER")  # only for a server that you start yourself, on your own computer
        if local:
            return local
        raise ToolError("Sign in first.")
    if scope not in token.scopes:
        raise ToolError(f"This needs the scope {scope}. Ask the user to grant it.")
    return token.subject or ""
