"""Перетворення сирого запису на Book із перевіркою всіх полів."""

from collections.abc import Mapping
from typing import Any

from book_catalog.exceptions import RecordValidationError
from book_catalog.models import Book, ProcessingConfig


def is_valid_isbn13(value: str) -> bool:
    """Контрольна сума ISBN-13: ваги 1 і 3, результат кратний 10."""
    if len(value) != 13 or not (value.isascii() and value.isdigit()):
        return False
    return sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(value)) % 10 == 0


def parse_book(
    row: Mapping[str, Any], *, record_number: int, rules: ProcessingConfig
) -> Book:
    def fail(message: str, field: str) -> RecordValidationError:
        return RecordValidationError(message, record_number=record_number, field=field)

    def text(field: str) -> str:
        value = str(row.get(field) or "").strip()
        if not value:
            raise fail(f"Поле {field} порожнє", field)
        return value

    def integer(field: str) -> int:
        value = row.get(field)
        try:
            return int(str(value))
        except ValueError as error:
            raise fail(f"Поле {field} не є цілим числом: {value!r}", field) from error

    if not isinstance(row, Mapping):
        raise fail("Запис має бути об'єктом", "record")
    isbn = text("isbn").replace("-", "")
    if not is_valid_isbn13(isbn):
        raise fail(f"Некоректний ISBN-13: {isbn}", "isbn")
    title, author = text("title"), text("author")
    year = integer("year")
    if not rules.min_year <= year <= rules.max_year:
        raise fail(f"Рік {year} поза межами {rules.min_year}–{rules.max_year}", "year")
    pages = integer("pages")
    if pages <= 0:
        raise fail(f"Кількість сторінок має бути додатною: {pages}", "pages")
    return Book(isbn, title, author, year, pages)
