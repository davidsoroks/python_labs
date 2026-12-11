"""Модель даних книги."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Book:
    title: str
    author: str
    year: int
    pages: int

    @property
    def label(self) -> str:
        return f"{self.author} — «{self.title}» ({self.year})"
