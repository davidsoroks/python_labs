"""Агрегація та підсумкова статистика."""

from collections import Counter
from collections.abc import Iterable
from typing import Any

from book_catalog.data import BookRecord
from book_catalog.processors import get_unique_authors, group_by_author


def average_pages(*books: BookRecord) -> float:
    if not books:
        return 0.0
    return sum(book["pages"] for book in books) / len(books)


def find_largest(books: Iterable[BookRecord]) -> BookRecord | None:
    return max(books, key=lambda book: book["pages"], default=None)


def pages_range(books: list[BookRecord]) -> tuple[int, int]:
    """Повертає незмінну пару (мінімум, максимум)."""
    pages = [book["pages"] for book in books]
    return min(pages), max(pages)


def count_genres(books: Iterable[BookRecord]) -> Counter[str]:
    return Counter(book["genre"] for book in books)


def average_by_author(books: Iterable[BookRecord]) -> dict[str, float]:
    return {
        author: average_pages(*items)
        for author, items in group_by_author(books).items()
    }


def build_summary(books: list[BookRecord], **metadata: Any) -> dict[str, Any]:
    largest = find_largest(books)
    return {
        "total": len(books),
        "authors": len(get_unique_authors(books)),
        "average_pages": round(average_pages(*books), 2),
        "largest": largest["title"] if largest else None,
        "genres": dict(count_genres(books)),
        **metadata,
    }
