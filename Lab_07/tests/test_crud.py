import pytest
from sqlalchemy.exc import IntegrityError

from book_catalog.exceptions import ConstraintError, NotFoundError
from book_catalog.services import LibraryService, NewBook


def test_author_crud(service: LibraryService) -> None:
    author = service.add_author("Леся Українка")
    assert service.get_author(author.id).name == "Леся Українка"
    assert service.rename_author(author.id, "Лариса Косач").name == "Лариса Косач"
    assert [a.name for a in service.list_authors()] == ["Лариса Косач"]
    service.delete_author(author.id)
    with pytest.raises(NotFoundError):
        service.get_author(author.id)


def test_create_and_read_book(service: LibraryService) -> None:
    author = service.add_author("Іван Франко")
    book = service.add_book(author.id, NewBook("Мойсей", 1905, 96, "9780306406157"))
    loaded = service.get_book(book.id)
    assert (loaded.title, loaded.isbn) == ("Мойсей", "9780306406157")
    assert loaded.author.name == "Іван Франко"


def test_update_book(library: LibraryService) -> None:
    library.update_book(1, pages=310, author_id=2)
    book = library.get_book(1)
    assert (book.pages, book.author.name) == (310, "Сергій Жадан")
    with pytest.raises(ValueError, match="rating"):
        library.update_book(1, rating=5)


def test_delete_book(library: LibraryService) -> None:
    library.delete_book(1)
    assert library.count() == 2
    with pytest.raises(NotFoundError):
        library.delete_book(1)


def test_author_books_relationship(library: LibraryService) -> None:
    titles = [book.title for book in library.books_of_author(1)]
    assert titles == ["Тигролови", "Сад Гетсиманський"]
    with pytest.raises(NotFoundError):
        library.books_of_author(99)


def test_deleting_author_cascades(library: LibraryService) -> None:
    library.delete_author(1)
    assert [book.title for book in library.search()] == ["Інтернат"]


@pytest.mark.parametrize(
    "book",
    [
        NewBook("  ", 2000, 100),
        NewBook("Рання", 1449, 100),
        NewBook("Пізня", 2101, 100),
        NewBook("Порожня", 2000, 0),
        NewBook("Інтернат", 2017, 336),
    ],
    ids=["title", "min-year", "max-year", "pages", "duplicate"],
)
def test_constraints(library: LibraryService, book: NewBook) -> None:
    with pytest.raises(ConstraintError) as info:
        library.add_book(2, book)
    assert isinstance(info.value.__cause__, IntegrityError)
    assert library.count() == 3


def test_isbn_is_unique_but_optional(library: LibraryService) -> None:
    library.update_book(1, isbn="9780306406157")
    with pytest.raises(ConstraintError):
        library.update_book(2, isbn="9780306406157")
    assert library.get_book(2).isbn is None
