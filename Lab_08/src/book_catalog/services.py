"""Сценарії роботи з каталогом; кожен метод виконується в одній транзакції."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session, sessionmaker

from book_catalog.models import Author, Book
from book_catalog.repositories import AuthorStatistics, BookFilter, SortField
from book_catalog.uow import UnitOfWork


@dataclass(frozen=True, slots=True)
class NewBook:
    title: str
    year: int
    pages: int
    isbn: str | None = None


class LibraryService:
    UPDATABLE = frozenset({"title", "year", "pages", "isbn", "author_id"})

    def __init__(self, factory: sessionmaker[Session]) -> None:
        self._factory = factory

    def _uow(self) -> UnitOfWork:
        return UnitOfWork(self._factory)

    # --- автори ---

    def add_author(self, name: str) -> Author:
        with self._uow() as uow:
            author = uow.authors.add(Author(name=name))
            uow.commit()
            return author

    def get_author(self, author_id: int) -> Author:
        with self._uow() as uow:
            return uow.authors.get(author_id)

    def list_authors(self) -> Sequence[Author]:
        with self._uow() as uow:
            return uow.authors.all()

    def rename_author(self, author_id: int, name: str) -> Author:
        with self._uow() as uow:
            author = uow.authors.get(author_id)
            author.name = name
            uow.commit()
            return author

    def delete_author(self, author_id: int) -> None:
        """Книги автора видаляє ON DELETE CASCADE."""
        with self._uow() as uow:
            uow.authors.delete(author_id)
            uow.commit()

    def add_author_with_books(self, name: str, books: Iterable[NewBook]) -> Author:
        """Автор і всі його книги зберігаються разом або не зберігаються взагалі."""
        with self._uow() as uow:
            author = uow.authors.add(Author(name=name))
            for book in books:
                uow.books.add(
                    Book(
                        title=book.title,
                        year=book.year,
                        pages=book.pages,
                        isbn=book.isbn,
                        author=author,
                    )
                )
            uow.commit()
            return author

    # --- книги ---

    def add_book(self, author_id: int, book: NewBook) -> Book:
        with self._uow() as uow:
            created = uow.books.add(
                Book(
                    title=book.title,
                    year=book.year,
                    pages=book.pages,
                    isbn=book.isbn,
                    author=uow.authors.get(author_id),
                )
            )
            uow.commit()
            return created

    def get_book(self, book_id: int) -> Book:
        with self._uow() as uow:
            return uow.books.get(book_id)

    def update_book(self, book_id: int, **changes: Any) -> Book:
        unknown = changes.keys() - self.UPDATABLE
        if unknown:
            raise ValueError(f"Невідомі поля: {', '.join(sorted(unknown))}")
        with self._uow() as uow:
            book = uow.books.get(book_id)
            if "author_id" in changes:
                book.author = uow.authors.get(changes.pop("author_id"))
            for field, value in changes.items():
                setattr(book, field, value)
            uow.commit()
            return book

    def delete_book(self, book_id: int) -> None:
        with self._uow() as uow:
            uow.books.delete(book_id)
            uow.commit()

    # --- пошук і статистика ---

    def search(
        self,
        criteria: BookFilter | None = None,
        *,
        sort: SortField = "id",
        descending: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Book]:
        with self._uow() as uow:
            return uow.books.search(
                criteria or BookFilter(),
                sort=sort,
                descending=descending,
                limit=limit,
                offset=offset,
            )

    def books_of_author(self, author_id: int) -> Sequence[Book]:
        with self._uow() as uow:
            uow.authors.get(author_id)
            return uow.books.by_author(author_id)

    def filter_by_year(self, start: int, end: int) -> Sequence[Book]:
        return self.search(BookFilter(year_from=start, year_to=end), sort="year")

    def largest_book(self) -> Book | None:
        with self._uow() as uow:
            return uow.books.largest()

    def average_pages(self) -> float:
        with self._uow() as uow:
            return uow.books.average_pages()

    def count(self) -> int:
        with self._uow() as uow:
            return uow.books.count()

    def author_statistics(self) -> list[AuthorStatistics]:
        with self._uow() as uow:
            return uow.books.author_statistics()
