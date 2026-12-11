"""Асинхронне отримання книги із зовнішнього каталогу."""

import asyncio
from typing import Any, Protocol

from book_catalog.exceptions import ExternalCatalogError
from book_catalog.models import Book, ProcessingConfig
from book_catalog.validators import parse_book


class CatalogClient(Protocol):
    async def fetch(self, isbn: str) -> dict[str, Any]: ...


class ExternalCatalog:
    """Повторює запит після мережевого збою; помилки даних не повторює."""

    def __init__(
        self, client: CatalogClient, rules: ProcessingConfig, attempts: int = 3
    ) -> None:
        self._client = client
        self._rules = rules
        self._attempts = attempts

    async def get_book(self, isbn: str) -> Book:
        for attempt in range(1, self._attempts + 1):
            try:
                data = await self._client.fetch(isbn)
            except ConnectionError as error:
                if attempt == self._attempts:
                    raise ExternalCatalogError(f"Каталог недоступний: {isbn}") from (
                        error
                    )
                await asyncio.sleep(0.1 * attempt)
            else:
                return parse_book(data, record_number=1, rules=self._rules)
        raise ValueError("Кількість спроб має бути додатною")
