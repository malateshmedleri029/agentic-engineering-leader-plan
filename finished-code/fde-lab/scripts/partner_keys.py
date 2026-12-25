import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

for name in sys.argv[1:]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    secret, shared = Path(f"keys/{name}/private.pem"), Path(f"keys/partners/{name}.pem")
    for file in (secret, shared):
        file.parent.mkdir(parents=True, exist_ok=True)
    secret.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    secret.chmod(0o600)
    shared.write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    print(f"{name}: keep {secret} to yourself. Give {shared} to your partners.")
