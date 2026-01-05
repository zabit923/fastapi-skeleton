from uuid6 import UUID
from starlette.requests import Request
from starlette.websockets import WebSocket
from fastapi import HTTPException
from jose import jwt, JWTError

from source.config.settings import settings
from source.config.logging import logger
from source.schemas.other.internal_token import UserAuthData


def verify_internal_token(token: str):
    try:
        payload = jwt.decode(
            token=token,
            key=settings.jwt_token.public_key,
            algorithms=["RS256"],
            audience="internal",
            issuer="auth-service",
        )
    except JWTError as e:
        log_txt = f"invalib internal token, error: {e}"
        logger.debug(log_txt)
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    return payload


async def get_websocket_headers_data(
    websocket: WebSocket,
) -> UserAuthData:
    x_internal_token = websocket.headers.get("x-internal-token")
    x_user_id = websocket.headers.get("x-user-id")

    if not x_internal_token or not x_user_id:
        raise HTTPException(
            status_code=401,
            detail="Auth missing",
        )
    try:
        user_id = UUID(x_user_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid user_id format",
        )

    return UserAuthData(
        user_id=user_id,
        token=x_internal_token,
    )


async def get_request_headers_data(
    request: Request,
) -> UserAuthData:
    x_internal_token = request.headers.get("x-internal-token")
    x_user_id = request.headers.get("x-user-id")

    if not x_internal_token or not x_user_id:
        raise HTTPException(
            status_code=401,
            detail="Auth missing",
        )
    try:
        user_id = UUID(x_user_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid user_id format",
        )

    return UserAuthData(
        user_id=user_id,
        token=x_internal_token,
    )
