"""Стадії валідації та фільтрації."""

from collections.abc import Callable, Iterable, Iterator
from datetime import date
from typing import TypeVar

from book_catalog.models import BookRecord, StreamStats

T = TypeVar("T")
MIN_YEAR = 1450


def validate_books(
    rows: Iterable[dict[str, str]], stats: StreamStats | None = None
) -> Iterator[BookRecord]:
    """Перетворює рядки на записи, пропускаючи й рахуючи некоректні."""
    stats = stats if stats is not None else StreamStats()
    max_year = date.today().year
    for row in rows:
        try:
            book = BookRecord(
                isbn=row["isbn"].strip(),
                title=row["title"].strip(),
                author=row["author"].strip(),
                year=int(row["year"]),
                pages=int(row["pages"]),
            )
        except (KeyError, TypeError, ValueError, AttributeError):
            stats.invalid += 1
            continue
        if (
            not (book.isbn and book.title and book.author)
            or not MIN_YEAR <= book.year <= max_year
            or book.pages <= 0
        ):
            stats.invalid += 1
            continue
        stats.valid += 1
        yield book


def filter_books(
    books: Iterable[BookRecord],
    *,
    author: str | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
) -> Iterator[BookRecord]:
    query = author.casefold() if author else None
    for book in books:
        if query is not None and query not in book.author.casefold():
            continue
        if year_from is not None and book.year < year_from:
            continue
        if year_to is not None and book.year > year_to:
            continue
        yield book


def find_first(items: Iterable[T], predicate: Callable[[T], bool]) -> T | None:
    """Зупиняє весь конвеєр, щойно знайдено перший збіг."""
    return next((item for item in items if predicate(item)), None)
