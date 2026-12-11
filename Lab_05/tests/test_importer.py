import json
from collections.abc import Iterator
from pathlib import Path

import pytest

from book_catalog.config import load_config
from book_catalog.exceptions import (
    ConfigurationError,
    DataExportError,
    DataImportError,
    RecordValidationError,
)
from book_catalog.exporters import JsonExporter, JsonLinesExporter, get_exporter
from book_catalog.files import AtomicWriter
from book_catalog.generator import generate_catalog, make_isbn
from book_catalog.models import Book, ImportStatistics, ProcessingConfig
from book_catalog.readers import get_importer
from book_catalog.services import import_books, run_import
from book_catalog.validators import is_valid_isbn13, parse_book

TOLERANT = ProcessingConfig(1800, 2026, True)
STRICT = ProcessingConfig(1800, 2026, False)
BOOK = Book(make_isbn(1), "Місто", "Валер'ян Підмогильний", 1928, 296)


def write_config(root: Path, text: str = "", **changes: str) -> Path:
    values = {"min_year": "1800", "skip_invalid": "true", "level": "INFO"} | changes
    path = root / "config.yaml"
    path.write_text(
        text
        or f"""
schema_version: 1
input: {{path: "{(root / "books.csv").as_posix()}"}}
output:
  path: "{(root / "out/books.json").as_posix()}"
  errors_path: "{(root / "out/errors.csv").as_posix()}"
  backup: true
processing:
  min_year: {values["min_year"]}
  max_year: 2026
  skip_invalid: {values["skip_invalid"]}
logging:
  level: {values["level"]}
  path: "{(root / "app.log").as_posix()}"
  max_bytes: 1000
  backup_count: 1
""",
        encoding="utf-8",
    )
    return path


@pytest.fixture
def catalog(tmp_path: Path) -> Path:
    path = tmp_path / "books.csv"
    generate_catalog(path, 100, 5)
    return path


def test_isbn_checksum() -> None:
    assert is_valid_isbn13("9780306406157")
    assert not is_valid_isbn13("9780306406158")
    assert not is_valid_isbn13("123")
    assert all(is_valid_isbn13(make_isbn(number)) for number in range(50))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("isbn", "123"),
        ("title", "  "),
        ("author", None),
        ("year", "1799"),
        ("year", "wrong"),
        ("pages", "0"),
    ],
)
def test_invalid_field_is_reported(field: str, value: str | None) -> None:
    with pytest.raises(RecordValidationError) as info:
        parse_book({**BOOK.to_dict(), field: value}, record_number=7, rules=STRICT)
    assert (info.value.field, info.value.record_number) == (field, 7)


def test_exception_chaining() -> None:
    with pytest.raises(RecordValidationError) as info:
        parse_book({**BOOK.to_dict(), "year": "x"}, record_number=1, rules=STRICT)
    assert isinstance(info.value.__cause__, ValueError)


def test_strict_and_tolerant_modes(catalog: Path) -> None:
    stats = ImportStatistics()
    assert len(list(import_books(catalog, rules=TOLERANT, statistics=stats))) == 100
    assert (stats.total, stats.invalid) == (105, 5)
    stats = ImportStatistics()
    with pytest.raises(RecordValidationError):
        list(import_books(catalog, rules=STRICT, statistics=stats))
    assert stats.invalid == 1


def test_full_import_creates_outputs_and_backup(catalog: Path, tmp_path: Path) -> None:
    config = load_config(write_config(tmp_path))
    run_import(config)
    statistics, exported = run_import(config)
    assert exported == statistics.valid == 100
    data = json.loads(config.output.path.read_text(encoding="utf-8"))
    assert len(data) == 100
    assert config.output.path.with_suffix(".json.bak").exists()
    errors = config.output.errors_path.read_text(encoding="utf-8").splitlines()
    assert len(errors) == 6


@pytest.mark.parametrize("name", ["books.json", "books.jsonl"])
def test_round_trip(tmp_path: Path, name: str) -> None:
    path = tmp_path / name
    assert get_exporter(path).export([BOOK, BOOK], path) == 2
    assert list(get_importer(path).read(path)) == [BOOK.to_dict()] * 2


def test_yaml_import_and_empty_json(tmp_path: Path) -> None:
    path = tmp_path / "books.yaml"
    path.write_text("- {title: Місто, pages: 296}\n", encoding="utf-8")
    assert list(get_importer(path).read(path)) == [{"title": "Місто", "pages": 296}]
    output = tmp_path / "empty.json"
    JsonExporter().export([], output)
    assert json.loads(output.read_text()) == []


def test_import_errors(tmp_path: Path) -> None:
    with pytest.raises(DataImportError, match="формат"):
        get_importer(Path("books.xlsx"))
    with pytest.raises(DataExportError):
        get_exporter(Path("books.xlsx"))
    broken = tmp_path / "broken.jsonl"
    broken.write_text("{oops\n", encoding="utf-8")
    with pytest.raises(DataImportError, match="рядку 1"):
        list(get_importer(broken).read(broken))
    missing = tmp_path / "missing.csv"
    with pytest.raises(DataImportError) as info:
        list(get_importer(missing).read(missing))
    assert isinstance(info.value.__cause__, FileNotFoundError)
    missing.write_text("isbn,title\n1,А\n", encoding="utf-8")
    with pytest.raises(DataImportError, match="author, pages, year"):
        list(get_importer(missing).read(missing))


def test_failed_export_keeps_previous_file(tmp_path: Path) -> None:
    output = tmp_path / "books.jsonl"
    output.write_text("old valid data", encoding="utf-8")

    def broken() -> Iterator[Book]:
        yield BOOK
        raise RuntimeError("збій")

    with pytest.raises(RuntimeError):
        JsonLinesExporter().export(broken(), output)
    assert output.read_text(encoding="utf-8") == "old valid data"
    assert list(tmp_path.glob("*.tmp")) == []


def test_atomic_writer_success(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "a.txt"
    with AtomicWriter(path) as file:
        file.write("дані")
        assert not path.exists()
    assert path.read_text(encoding="utf-8") == "дані"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"min_year": "3000"}, "діапазон"),
        ({"skip_invalid": "'false'"}, "true або false"),
        ({"level": "LOUD"}, "рівень"),
        ({"min_year": "abc"}, "Структура"),
    ],
)
def test_invalid_configuration(
    catalog: Path, tmp_path: Path, changes: dict[str, str], message: str
) -> None:
    with pytest.raises(ConfigurationError, match=message):
        load_config(write_config(tmp_path, **changes))


@pytest.mark.parametrize("text", ["input: [", "- список", "schema_version: 1"])
def test_broken_yaml(tmp_path: Path, text: str) -> None:
    with pytest.raises(ConfigurationError):
        load_config(write_config(tmp_path, text))


def test_missing_files(tmp_path: Path) -> None:
    with pytest.raises(ConfigurationError, match="не знайдено"):
        load_config(tmp_path / "absent.yaml")
    with pytest.raises(ConfigurationError, match="Вхідний файл"):
        load_config(write_config(tmp_path))


def test_environment_overrides_log_level(
    catalog: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("BOOK_CATALOG_LOG_LEVEL", "debug")
    assert load_config(write_config(tmp_path)).logging.level == "DEBUG"
