import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient, ASGITransport
from uuid6 import UUID

from source.db.db_helper import db_helper, test_db_helper
from source.db.models.base import Base
from source.db.sa_commiter import SACommiter
from source.main import create_app
from source.tests.setup.dishka import setup_test_app


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture(scope="session")
def event_loop():
    """
    Глобальный event loop для всех async тестов (API и unit).
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function", autouse=True)
async def setup_test_db() -> AsyncGenerator:
    """
    Fixture для настройки тестовой базы данных перед тестами и очистки после.

    Создает и удаляет все таблицы базы данных.
    """
    async with test_db_helper.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with test_db_helper.engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def async_client(app_with_test_db: FastAPI) -> AsyncClient:  # type: ignore
    """
    Fixture для создания асинхронного клиента HTTP с подключением к FastAPI приложению.

    Использует ASGITransport для взаимодействия с приложением.
    """

    transport = ASGITransport(app=app_with_test_db)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client  # type: ignore


@pytest_asyncio.fixture(scope="function")
async def test_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Fixture для создания тестовой сессии базы данных.

    Обеспечивает корректное закрытие сессии после использования.
    """

    async with test_db_helper.session_factory() as session:
        yield session

        await session.close()


@pytest_asyncio.fixture(scope="function")
async def app_with_test_db(test_db_session: AsyncSession) -> AsyncGenerator:
    """
    Подменяем зависимости приложения, включая Dishka.
    """
    app = create_app()

    setup_test_app(app)

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield test_db_session

    app.dependency_overrides[db_helper.session_getter] = override_get_db
    yield app

    app.dependency_overrides.clear()


@pytest.fixture
def headers() -> dict[str, str]:
    user_id = UUID("d290f1ee-6c54-4b01-90e6-d701748f0999")
    internal_token = (
        "gAAAAABoUqpY4g485E_xcuyfzFi5raotRT1ZyevTRn2g3F8yUeE6Uwlx-AIKu1iBU8I6wlgx1snF88onJPHgNkL2dgbDduFZd_"
        "4FAUWWJkRHXyABuCGrwoTKRbtrWVxTMbUQIHpsdkPQCyrTji8Iv6r2L6_gY7YS7xdUSfMoHVZXKrmqRvfv8WDmHIpJVh2m555egMmc7ci-"
        "v6kWx-FMTXAoGDb2jfY58zJwnh-ooUsH_eWcdGAIux_ABcNQnPCEmGHSEn42HBQj"
    )
    return {
        "accept": "application/json",
        "X-Internal-Token": internal_token,
        "X-User-Id": str(user_id),
        "x-locale": "ru",
    }


@pytest_asyncio.fixture
def commiter(
    test_db_session: AsyncSession,
) -> SACommiter:
    return SACommiter(session=test_db_session)
