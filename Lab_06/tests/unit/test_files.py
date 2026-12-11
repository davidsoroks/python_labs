"""Імпорт, експорт і context managers."""

import json
import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from book_catalog.exceptions import DataExportError, DataImportError
from book_catalog.exporters import get_exporter
from book_catalog.files import AtomicWriter, logged_operation
from book_catalog.models import Book, ImportStatistics, ProcessingConfig
from book_catalog.readers import get_importer
from book_catalog.services import import_books


@pytest.mark.parametrize("name", ["books.json", "books.jsonl"])
def test_export_and_import_round_trip(
    tmp_path: Path, books: list[Book], name: str
) -> None:
    path = tmp_path / name
    assert get_exporter(path).export(books, path) == 3
    assert list(get_importer(path).read(path)) == [b.to_dict() for b in books]


def test_empty_json_export_is_valid(tmp_path: Path) -> None:
    path = tmp_path / "empty.json"
    assert get_exporter(path).export([], path) == 0
    assert json.loads(path.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("name", ["books.json", "books.jsonl"])
def test_failed_export_keeps_old_data(
    tmp_path: Path, books: list[Book], name: str
) -> None:
    path = tmp_path / name
    path.write_text("old valid data", encoding="utf-8")

    def broken() -> Iterator[Book]:
        yield books[0]
        raise RuntimeError("збій")

    with pytest.raises(RuntimeError):
        get_exporter(path).export(broken(), path)
    assert path.read_text(encoding="utf-8") == "old valid data"
    assert not path.with_suffix(path.suffix + ".tmp").exists()


@pytest.mark.parametrize("name", ["books.json", "books.jsonl"])
def test_os_error_becomes_export_error(
    tmp_path: Path, books: list[Book], monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    def fail(*args: object) -> None:
        raise PermissionError("немає доступу")

    monkeypatch.setattr(Path, "replace", fail)
    with pytest.raises(DataExportError) as info:
        get_exporter(tmp_path / name).export(books, tmp_path / name)
    assert isinstance(info.value.__cause__, PermissionError)


def test_backup_contains_previous_version(tmp_path: Path) -> None:
    path = tmp_path / "a.json"
    for text in ("перша", "друга"):
        with AtomicWriter(path, backup=True) as file:
            file.write(text)
    assert path.read_text(encoding="utf-8") == "друга"
    assert (tmp_path / "a.json.bak").read_text(encoding="utf-8") == "перша"


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("a.csv", "isbn,title\n1,Місто\n", "колонок"),
        ("a.json", "{broken", "прочитати"),
        ("a.json", '{"isbn": 1}', "список"),
        ("a.jsonl", "{broken\n", "рядку 1"),
        ("a.yaml", "a: [", "прочитати"),
    ],
)
def test_malformed_file(tmp_path: Path, name: str, content: str, message: str) -> None:
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    with pytest.raises(DataImportError, match=message):
        list(get_importer(path).read(path))


@pytest.mark.parametrize("name", ["a.csv", "a.json", "a.jsonl"])
def test_missing_file(tmp_path: Path, name: str) -> None:
    path = tmp_path / name
    with pytest.raises(DataImportError) as info:
        list(get_importer(path).read(path))
    assert isinstance(info.value.__cause__, FileNotFoundError)


def test_unknown_formats() -> None:
    with pytest.raises(DataImportError):
        get_importer(Path("books.xlsx"))
    with pytest.raises(DataExportError):
        get_exporter(Path("books.xlsx"))


def test_malformed_record_is_counted(
    catalog_csv: Path, rules: ProcessingConfig
) -> None:
    statistics = ImportStatistics()
    loaded = list(import_books(catalog_csv, rules=rules, statistics=statistics))
    assert [book.title for book in loaded] == ["Тигролови", "Інтернат"]
    assert (statistics.total, statistics.valid, statistics.invalid) == (3, 2, 1)


def test_logged_operation_uses_deterministic_time(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    moments = iter([10.0, 12.5])
    monkeypatch.setattr("book_catalog.files.perf_counter", lambda: next(moments))
    with caplog.at_level(logging.INFO), logged_operation("Експорт"):
        pass
    assert caplog.messages == ["Експорт: початок", "Експорт: завершено за 2.5000 с"]


def test_logged_operation_reports_failure(caplog: pytest.LogCaptureFixture) -> None:
    with pytest.raises(RuntimeError), logged_operation("Експорт"):
        raise RuntimeError("збій")
    assert caplog.messages[-1] == "Експорт: помилка"
