"""Спільні fixtures."""

import logging
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from book_catalog.generator import make_isbn
from book_catalog.models import Book, ProcessingConfig
from book_catalog.repository import InMemoryBookRepository

BookFactory = Callable[..., Book]


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Змінні середовища розробника не повинні впливати на тести."""
    monkeypatch.delenv("BOOK_CATALOG_LOG_LEVEL", raising=False)


@pytest.fixture
def rules() -> ProcessingConfig:
    return ProcessingConfig(min_year=1800, max_year=2026, skip_invalid=True)


@pytest.fixture
def book_factory() -> BookFactory:
    """Fixture factory: кожен виклик створює книгу з новим ISBN."""
    counter = iter(range(1, 1_000))

    def create(
        title: str = "Місто",
        author: str = "Валер'ян Підмогильний",
        year: int = 1928,
        pages: int = 296,
    ) -> Book:
        return Book(make_isbn(next(counter)), title, author, year, pages)

    return create


@pytest.fixture
def books(book_factory: BookFactory) -> list[Book]:
    return [
        book_factory("Тигролови", "Іван Багряний", 1944, 304),
        book_factory("Сад Гетсиманський", "Іван Багряний", 1950, 512),
        book_factory("Інтернат", "Сергій Жадан", 2017, 336),
    ]


@pytest.fixture
def repository(books: list[Book]) -> InMemoryBookRepository:
    return InMemoryBookRepository(books)


@pytest.fixture
def catalog_csv(tmp_path: Path) -> Path:
    path = tmp_path / "books.csv"
    path.write_text(
        "isbn,title,author,year,pages\n"
        f"{make_isbn(1)},Тигролови,Іван Багряний,1944,304\n"
        f"{make_isbn(2)},Без року,Іван Багряний,невідомо,100\n"
        f"{make_isbn(3)},Інтернат,Сергій Жадан,2017,336\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture
def config_path(tmp_path: Path, catalog_csv: Path) -> Path:
    path = tmp_path / "config.yaml"
    path.write_text(
        f"""schema_version: 1
input: {{path: "{catalog_csv.as_posix()}"}}
output:
  path: "{(tmp_path / "out" / "books.json").as_posix()}"
  errors_path: "{(tmp_path / "out" / "errors.csv").as_posix()}"
  backup: false
processing: {{min_year: 1800, max_year: 2026, skip_invalid: true}}
logging:
  level: INFO
  path: "{(tmp_path / "logs" / "app.log").as_posix()}"
  max_bytes: 100000
  backup_count: 1
""",
        encoding="utf-8",
    )
    return path


@pytest.fixture
def restore_logging() -> Iterator[None]:
    """Fixture із yield: повертає попередні handlers після тесту."""
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    yield
    for handler in root.handlers:
        if handler not in handlers:
            handler.close()
    root.handlers[:] = handlers
    root.setLevel(level)
