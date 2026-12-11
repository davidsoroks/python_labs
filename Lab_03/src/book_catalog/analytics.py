"""Агрегація потоку за один прохід."""

from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from itertools import accumulate, groupby, pairwise

from book_catalog.models import BookRecord


@dataclass
class CatalogStatistics:
    count: int = 0
    total_pages: int = 0
    largest: BookRecord | None = None
    authors: Counter[str] = field(default_factory=Counter)

    @property
    def average_pages(self) -> float:
        return self.total_pages / self.count if self.count else 0.0


def calculate_statistics(books: Iterable[BookRecord]) -> CatalogStatistics:
    stats = CatalogStatistics()
    for book in books:
        stats.count += 1
        stats.total_pages += book.pages
        stats.authors[book.author] += 1
        if stats.largest is None or book.pages > stats.largest.pages:
            stats.largest = book
    return stats


def running_average(books: Iterable[BookRecord]) -> Iterator[float]:
    """Streaming average: середнє після кожного наступного запису."""
    totals = accumulate(book.pages for book in books)
    for index, total in enumerate(totals, start=1):
        yield total / index


def page_differences(books: Iterable[BookRecord]) -> Iterator[int]:
    for previous, current in pairwise(book.pages for book in books):
        yield current - previous


def count_by_decade(books: Iterable[BookRecord]) -> Iterator[tuple[int, int]]:
    """groupby об'єднує лише сусідні елементи, тому роки спершу сортуються."""
    years = sorted(book.year for book in books)
    for decade, group in groupby(years, key=lambda year: year // 10 * 10):
        yield decade, sum(1 for _ in group)
