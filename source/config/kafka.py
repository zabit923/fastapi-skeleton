from dishka.integrations.faststream import setup_dishka
from faststream import FastStream
from faststream.kafka.broker import KafkaBroker

from source.config.settings import settings
from source.ioc import setup_di
from source.api.routers.kafka import router_kafka


def create_worker() -> FastStream:
    container = setup_di()
    broker = KafkaBroker(
        bootstrap_servers=settings.kafka.worker,
        client_id=settings.kafka.client_id,
    )
    broker.include_router(router_kafka)
    faststream_app = FastStream(broker)
    setup_dishka(
        container=container,
        app=faststream_app,
        auto_inject=True,
    )

    return faststream_app


app = create_worker()
