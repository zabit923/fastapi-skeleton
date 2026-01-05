from typing import AsyncGenerator, AsyncIterable, AsyncIterator

import aioboto3
import redis.asyncio as aioredis
from botocore.client import BaseClient
from dishka import (
    AsyncContainer,
    Provider,
    Scope,
    from_context,
    make_async_container,
    provide,
)
from dishka.integrations.taskiq import TaskiqProvider
from elasticsearch import AsyncElasticsearch
from faststream.kafka.fastapi import KafkaRouter
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from taskiq import AsyncBroker

from source.api.dependency.auth.token_abs import InternalTokenSrv
from source.api.dependency.auth.token_impl import InternalTokenSrvImpl
from source.api.dependency.i18n.translation_manager_abc import TranslationManager
from source.api.dependency.i18n.translation_manager_impl import TranslationManagerImpl
from source.api.dependency.kafka.publisher_abs import KafkaTopicSrv
from source.api.dependency.kafka.publisher_impl import KafkaTopicSrvImpl
from source.api.dependency.file.file_save_aws import FileServiceImpl
from source.api.dependency.file.file_srv_abc import FileService
from source.api.interactors.auth.internal import AuthCheck
from source.api.interactors.kafka.publisher import KafkaPublisherInteractor
from source.common.commiter import Commiter
from source.config.settings import Settings, settings
from source.config.task_setup import create_broker
from source.db import db_helper
from source.db.sa_commiter import SACommiter
from source.errors.general import GeneralCustomError
from source.tasks.register import register_tasks


class AppProvider(Provider):
    config = from_context(provides=Settings, scope=Scope.APP)

    sa_commiter = provide(
        SACommiter,
        scope=Scope.REQUEST,
        provides=Commiter,
    )

    # Files
    file_service = provide(
        FileServiceImpl,
        scope=Scope.REQUEST,
        provides=FileService,
    )

    # auth
    token_service = provide(
        InternalTokenSrvImpl,
        scope=Scope.REQUEST,
        provides=InternalTokenSrv,
    )
    internal_auth = provide(
        AuthCheck,
        scope=Scope.REQUEST,
    )

    # Kafka
    kafka_service = provide(
        KafkaTopicSrvImpl,
        scope=Scope.REQUEST,
        provides=KafkaTopicSrv,
    )
    kafka_publisher_interactor = provide(
        KafkaPublisherInteractor,
        scope=Scope.REQUEST,
    )

    # i18n
    translation_manager = provide(
        TranslationManagerImpl,
        scope=Scope.REQUEST,
        provides=TranslationManager,
    )


class S3Provider(Provider):
    @provide(scope=Scope.APP)
    async def provide_s3_client(
        self,
        config: Settings,
    ) -> AsyncGenerator[BaseClient, None]:
        session = aioboto3.Session()
        s3_client = await session.client(
            "s3",
            endpoint_url=config.aws.endpoint_url,
            aws_access_key_id=config.aws.access_key,
            aws_secret_access_key=config.aws.secret_key,
        ).__aenter__()
        try:
            yield s3_client
        finally:
            await s3_client.__aexit__(None, None, None)


class SessionProvider(Provider):
    @provide(scope=Scope.APP)
    def provide_session_maker(self) -> async_sessionmaker[AsyncSession]:
        return db_helper.session_factory

    @provide(scope=Scope.REQUEST)
    async def provide_session(
        self,
        session_maker: async_sessionmaker[AsyncSession],
    ) -> AsyncIterable[AsyncSession,]:
        async with session_maker() as session:
            yield session


class RedisProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_redis(
        self,
        config: Settings,
    ) -> aioredis.Redis:
        url = config.worker.celery_broker_url
        return aioredis.from_url(url)

    @provide(scope=Scope.APP)
    def provide_openai_client(
        self,
        config: Settings,
    ) -> AsyncOpenAI:
        return AsyncOpenAI(api_key=config.openai.api_key.get_secret_value())

    @provide(scope=Scope.APP)
    def provide_checkpointer(self) -> InMemorySaver:
        return InMemorySaver()


class BrokerProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_broker(
        self,
        config: Settings,
    ) -> AsyncIterator[AsyncBroker]:
        broker = create_broker(config=config)
        register_tasks(broker=broker)
        await broker.startup()
        try:
            yield broker
        finally:
            await broker.shutdown()


class KafkaProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_kafka(
        self,
        config: Settings,
    ) -> KafkaRouter:
        try:
            kafka_router = KafkaRouter(
                bootstrap_servers=config.kafka.worker,
            )
            await kafka_router.broker.connect()
            return kafka_router
        except Exception:
            return KafkaRouter()


class ElasticProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_elastic(
        self,
        config: Settings,
    ) -> AsyncGenerator[AsyncElasticsearch, None]:
        if config.run.production:
            client = AsyncElasticsearch(
                hosts=[
                    f"http://{config.run.stack_name}_{config.elastic.elastic_host}:{config.elastic.elastic_port}"
                ]
            )
        else:
            client = AsyncElasticsearch(
                hosts=[
                    f"http://{config.elastic.elastic_host}:{config.elastic.elastic_port}"
                ]
            )
        try:
            yield client
        finally:
            await client.close()


def setup_di() -> AsyncContainer:
    providers = []
    providers.append(AppProvider())
    providers.append(TaskiqProvider())
    providers.append(BrokerProvider())
    providers.append(KafkaProvider())
    providers.append(RedisProvider())
    providers.append(SessionProvider())
    providers.append(ElasticProvider())
    providers.append(S3Provider())

    container = make_async_container(
        *providers,
        context={Settings: settings},
    )
    return container
