"""Repository Pattern: усі ORM-запити зібрано тут. Commit виконує UnitOfWork."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Generic, Literal, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from book_catalog.database import Base
from book_catalog.exceptions import NotFoundError
from book_catalog.models import Author, Book

T = TypeVar("T", bound=Base)
SortField = Literal["id", "title", "year", "pages"]


@dataclass(frozen=True, slots=True)
class BookFilter:
    author: str | None = None
    title: str | None = None
    year_from: int | None = None
    year_to: int | None = None


@dataclass(frozen=True, slots=True)
class AuthorStatistics:
    author: str
    books: int
    total_pages: int
    average_pages: float


class Repository(Generic[T]):
    model: type[T]

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, item: T) -> T:
        self.session.add(item)
        self.session.flush()  # одразу отримує id і перевіряє обмеження
        return item

    def get(self, item_id: int) -> T:
        item = self.session.get(self.model, item_id)
        if item is None:
            raise NotFoundError(f"{self.model.__name__} з id={item_id} не знайдено")
        return item

    def delete(self, item_id: int) -> None:
        self.session.delete(self.get(item_id))
        self.session.flush()


class AuthorRepository(Repository[Author]):
    model = Author

    def all(self) -> Sequence[Author]:
        return self.session.scalars(select(Author).order_by(Author.name)).all()

    def get_by_name(self, name: str) -> Author | None:
        return self.session.scalar(select(Author).where(Author.name == name))


class BookRepository(Repository[Book]):
    model = Book

    def search(
        self,
        criteria: BookFilter,
        *,
        sort: SortField = "id",
        descending: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Book]:
        statement = select(Book).join(Book.author)
        if criteria.author:
            statement = statement.where(
                func.casefold(Author.name).contains(
                    criteria.author.casefold(), autoescape=True
                )
            )
        if criteria.title:
            statement = statement.where(
                func.casefold(Book.title).contains(
                    criteria.title.casefold(), autoescape=True
                )
            )
        if criteria.year_from is not None:
            statement = statement.where(Book.year >= criteria.year_from)
        if criteria.year_to is not None:
            statement = statement.where(Book.year <= criteria.year_to)
        column = getattr(Book, sort)
        order = column.desc() if descending else column.asc()
        statement = statement.order_by(order, Book.id).limit(limit).offset(offset)
        return self.session.scalars(statement).all()

    def by_author(self, author_id: int) -> Sequence[Book]:
        statement = select(Book).where(Book.author_id == author_id).order_by(Book.year)
        return self.session.scalars(statement).all()

    def largest(self) -> Book | None:
        statement = select(Book).order_by(Book.pages.desc(), Book.id).limit(1)
        return self.session.scalar(statement)

    def average_pages(self) -> float:
        return float(self.session.scalar(select(func.avg(Book.pages))) or 0.0)

    def count(self) -> int:
        return self.session.scalar(select(func.count(Book.id))) or 0

    def author_statistics(self) -> list[AuthorStatistics]:
        statement = (
            select(
                Author.name,
                func.count(Book.id),
                func.sum(Book.pages),
                func.avg(Book.pages),
            )
            .join(Author.books)
            .group_by(Author.id)
            .order_by(func.count(Book.id).desc(), Author.name)
        )
        return [
            AuthorStatistics(name, count, total, round(average, 2))
            for name, count, total, average in self.session.execute(statement)
        ]
