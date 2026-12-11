"""Власний iterator і нескінченні та рекурсивні генератори."""

from collections.abc import Iterable, Iterator
from itertools import count
from typing import Self

Nested = str | Iterable["Nested"]


class YearRange:
    """Iterator за роками видання: реалізує __iter__ та __next__ вручну."""

    def __init__(self, start: int, end: int) -> None:
        self._current = start
        self._end = end

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> int:
        if self._current > self._end:
            raise StopIteration
        year = self._current
        self._current += 1
        return year


def inventory_numbers(prefix: str = "INV") -> Iterator[str]:
    """Нескінченний генератор; обмежувати його має споживач через islice."""
    for number in count(1):
        yield f"{prefix}-{number:06d}"


def flatten_sections(sections: Nested) -> Iterator[str]:
    """Рекурсивний генератор: обходить вкладені розділи каталогу."""
    if isinstance(sections, str):
        yield sections
        return
    for section in sections:
        yield from flatten_sections(section)
