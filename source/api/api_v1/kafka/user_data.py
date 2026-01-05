from fastapi import HTTPException
from dishka.integrations.faststream import FromDishka
from dishka.integrations.faststream import inject as faststream_inject
from faststream.kafka import KafkaRouter

from source.api.interactors.task.starter import TaskManager
from source.common.error import ApplicationError
from source.schemas.pydantic.kafka import KafkaPayload

router_kafka = KafkaRouter()


@router_kafka.subscriber(
    "example.example.example",
    group_id="example.example.example_group",
)
@faststream_inject
async def example_listener(
    message: KafkaPayload,
    manager: FromDishka[TaskManager],
):
    try:
        await manager.example(message=message)
    except ApplicationError as e:
        raise HTTPException(
            status_code=404,
            detail={"message": e.message},
        )
