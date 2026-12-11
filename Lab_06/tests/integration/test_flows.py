"""Декілька справжніх компонентів разом із файловою системою."""

import json
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from book_catalog import main as application
from book_catalog.catalog import CatalogService
from book_catalog.config import load_config
from book_catalog.exceptions import RecordValidationError
from book_catalog.exporters import JsonExporter
from book_catalog.external import ExternalCatalog
from book_catalog.logging_config import configure_logging
from book_catalog.models import Book, ImportStatistics, ProcessingConfig
from book_catalog.repository import InMemoryBookRepository
from book_catalog.services import import_books, run_import

pytestmark = pytest.mark.integration


def test_import_search_export(config_path: Path, tmp_path: Path) -> None:
    assert application.run(config_path, "Багряний") == 1
    data = json.loads((tmp_path / "out" / "books.json").read_text(encoding="utf-8"))
    assert [item["title"] for item in data] == ["Тигролови"]


def test_run_import_writes_errors_and_log(
    config_path: Path, tmp_path: Path, restore_logging: None
) -> None:
    config = load_config(config_path)
    configure_logging(config.logging)
    statistics, exported = run_import(config)
    assert (statistics.invalid, exported) == (1, 2)
    errors = (tmp_path / "out" / "errors.csv").read_text(encoding="utf-8")
    assert errors.splitlines()[1].startswith("2,year,")
    log = (tmp_path / "logs" / "app.log").read_text(encoding="utf-8")
    assert "Запис 2, поле year" in log


def test_strict_mode_stops_pipeline(catalog_csv: Path) -> None:
    statistics = ImportStatistics()
    strict = ProcessingConfig(1800, 2026, skip_invalid=False)
    with pytest.raises(RecordValidationError):
        list(import_books(catalog_csv, rules=strict, statistics=statistics))
    assert (statistics.total, statistics.valid) == (2, 1)


@pytest.mark.asyncio
async def test_external_book_is_added_and_exported(
    books: list[Book], rules: ProcessingConfig, tmp_path: Path
) -> None:
    client = AsyncMock()
    client.fetch.return_value = books[2].to_dict()
    service = CatalogService(InMemoryBookRepository(books[:2]), JsonExporter())
    service.add(await ExternalCatalog(client, rules).get_book(books[2].isbn))
    assert service.export_author("жадан", tmp_path / "books.json") == 1


def test_main_success(
    config_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(config_path.parent)
    application.main()
    assert "Експортовано книг: 1" in capsys.readouterr().out


def test_main_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as info:
        application.main()
    assert info.value.code == 1
