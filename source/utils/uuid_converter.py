from source.types.model_id_uuid import ModelIdUuidType


def convert_uuid_to_str(user_id: ModelIdUuidType) -> str:
    return str(user_id)
