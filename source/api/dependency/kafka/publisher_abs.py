from typing import Protocol

from source.schemas.pydantic.kafka import KafkaPayload


class KafkaTopicSrv(Protocol):
    async def publish(
        self,
        msg: KafkaPayload,
        topic: str,
    ) -> None:
        raise NotImplementedError

    async def publish_list(
        self,
        msg_list: list,
        topic: str,
    ) -> None:
        raise NotImplementedError
