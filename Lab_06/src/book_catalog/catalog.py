"""Бізнес-логіка каталогу: пошук, статистика, звіт."""

from pathlib import Path

from book_catalog.exporters import Exporter
from book_catalog.models import Book
from book_catalog.repository import BookRepository


def classify_book(pages: int) -> str:
    """Категорія обсягу; використовується в експерименті з branch coverage."""
    if pages >= 500:
        return "велика"
    if pages >= 150:
        return "середня"
    return "мала"


class CatalogService:
    def __init__(self, repository: BookRepository, exporter: Exporter) -> None:
        self._repository = repository
        self._exporter = exporter

    def add(self, book: Book) -> None:
        self._repository.add(book)

    def find_by_author(self, author: str) -> list[Book]:
        query = author.strip().casefold()
        return [b for b in self._repository.all() if query in b.author.casefold()]

    def find_by_title(self, title: str) -> list[Book]:
        query = title.strip().casefold()
        return [b for b in self._repository.all() if query in b.title.casefold()]

    def filter_by_year(self, start: int, end: int) -> list[Book]:
        if start > end:
            raise ValueError("Початковий рік більший за кінцевий")
        return [b for b in self._repository.all() if start <= b.year <= end]

    def largest(self) -> Book | None:
        return max(self._repository.all(), key=lambda b: b.pages, default=None)

    def average_pages(self) -> float:
        books = self._repository.all()
        return sum(b.pages for b in books) / len(books) if books else 0.0

    def export_author(self, author: str, path: Path) -> int:
        """Порожній результат не експортується, щоб не затерти старий звіт."""
        books = self.find_by_author(author)
        return self._exporter.export(books, path) if books else 0
