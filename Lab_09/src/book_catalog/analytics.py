"""Baseline: послідовні реалізації на чистому Python."""

import math
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import accumulate

from book_catalog.models import Book

BASE_MINUTES = 1.5
FATIGUE = 0.3


@dataclass(frozen=True, slots=True)
class PageStatistics:
    count: int
    average: float
    minimum: int
    maximum: int
    std: float


def find_by_author(books: Iterable[Book], author: str) -> list[Book]:
    query = author.casefold()
    return [book for book in books if book.author.casefold() == query]


def filter_by_year(books: Iterable[Book], start: int, end: int) -> list[Book]:
    return [book for book in books if start <= book.year <= end]


def find_largest(books: Iterable[Book]) -> Book | None:
    return max(books, key=lambda book: book.pages, default=None)


def author_statistics(books: Iterable[Book]) -> dict[str, tuple[int, float]]:
    """Автор → (кількість книг, середня кількість сторінок)."""
    groups: defaultdict[str, list[int]] = defaultdict(list)
    for book in books:
        groups[book.author].append(book.pages)
    return {name: (len(p), sum(p) / len(p)) for name, p in groups.items()}


def page_statistics(pages: Sequence[int]) -> PageStatistics:
    if not pages:
        raise ValueError("Каталог порожній")
    count = len(pages)
    average = sum(pages) / count
    variance = sum((value - average) ** 2 for value in pages) / count
    return PageStatistics(count, average, min(pages), max(pages), math.sqrt(variance))


def page_minutes(page: int) -> float:
    """Час читання однієї сторінки: увага хвилеподібно змінюється."""
    return BASE_MINUTES * (1 + FATIGUE * math.sin(page / 40) ** 2)


def reading_minutes(pages: int) -> float:
    """CPU-bound операція: моделює читання книги сторінка за сторінкою."""
    total = 0.0
    for page in range(1, pages + 1):
        total += page_minutes(page)
    return total


def reading_sequential(pages: Sequence[int]) -> list[float]:
    return [reading_minutes(value) for value in pages]


def reading_prefix(pages: Sequence[int]) -> list[float]:
    """Кращий алгоритм на чистому Python: таблиця накопичених сум."""
    table = list(accumulate(map(page_minutes, range(1, max(pages) + 1)), initial=0.0))
    return [table[value] for value in pages]
