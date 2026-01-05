from dataclasses import dataclass

from source.common.error import ApplicationError
from source.config.logging import logger
from source.types.model_id import ModelIdType
from source.types.model_id_uuid import ModelIdUuidType


@dataclass(eq=False)
class CustomDoesNotExist(ApplicationError):
    class_name: str
    model_id: ModelIdUuidType | ModelIdType | None = None

    @property
    def message(self):
        text = f"{self.class_name} does not exist with id: {self.model_id}"
        logger.warning(text)
        return text
