import sys
import time
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

folder = Path("keys")
private = folder / "private.pem"
if not private.exists():
    folder.mkdir(exist_ok=True)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                          serialization.NoEncryption()))
    private.chmod(0o600)
    (folder / "public.pem").write_bytes(key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))


def make(person: str, scope: str, minutes: int = 60, audience: str = "http://localhost:8080/mcp",
         issuer: str = "https://login.example.com") -> str:
    return jwt.encode({"sub": person, "scope": scope, "iss": issuer, "aud": audience, "client_id": "lab",
                       "exp": int(time.time()) + minutes * 60}, private.read_text(), algorithm="RS256")


if __name__ == "__main__":
    print(make(sys.argv[1], " ".join(sys.argv[2:])))
