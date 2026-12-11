"""Клієнт для запущеного API: послідовні та паралельні запити."""

import asyncio
from time import perf_counter

from book_catalog.client import CatalogClient
from book_catalog.config import ClientSettings

LATENCY = 0.1


class SlowClient(CatalogClient):
    """Додає до кожного запиту штучну мережеву затримку 100 мс."""

    async def get_json(self, path: str) -> object:
        async with self._semaphore:
            await asyncio.sleep(LATENCY)
        return await super().get_json(path)


async def run() -> None:
    author_ids = [1, 2, 3, 1, 2, 3, 99]
    print(f"Запитів: {len(author_ids)}, штучна затримка {LATENCY * 1000:.0f} мс")
    for concurrency in (1, 3, 7):
        settings = ClientSettings(concurrency=concurrency)
        async with SlowClient(settings) as client:
            start = perf_counter()
            results = await client.books_of_authors(author_ids)
            elapsed = perf_counter() - start
        print(f"Semaphore({concurrency}): {elapsed:.3f} с")
    for item in results[2:3] + results[-1:]:
        titles = [book["title"] for book in item.get("books", [])]
        print(f"  автор {item['author_id']}: {titles or item.get('error')}")


if __name__ == "__main__":
    asyncio.run(run())
