import json
from typing import Any
from cryptography.fernet import Fernet

from source.config.settings import settings

FERNET_SECRET = settings.jwt_token.internal_secret


def encode_internal_token(data: dict[str, Any]) -> str:
    fernet = Fernet(FERNET_SECRET)
    json_data = json.dumps(data, default=str).encode()
    return fernet.encrypt(json_data).decode()


def decode_internal_token(token: str) -> dict[str, Any]:
    fernet = Fernet(FERNET_SECRET)
    json_data = fernet.decrypt(token.encode())
    return json.loads(json_data)
