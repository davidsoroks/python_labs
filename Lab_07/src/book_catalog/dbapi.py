"""Робота з тією самою базою напряму через Python DB-API (sqlite3)."""

import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

from book_catalog.database import configure_sqlite

BookRow = tuple[str, int, int]

FIND_BY_AUTHOR = """
SELECT books.title, books.year, books.pages
FROM books
JOIN authors ON authors.id = books.author_id
WHERE authors.name = ?
ORDER BY books.year
"""


@contextmanager
def connect(path: Path | str) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(path)
    try:
        configure_sqlite(connection)
        yield connection
    finally:
        connection.close()


def find_by_author(connection: sqlite3.Connection, author: str) -> list[BookRow]:
    """Значення передається окремо від SQL, тому ін'єкція неможлива."""
    return connection.execute(FIND_BY_AUTHOR, (author,)).fetchall()


def find_by_author_unsafe(connection: sqlite3.Connection, author: str) -> list[BookRow]:
    """АНТИПРИКЛАД для звіту: рядок користувача стає частиною SQL."""
    query = FIND_BY_AUTHOR.replace("?", f"'{author}'")
    return connection.execute(query).fetchall()


def add_author_with_books(
    connection: sqlite3.Connection, name: str, books: Iterable[BookRow]
) -> int:
    """Явні commit і rollback."""
    cursor = connection.cursor()
    try:
        cursor.execute("INSERT INTO authors (name) VALUES (?)", (name,))
        author_id = cursor.lastrowid
        assert author_id is not None
        cursor.executemany(
            "INSERT INTO books (title, year, pages, author_id) VALUES (?, ?, ?, ?)",
            ((title, year, pages, author_id) for title, year, pages in books),
        )
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise
    return author_id


def schema(connection: sqlite3.Connection) -> list[str]:
    rows = connection.execute(
        "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL "
        "AND name NOT LIKE 'alembic%' ORDER BY rowid"
    )
    return [row[0] for row in rows]
