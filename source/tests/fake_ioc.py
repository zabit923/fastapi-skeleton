from typing import AsyncGenerator
from unittest.mock import AsyncMock

import fakeredis.aioredis
from redis.asyncio import Redis
from botocore.client import BaseClient
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.graph import StateGraph
from dishka import Provider, Scope, provide, make_async_container, AsyncContainer
from openai import AsyncOpenAI
from taskiq import AsyncBroker
from faststream.kafka.fastapi import KafkaRouter
from elasticsearch import AsyncElasticsearch
from sqlalchemy.ext.asyncio import AsyncSession

from source.config.settings import Settings
from source.ioc import AppProvider


class FakeAppProvider(AppProvider):
    pass


class FakeRedisProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_redis(self) -> AsyncGenerator[Redis, None]:
        redis = await fakeredis.aioredis.FakeRedis()
        try:
            yield redis
        finally:
            await redis.close()


class FakeOpenAIProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_openai(self) -> ChatOpenAI:
        return AsyncMock(spec=ChatOpenAI)

    @provide(scope=Scope.APP)
    def provide_openai_client(self) -> AsyncOpenAI:
        return AsyncMock(spec=AsyncOpenAI)


class FakeCheckpointerProvider(Provider):
    @provide(scope=Scope.APP)
    def provide_checkpointer(self) -> InMemorySaver:
        return InMemorySaver()


class FakeBrokerProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_broker(self) -> AsyncGenerator[AsyncBroker, None]:
        broker = AsyncMock(spec=AsyncBroker)
        yield broker


class FakeKafkaProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_kafka(self) -> KafkaRouter:
        return AsyncMock(spec=KafkaRouter)


class FakeElasticProvider(Provider):
    @provide(scope=Scope.APP)
    async def provide_elastic(self) -> AsyncGenerator[AsyncElasticsearch, None]:
        client = AsyncMock(spec=AsyncElasticsearch)
        yield client


class FakeS3Provider(Provider):
    @provide(scope=Scope.APP)
    async def provide_s3_client(self) -> AsyncGenerator[BaseClient, None]:
        yield AsyncMock(spec=BaseClient)


class FakeSessionProvider(Provider):
    @provide(scope=Scope.APP)
    def provide_session_maker(self) -> AsyncMock:
        return AsyncMock()

    @provide(scope=Scope.REQUEST)
    async def provide_session(self) -> AsyncGenerator[AsyncSession, None]:
        session = AsyncMock(spec=AsyncSession)
        yield session


def make_fake_container(settings: Settings) -> AsyncContainer:
    providers = []
    providers.append(FakeAppProvider())
    providers.append(FakeRedisProvider())
    providers.append(FakeOpenAIProvider())
    providers.append(FakeCheckpointerProvider())
    providers.append(FakeBrokerProvider())
    providers.append(FakeKafkaProvider())
    providers.append(FakeElasticProvider())
    providers.append(FakeS3Provider())
    providers.append(FakeSessionProvider())

    container = make_async_container(*providers, context={Settings: settings})
    return container
