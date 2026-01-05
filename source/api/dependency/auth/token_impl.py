import asyncio
from dataclasses import asdict
from functools import partial

from source.errors.general import GeneralCustomError
from source.schemas.other.internal_token import UserForToken
from source.services.auth.fernet import decode_internal_token, encode_internal_token


class InternalTokenSrvImpl:
    async def encode(
        self,
        user_data: UserForToken,
    ) -> str:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            None, partial(encode_internal_token, asdict(user_data))
        )

    async def decode(
        self,
        code_data: str,
    ) -> UserForToken:
        loop = asyncio.get_running_loop()
        user_data_dict = await loop.run_in_executor(
            None, partial(decode_internal_token, code_data)
        )
        try:
            return UserForToken(**user_data_dict)
        except AttributeError:
            raise GeneralCustomError(
                text=f"Error in decode itnernal token, data: {user_data_dict}",
                error=None,
                model_name=None,
                model_id=None,
            )
