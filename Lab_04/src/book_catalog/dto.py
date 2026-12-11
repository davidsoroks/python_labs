"""Зовнішнє представлення книги та його перетворення."""

from typing import NotRequired, TypedDict

from book_catalog.models import Author, Book, ElectronicBook
from book_catalog.value_objects import PageCount, PublicationInfo


class BookPayload(TypedDict):
    id: int
    title: str
    author_id: int
    author: str
    year: int
    publisher: str
    pages: int
    file_format: NotRequired[str]


def book_from_payload(data: BookPayload) -> Book:
    """Фабрика: наявність file_format визначає підклас."""
    author = Author(data["author_id"], data["author"])
    publication = PublicationInfo(data["year"], data["publisher"])
    pages = PageCount(data["pages"])
    if "file_format" in data:
        return ElectronicBook(
            data["id"], data["title"], author, publication, pages, data["file_format"]
        )
    return Book(data["id"], data["title"], author, publication, pages)


def book_to_payload(book: Book) -> BookPayload:
    payload: BookPayload = {
        "id": book.id,
        "title": book.title,
        "author_id": book.author.id,
        "author": book.author.name,
        "year": book.year,
        "publisher": book.publication.publisher,
        "pages": book.pages.value,
    }
    if isinstance(book, ElectronicBook):
        payload["file_format"] = book.file_format
    return payload
