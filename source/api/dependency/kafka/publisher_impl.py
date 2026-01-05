from faststream.kafka.fastapi import KafkaRouter
from pydantic import BaseModel

from source.schemas.pydantic.kafka import KafkaPayload
from source.config.logging import logger


class KafkaTopicSrvImpl:
    def __init__(
        self,
        kafka_router: KafkaRouter,
    ):
        self._broker = kafka_router.broker

    async def publish(
        self,
        msg: KafkaPayload | BaseModel,
        topic: str,
    ) -> None:
        if isinstance(msg, KafkaPayload):
            logger.info(
                f"[Kafka] Публикация в Kafka: entry_data='{msg.entry_data}' "
                f"correlation_id='{msg.correlation_id}', topic: {topic}"
            )
            await self._broker.publish(
                message=msg,
                topic=topic,
            )
        else:
            logger.info(
                f"[Kafka] Публикация в Kafka: message_type={type(msg).__name__}, "
                f"topic: {topic}"
            )
            await self._broker.publish(
                message=msg.model_dump(),
                topic=topic,
            )

    async def publish_list(
        self,
        msg_list: list,
        topic: str,
    ) -> None:
        await self._broker.publish(
            message=[msg.model_dump() for msg in msg_list],
            topic=topic,
        )
