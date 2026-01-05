from source.api.dependency.kafka.publisher_abs import KafkaTopicSrv
from source.schemas.pydantic.kafka import KafkaPayload


class KafkaPublisherInteractor:
    def __init__(
        self,
        kafka_service: KafkaTopicSrv,
    ):
        self._kafka_service = kafka_service

    async def example_public(
        self,
        topic: str,
        payload: KafkaPayload,
    ) -> None:
        await self._kafka_service.publish(
            topic=topic,
            msg=payload,
        )
