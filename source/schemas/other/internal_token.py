from dataclasses import dataclass

from source.types.model_id_uuid import ModelIdUuidType


@dataclass(slots=True, frozen=True)
class UserForToken:
    user_id: ModelIdUuidType
    subsribe: str

    def __getitem__(self, item):
        return getattr(self, item)


@dataclass(slots=True, frozen=True)
class UserAuthData:
    user_id: ModelIdUuidType
    token: str

    def __getitem__(self, item):
        return getattr(self, item)
