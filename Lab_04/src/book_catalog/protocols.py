"""Вузькі інтерфейси, від яких залежать сервіси."""

from collections.abc import Iterable
from typing import Protocol, runtime_checkable

from book_catalog.models import Book


class HasId(Protocol):
    @property
    def id(self) -> int: ...


class BookSource(Protocol):
    """Сервісу пошуку достатньо вміти лише читати книги."""

    def all(self) -> list[Book]: ...


class BookStorage(BookSource, Protocol):
    """Сервісу реєстрації потрібно ще й додавати їх."""

    def add(self, item: Book) -> None: ...


@runtime_checkable
class Exporter(Protocol):
    def export(self, books: Iterable[Book]) -> str: ...


@runtime_checkable
class Notifier(Protocol):
    def notify(self, message: str) -> None: ...
