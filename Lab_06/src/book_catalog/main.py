"""Імпорт каталогу, пошук і експорт книг автора."""

import logging
from pathlib import Path

from book_catalog.catalog import CatalogService, classify_book
from book_catalog.config import load_config
from book_catalog.exceptions import ApplicationError
from book_catalog.exporters import get_exporter
from book_catalog.models import ImportStatistics
from book_catalog.repository import InMemoryBookRepository
from book_catalog.services import import_books


def run(config_path: Path, author: str) -> int:
    config = load_config(config_path)
    statistics = ImportStatistics()
    books = import_books(
        config.input_path, rules=config.processing, statistics=statistics
    )
    service = CatalogService(
        InMemoryBookRepository(books), get_exporter(config.output.path)
    )
    print(f"Імпортовано: {statistics.valid}, пропущено: {statistics.invalid}")
    for book in service.find_by_author(author):
        print(
            f"  {book.title}, {book.year}, {book.pages} ({classify_book(book.pages)})"
        )
    print(f"Середня кількість сторінок: {service.average_pages():.1f}")
    return service.export_author(author, config.output.path)


def main() -> None:
    logging.basicConfig(level=logging.ERROR)
    try:
        exported = run(Path("config.yaml"), "Багряний")
    except ApplicationError as error:
        print(f"Помилка: {error}")
        raise SystemExit(1) from error
    print(f"Експортовано книг: {exported}")


if __name__ == "__main__":
    main()
