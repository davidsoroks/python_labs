"""Пошук, фільтрація, сортування, групування та індексація книг."""

from collections import defaultdict
from collections.abc import Callable, Iterable
from typing import Any

from book_catalog.data import BookRecord
from book_catalog.decorators import log_operation

Predicate = Callable[[BookRecord], bool]
Step = Callable[[list[BookRecord]], list[BookRecord]]


def get_unique_authors(books: Iterable[BookRecord]) -> set[str]:
    return {book["author"] for book in books}


def create_isbn_index(books: Iterable[BookRecord]) -> dict[str, BookRecord]:
    return {book["isbn"]: book for book in books}


def find_linear(books: Iterable[BookRecord], isbn: str) -> BookRecord | None:
    for book in books:
        if book["isbn"] == isbn:
            return book
    return None


@log_operation("пошук за автором")
def find_by_author(books: Iterable[BookRecord], author: str) -> list[BookRecord]:
    query = author.casefold()
    return [book for book in books if query in book["author"].casefold()]


def create_pages_filter(minimum: int) -> Predicate:
    """Closure: повернута функція пам'ятає значення minimum."""

    def has_enough_pages(book: BookRecord) -> bool:
        return book["pages"] >= minimum

    return has_enough_pages


def create_year_filter(start: int, end: int) -> Predicate:
    return lambda book: start <= book["year"] <= end


@log_operation("фільтрація")
def filter_books(
    books: Iterable[BookRecord], *predicates: Predicate, **equals: Any
) -> list[BookRecord]:
    """Універсальний фільтр.

    *predicates — довільна кількість умов-функцій;
    **equals — точна рівність полів, наприклад genre="роман".
    """
    return [
        book
        for book in books
        if all(predicate(book) for predicate in predicates)
        and all(dict(book).get(field) == value for field, value in equals.items())
    ]


@log_operation("сортування")
def sort_books(
    books: Iterable[BookRecord], *fields: str, reverse: bool = False
) -> list[BookRecord]:
    keys = fields or ("title",)
    return sorted(
        books,
        key=lambda book: tuple(dict(book)[field] for field in keys),
        reverse=reverse,
    )


@log_operation("групування")
def group_by_author(books: Iterable[BookRecord]) -> dict[str, list[BookRecord]]:
    groups: defaultdict[str, list[BookRecord]] = defaultdict(list)
    for book in books:
        groups[book["author"]].append(book)
    return dict(groups)


def group_by_genre_and_century(
    books: Iterable[BookRecord],
) -> dict[str, dict[int, list[str]]]:
    """Вкладене групування: жанр → століття → назви."""
    groups: defaultdict[str, defaultdict[int, list[str]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for book in books:
        century = (book["year"] - 1) // 100 + 1
        groups[book["genre"]][century].append(book["title"])
    return {genre: dict(centuries) for genre, centuries in groups.items()}


def run_pipeline(books: list[BookRecord], *steps: Step) -> list[BookRecord]:
    """Послідовно застосовує кроки обробки."""
    result = books
    for step in steps:
        result = step(result)
    return result
