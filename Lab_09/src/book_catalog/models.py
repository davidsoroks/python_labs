"""Каталог книг із номером версії для інвалідації кешу."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Book:
    title: str
    author: str
    year: int
    pages: int


@dataclass
class Catalog:
    books: list[Book] = field(default_factory=list)
    version: int = 0

    def add(self, book: Book) -> None:
        self.books.append(book)
        self.version += 1  # попередні ключі кешу стають неактуальними
