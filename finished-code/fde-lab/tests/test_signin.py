import time
from types import SimpleNamespace
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from fde_lab import signin

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
KEYS: Any = SimpleNamespace(get_signing_key_from_jwt=lambda token: SimpleNamespace(key=KEY.public_key()))


@pytest.fixture(autouse=True)
def pool(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("POOL_ID", "us-east-1_lab")
    monkeypatch.setenv("CLIENT_ID", "app-1")
    monkeypatch.setenv("AWS_REGION", "us-east-1")


def token(**change: Any) -> str:
    claims = {"username": "ana", "token_use": "access", "client_id": "app-1", "iss": signin.issuer(), "exp": int(time.time()) + 60}
    return jwt.encode(claims | change, KEY, algorithm="RS256")


def test_a_real_token_names_the_person() -> None:
    assert signin.person(token(), KEYS) == "ana"


@pytest.mark.parametrize("change", [{"exp": 1}, {"iss": "https://evil.example"}, {"client_id": "other-app"}, {"token_use": "id"}])
def test_other_tokens_are_refused(change: dict[str, Any]) -> None:
    with pytest.raises(jwt.InvalidTokenError):
        signin.person(token(**change), KEYS)
