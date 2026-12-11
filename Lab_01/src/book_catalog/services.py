"""Бізнес-логіка обліку книг."""

from book_catalog.exceptions import DuplicateBookError
from book_catalog.models import Book


def add_book(books: list[Book], book: Book) -> None:
    if book in books:
        raise DuplicateBookError(f"Книга вже є в каталозі: {book.label}")
    books.append(book)


def find_by_author(books: list[Book], author: str) -> list[Book]:
    query = author.strip().casefold()
    return [book for book in books if query in book.author.casefold()]


def filter_by_year(books: list[Book], start: int, end: int) -> list[Book]:
    return [book for book in books if start <= book.year <= end]


def search(
    books: list[Book],
    *,
    author: str = "",
    title: str = "",
    min_pages: int = 0,
) -> list[Book]:
    """Пошук за декількома критеріями одночасно."""
    return [
        book
        for book in find_by_author(books, author)
        if title.strip().casefold() in book.title.casefold() and book.pages >= min_pages
    ]


def find_largest_book(books: list[Book]) -> Book | None:
    return max(books, key=lambda book: book.pages, default=None)


def calculate_average_pages(books: list[Book]) -> float:
    if not books:
        return 0.0
    return sum(book.pages for book in books) / len(books)


def sort_by_year(books: list[Book]) -> list[Book]:
    return sorted(books, key=lambda book: (book.year, book.title))
