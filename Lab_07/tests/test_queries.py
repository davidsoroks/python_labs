from pathlib import Path

import pytest

from book_catalog import dbapi
from book_catalog.repositories import BookFilter
from book_catalog.services import LibraryService


def test_search_is_case_insensitive_for_cyrillic(library: LibraryService) -> None:
    assert len(library.search(BookFilter(author="БАГРЯНИЙ"))) == 2
    assert len(library.search(BookFilter(author="багр", title="САД"))) == 1


def test_search_escapes_wildcards(library: LibraryService) -> None:
    assert library.search(BookFilter(title="%")) == []


def test_filter_by_year(library: LibraryService) -> None:
    assert [b.year for b in library.filter_by_year(1944, 1950)] == [1944, 1950]
    assert library.filter_by_year(1951, 2016) == []


def test_sorting_and_pagination(library: LibraryService) -> None:
    page = library.search(sort="pages", descending=True, limit=1, offset=1)
    assert [book.title for book in page] == ["Інтернат"]


def test_aggregates(library: LibraryService) -> None:
    largest = library.largest_book()
    assert largest is not None and largest.title == "Сад Гетсиманський"
    assert library.average_pages() == pytest.approx(384.0)
    first, second = library.author_statistics()
    assert (first.books, first.total_pages, first.average_pages) == (2, 816, 408.0)
    assert second.author == "Сергій Жадан"


def test_empty_database(service: LibraryService) -> None:
    assert service.largest_book() is None
    assert service.average_pages() == 0.0
    assert service.author_statistics() == []


def test_dbapi_parameterized_query(library: LibraryService, database: Path) -> None:
    attack = "x' OR '1'='1"
    with dbapi.connect(database) as connection:
        rows = dbapi.find_by_author(connection, "Іван Багряний")
        assert rows == [("Тигролови", 1944, 304), ("Сад Гетсиманський", 1950, 512)]
        assert dbapi.find_by_author(connection, attack) == []
        assert len(dbapi.find_by_author_unsafe(connection, attack)) == 3
