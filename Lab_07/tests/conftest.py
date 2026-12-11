"""Кожен тест працює з власною тимчасовою базою, створеною міграціями."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine

from book_catalog.database import make_engine, make_session_factory
from book_catalog.migrate import upgrade
from book_catalog.services import LibraryService, NewBook


@pytest.fixture
def database(tmp_path: Path) -> Path:
    path = tmp_path / "test.db"
    upgrade(f"sqlite:///{path.as_posix()}")
    return path


@pytest.fixture
def engine(database: Path) -> Iterator[Engine]:
    engine = make_engine(f"sqlite:///{database.as_posix()}")
    yield engine
    engine.dispose()


@pytest.fixture
def service(engine: Engine) -> LibraryService:
    return LibraryService(make_session_factory(engine))


@pytest.fixture
def library(service: LibraryService) -> LibraryService:
    """База з двома авторами та трьома книгами."""
    service.add_author_with_books(
        "Іван Багряний",
        [NewBook("Тигролови", 1944, 304), NewBook("Сад Гетсиманський", 1950, 512)],
    )
    service.add_author_with_books("Сергій Жадан", [NewBook("Інтернат", 2017, 336)])
    return service
