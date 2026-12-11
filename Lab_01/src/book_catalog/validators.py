"""Перевірка даних, отриманих від користувача."""

from book_catalog.config import MAX_TITLE_LENGTH, MAX_YEAR, MIN_YEAR
from book_catalog.exceptions import ValidationError


def parse_text(value: str, field: str) -> str:
    cleaned = " ".join(value.split())
    if not cleaned:
        raise ValidationError(f"Поле «{field}» не може бути порожнім")
    if len(cleaned) > MAX_TITLE_LENGTH:
        raise ValidationError(f"Поле «{field}» довше за {MAX_TITLE_LENGTH} символів")
    return cleaned


def parse_int(value: str, field: str) -> int:
    try:
        return int(value.strip())
    except ValueError as error:
        raise ValidationError(f"Поле «{field}» має бути цілим числом") from error


def parse_year(value: str) -> int:
    year = parse_int(value, "рік")
    if not MIN_YEAR <= year <= MAX_YEAR:
        raise ValidationError(f"Рік має бути в межах {MIN_YEAR}–{MAX_YEAR}")
    return year


def parse_pages(value: str) -> int:
    pages = parse_int(value, "сторінки")
    if pages <= 0:
        raise ValidationError("Кількість сторінок має бути більшою за нуль")
    return pages
