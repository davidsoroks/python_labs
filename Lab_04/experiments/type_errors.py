"""Навмисні помилки типів. Перевірка: mypy experiments/type_errors.py."""

from book_catalog.models import Author, Book
from book_catalog.repositories import InMemoryRepository

book_id: int = "1"


def total_pages() -> int:
    return "304"


books = InMemoryRepository[Book]()
books.add(Author(1, "Іван Багряний"))
