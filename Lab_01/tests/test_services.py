import pytest

from book_catalog.exceptions import DuplicateBookError, ValidationError
from book_catalog.main import create_demo_books
from book_catalog.models import Book
from book_catalog.services import (
    add_book,
    calculate_average_pages,
    filter_by_year,
    find_by_author,
    find_largest_book,
    search,
    sort_by_year,
)
from book_catalog.validators import parse_pages, parse_text, parse_year


@pytest.fixture
def books() -> list[Book]:
    return create_demo_books()


def test_add_book_and_reject_duplicate(books: list[Book]) -> None:
    book = Book("Людина", "Ольга Кобилянська", 1894, 180)
    add_book(books, book)
    assert books[-1] == book
    with pytest.raises(DuplicateBookError):
        add_book(books, book)


def test_find_by_author_ignores_case(books: list[Book]) -> None:
    found = find_by_author(books, "  ЖАДАН ")
    assert [book.title for book in found] == ["Ворошиловград", "Інтернат"]


def test_filter_by_year_includes_bounds(books: list[Book]) -> None:
    found = filter_by_year(books, 1928, 1944)
    assert {book.title for book in found} == {"Місто", "Тигролови"}


def test_search_combines_criteria(books: list[Book]) -> None:
    found = search(books, author="багряний", min_pages=400)
    assert [book.title for book in found] == ["Сад Гетсиманський"]


def test_statistics(books: list[Book]) -> None:
    largest = find_largest_book(books)
    assert largest is not None and largest.pages == 512
    assert calculate_average_pages(books) == pytest.approx(335.0)
    assert sort_by_year(books)[0].title == "Кобзар"


def test_empty_catalog() -> None:
    assert find_largest_book([]) is None
    assert calculate_average_pages([]) == 0.0


def test_validators() -> None:
    assert parse_text("  Лісова   пісня ", "назва") == "Лісова пісня"
    assert parse_year("2010") == 2010
    for parser, value in ((parse_year, "999"), (parse_pages, "0"), (parse_pages, "x")):
        with pytest.raises(ValidationError):
            parser(value)
