from taskiq import AsyncBroker

from source.schemas.pydantic.kafka import KafkaPayload


class TaskManager:
    def __init__(
        self,
        broker: AsyncBroker,
    ):
        self._broker = broker

    async def example(
        self,
        message: KafkaPayload,
    ) -> None:
        if update_task := self._broker.find_task(task_name="example_task"):
            await update_task.kiq(
                user_data=message,
            )
