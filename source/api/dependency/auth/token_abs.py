from typing import Protocol

from source.schemas.other.internal_token import UserForToken


class InternalTokenSrv(Protocol):
    async def encode(
        self,
        user_data: UserForToken,
    ) -> str:
        raise NotImplementedError

    async def decode(
        self,
        code_data: str,
    ) -> UserForToken:
        raise NotImplementedError
