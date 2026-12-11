"""Виправлена версія type_errors.py."""

from book_catalog.models import Author, Book
from book_catalog.repositories import InMemoryRepository
from book_catalog.value_objects import PageCount, PublicationInfo

book_id: int = 1


def total_pages() -> int:
    return 304


books = InMemoryRepository[Book]()
books.add(
    Book(
        book_id,
        "Тигролови",
        Author(1, "Іван Багряний"),
        PublicationInfo(1944, "Прометей"),
        PageCount(total_pages()),
    )
)
