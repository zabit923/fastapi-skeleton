# from dishka import FromDishka
#
# from dishka.integrations.taskiq import inject
# from source.schemas.pydantic.kafka import KafkaPayload
#
#
# @inject
# async def example_task(
#     interactor: FromDishka[AbstractInteractor],
#     data: KafkaPayload,
# ) -> None:
#     await interactor.execute(data=data)
