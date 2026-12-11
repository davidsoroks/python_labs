"""Стадія перетворення записів."""

from collections.abc import Iterable, Iterator

from book_catalog.models import BookRecord


def normalize_authors(books: Iterable[BookRecord]) -> Iterator[BookRecord]:
    for book in books:
        # capitalize для кожного слова, бо str.title() псує апостроф: Валер'Ян
        name = " ".join(part.capitalize() for part in book.author.split())
        yield book._replace(author=name)
