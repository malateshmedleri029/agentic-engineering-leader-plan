import os
from typing import Any, Protocol

import jwt


class Keys(Protocol):
    def get_signing_key_from_jwt(self, token: str) -> Any: ...


def issuer() -> str:
    return f"https://cognito-idp.{os.environ.get('AWS_REGION', 'us-east-1')}.amazonaws.com/{os.environ['POOL_ID']}"


def person(token: str, keys: Keys | None = None) -> str:
    """Who signed in? The answer comes from the login service's signature, and never from the prompt."""
    keys = keys or jwt.PyJWKClient(f"{issuer()}/.well-known/jwks.json")
    claims = jwt.decode(token, keys.get_signing_key_from_jwt(token).key, algorithms=["RS256"], issuer=issuer(),
                        options={"require": ["exp", "iss"], "verify_aud": False})  # Cognito's access tokens carry client_id, and no aud
    if claims.get("token_use") != "access" or claims.get("client_id") != os.environ["CLIENT_ID"]:
        raise jwt.InvalidTokenError("this token is for something else")
    return str(claims["username"])
