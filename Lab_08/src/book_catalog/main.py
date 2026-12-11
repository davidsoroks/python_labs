"""Створення демонстраційної бази та запуск сервера."""

from pathlib import Path

import uvicorn

from book_catalog.database import (
    DEFAULT_URL,
    database_url,
    make_engine,
    make_session_factory,
)
from book_catalog.migrate import upgrade
from book_catalog.services import LibraryService, NewBook

DEMO = {
    "Тарас Шевченко": [NewBook("Кобзар", 1840, 114)],
    "Іван Багряний": [
        NewBook("Тигролови", 1944, 304),
        NewBook("Сад Гетсиманський", 1950, 512),
    ],
    "Сергій Жадан": [
        NewBook("Ворошиловград", 2010, 448),
        NewBook("Інтернат", 2017, 336),
    ],
}


def prepare_database(url: str) -> None:
    """Застосовує міграції та наповнює порожню базу."""
    if url == DEFAULT_URL:
        Path("data").mkdir(exist_ok=True)
    upgrade(url)
    engine = make_engine(url)
    service = LibraryService(make_session_factory(engine))
    if not service.list_authors():
        for author, books in DEMO.items():
            service.add_author_with_books(author, books)
    engine.dispose()


def main() -> None:
    prepare_database(database_url())
    uvicorn.run("book_catalog.api:app", host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
