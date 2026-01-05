from abc import ABC, abstractmethod
from typing import Literal

from elasticsearch import AsyncElasticsearch


IndexLiteral = Literal["items", "products"]


class ElasticBaseManager(ABC):
    def __init__(self, es_client: AsyncElasticsearch, index: IndexLiteral):
        self._es_client = es_client
        self._index = index

    @abstractmethod
    def _mappings(self) -> dict:
        ...

    async def _index_exists(self) -> bool:
        exists = await self._es_client.indices.exists(index=self._index)
        return bool(exists)

    async def _create_index(self) -> None:
        await self._es_client.indices.create(
            index=self._index,
            body={"mappings": self._mappings()},
        )

    async def _search_by_field(
        self, field: str, query: str, size: int = 1, fuzziness: str = "AUTO"
    ) -> list[dict]:
        if not await self._index_exists():
            await self._create_index()

        response = await self._es_client.search(
            index=self._index,
            body={
                "size": size,
                "query": {
                    "match": {
                        field: {
                            "query": query,
                            "fuzziness": fuzziness,
                        }
                    }
                },
            },
        )
        return [hit["_source"] for hit in response["hits"]["hits"]]
