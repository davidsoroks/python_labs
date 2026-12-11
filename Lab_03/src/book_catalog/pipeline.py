"""Складання стадій у лінивий конвеєр."""

import json
from collections.abc import Iterable, Iterator
from itertools import chain, islice
from pathlib import Path

from book_catalog.filters import filter_books, validate_books
from book_catalog.models import BookRecord, StreamStats
from book_catalog.parsers import clean_lines, parse_rows
from book_catalog.readers import read_lines
from book_catalog.transformations import normalize_authors


def build_pipeline(
    *paths: Path,
    author: str | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    stats: StreamStats | None = None,
) -> Iterator[BookRecord]:
    """read → clean → parse → validate → filter → transform."""
    rows = chain.from_iterable(
        parse_rows(clean_lines(read_lines(path))) for path in paths
    )
    valid = validate_books(rows, stats)
    selected = filter_books(valid, author=author, year_from=year_from, year_to=year_to)
    return normalize_authors(selected)


def first_books_after(path: Path, year: int, count: int) -> list[BookRecord]:
    """Перші N книг, виданих після заданого року."""
    return list(islice(build_pipeline(path, year_from=year + 1), count))


def export_jsonl(books: Iterable[BookRecord], path: Path) -> int:
    """Потоковий експорт: один JSON-об'єкт на рядок."""
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8") as file:
        for book in books:
            count += 1
            file.write(json.dumps(book._asdict(), ensure_ascii=False) + "\n")
    return count
