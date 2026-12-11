import sqlite3
from pathlib import Path

import pytest

from book_catalog import dbapi
from book_catalog.exceptions import ConstraintError
from book_catalog.services import LibraryService, NewBook


def test_author_with_books_is_committed(library: LibraryService) -> None:
    assert len(library.list_authors()) == 2
    assert library.count() == 3


def test_invalid_book_rolls_back_everything(library: LibraryService) -> None:
    with pytest.raises(ConstraintError):
        library.add_author_with_books(
            "Леся Українка",
            [NewBook("Лісова пісня", 1912, 160), NewBook("Бояриня", 1914, -1)],
        )
    assert "Леся Українка" not in [a.name for a in library.list_authors()]
    assert library.count() == 3


def test_dbapi_commit_and_rollback(service: LibraryService, database: Path) -> None:
    with dbapi.connect(database) as connection:
        dbapi.add_author_with_books(connection, "Іван Франко", [("Мойсей", 1905, 96)])
        with pytest.raises(sqlite3.IntegrityError):
            dbapi.add_author_with_books(
                connection,
                "Леся Українка",
                [("Бояриня", 1914, 80), ("Камінь", 1912, 0)],
            )
    assert [a.name for a in service.list_authors()] == ["Іван Франко"]
    assert service.count() == 1
