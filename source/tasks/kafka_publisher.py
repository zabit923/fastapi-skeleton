# from dishka.integrations.taskiq import inject, FromDishka
#
# from source.api.interactors.kafka.publisher import KafkaPublisherInteractor
# from source.schemas.pydantic.kafka import KafkaPayload
# from source.config.logging import logger
#
#
# @inject
# async def example_kafka_publisher(
#     interactor: FromDishka[KafkaPublisherInteractor],
#     payload: KafkaPayload,
#     topic: str,
# ) -> None:
#     logger.info("[KAFKA PUBLISHER] public from ... to ...")
#     await interactor.public_user_id_to_product(
#         payload=payload,
#         topic=topic,
#     )
