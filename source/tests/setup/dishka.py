from fastapi import FastAPI
from dishka.integrations.fastapi import setup_dishka

from source.config.settings import settings
from source.tests.fake_ioc import make_fake_container


def setup_test_app(app: FastAPI) -> None:
    container = make_fake_container(settings=settings)
    setup_dishka(container=container, app=app)
