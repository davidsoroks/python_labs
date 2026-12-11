"""Створення Book і перевірка полів."""

from typing import Any

import pytest

from book_catalog.exceptions import RecordValidationError
from book_catalog.generator import make_isbn
from book_catalog.models import ProcessingConfig
from book_catalog.validators import is_valid_isbn13, parse_book


def raw_book(**changes: Any) -> dict[str, Any]:
    return {
        "isbn": make_isbn(1),
        "title": "Місто",
        "author": "Валер'ян Підмогильний",
        "year": "1928",
        "pages": "296",
    } | changes


def test_valid_record_becomes_book(rules: ProcessingConfig) -> None:
    book = parse_book(raw_book(title="  Місто "), record_number=1, rules=rules)
    assert (book.title, book.year, book.pages) == ("Місто", 1928, 296)


@pytest.mark.parametrize(
    ("field", "value"),
    [("year", 1800), ("year", 2026), ("pages", 1)],
    ids=["min-year", "max-year", "one-page"],
)
def test_boundary_values_are_accepted(
    rules: ProcessingConfig, field: str, value: int
) -> None:
    book = parse_book(raw_book(**{field: value}), record_number=1, rules=rules)
    assert book.to_dict()[field] == value


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", ""),
        ("title", "   "),
        ("author", None),
        ("year", 1799),
        ("year", 2027),
        ("year", "19x8"),
        ("pages", 0),
        ("pages", -5),
        ("pages", None),
        ("isbn", "9780306406158"),
    ],
)
def test_invalid_value_is_rejected(
    rules: ProcessingConfig, field: str, value: object
) -> None:
    with pytest.raises(RecordValidationError) as info:
        parse_book(raw_book(**{field: value}), record_number=4, rules=rules)
    assert info.value.field == field
    assert info.value.record_number == 4


def test_missing_field_is_rejected(rules: ProcessingConfig) -> None:
    record = raw_book()
    del record["pages"]
    with pytest.raises(RecordValidationError, match="pages"):
        parse_book(record, record_number=1, rules=rules)


def test_original_error_is_chained(rules: ProcessingConfig) -> None:
    with pytest.raises(RecordValidationError) as info:
        parse_book(raw_book(year="abc"), record_number=1, rules=rules)
    assert isinstance(info.value.__cause__, ValueError)


@pytest.mark.parametrize("record", [1, "рядок", None, ["список"]])
def test_non_object_record_is_rejected(rules: ProcessingConfig, record: Any) -> None:
    """Регресія: такий запис спричиняв AttributeError."""
    with pytest.raises(RecordValidationError, match="об'єктом"):
        parse_book(record, record_number=1, rules=rules)


@pytest.mark.parametrize(
    ("isbn", "expected"),
    [("9780306406157", True), ("9780306406158", False), ("978030640615", False)],
)
def test_isbn_checksum(isbn: str, expected: bool) -> None:
    assert is_valid_isbn13(isbn) is expected
