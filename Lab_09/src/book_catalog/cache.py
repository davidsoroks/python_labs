"""Кеш статистики автора з інвалідацією за версією каталогу."""

from functools import lru_cache

from book_catalog.analytics import find_by_author
from book_catalog.models import Catalog


class AuthorStatisticsCache:
    """Версія входить у ключ, тому після зміни каталогу буде cache miss."""

    def __init__(self, catalog: Catalog, maxsize: int = 128) -> None:
        self._catalog = catalog
        # кеш належить екземпляру, щоб не утримувати каталог глобально
        self._cached = lru_cache(maxsize=maxsize)(self._calculate)

    def _calculate(self, author: str, version: int) -> tuple[int, float]:
        books = find_by_author(self._catalog.books, author)
        total = sum(book.pages for book in books)
        return len(books), total / len(books) if books else 0.0

    def get(self, author: str) -> tuple[int, float]:
        return self._cached(author, self._catalog.version)

    def info(self) -> str:
        info = self._cached.cache_info()
        return f"hits={info.hits}, misses={info.misses}, currsize={info.currsize}"

    def clear(self) -> None:
        self._cached.cache_clear()
