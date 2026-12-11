"""Незмінні об'єкти-значення."""

from dataclasses import dataclass
from functools import total_ordering

from book_catalog.exceptions import InvalidValueError

MIN_YEAR = 1450
MAX_YEAR = 2100


@total_ordering
@dataclass(frozen=True, slots=True)
class PageCount:
    """Кількість сторінок: підтримує додавання та порівняння."""

    value: int

    def __post_init__(self) -> None:
        if self.value < 0:
            raise InvalidValueError("Кількість сторінок не може бути від'ємною")

    def __add__(self, other: "PageCount") -> "PageCount":
        return PageCount(self.value + other.value)

    def __lt__(self, other: "PageCount") -> bool:
        return self.value < other.value

    def __str__(self) -> str:
        return f"{self.value} стор."


@dataclass(frozen=True, slots=True)
class PublicationInfo:
    """Відомості про видання: рік і видавництво."""

    year: int
    publisher: str

    def __post_init__(self) -> None:
        if not MIN_YEAR <= self.year <= MAX_YEAR:
            raise InvalidValueError(f"Недопустимий рік видання: {self.year}")
        if not self.publisher.strip():
            raise InvalidValueError("Видавництво не може бути порожнім")

    def __str__(self) -> str:
        return f"{self.publisher}, {self.year}"
