from source.api.dependency.auth.token_abs import InternalTokenSrv
from source.schemas.other.internal_token import UserForToken


class AuthCheck:
    def __init__(
        self,
        token_service: InternalTokenSrv,
    ):
        self._token_service = token_service

    async def __call__(
        self,
        token: str,
    ) -> UserForToken:
        return await self._token_service.decode(code_data=token)
