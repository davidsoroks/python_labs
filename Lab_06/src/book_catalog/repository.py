"""Сховище книг: контракт і реалізація в пам'яті."""

from collections.abc import Iterable
from typing import Protocol

from book_catalog.exceptions import DuplicateBookError
from book_catalog.models import Book


class BookRepository(Protocol):
    def add(self, book: Book) -> None: ...

    def all(self) -> list[Book]: ...


class InMemoryBookRepository:
    """Використовується і застосунком, і тестами як fake."""

    def __init__(self, books: Iterable[Book] = ()) -> None:
        self._books: dict[str, Book] = {}
        for book in books:
            self.add(book)

    def add(self, book: Book) -> None:
        if book.isbn in self._books:
            raise DuplicateBookError(f"ISBN {book.isbn} вже є в каталозі")
        self._books[book.isbn] = book

    def all(self) -> list[Book]:
        return list(self._books.values())
