"""Незмінний запис, який рухається конвеєром."""

from dataclasses import dataclass
from typing import NamedTuple


class BookRecord(NamedTuple):
    isbn: str
    title: str
    author: str
    year: int
    pages: int


@dataclass
class StreamStats:
    """Лічильники, які заповнює стадія валідації."""

    valid: int = 0
    invalid: int = 0
