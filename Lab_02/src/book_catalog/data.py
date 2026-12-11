"""Вхідний набір структурованих даних."""

import random
from typing import TypedDict


class BookRecord(TypedDict):
    isbn: str
    title: str
    author: str
    genre: str
    year: int
    pages: int


# tuple: набір полів сталий і не повинен змінюватися під час роботи програми
FIELDS: tuple[str, ...] = ("isbn", "title", "author", "genre", "year", "pages")


def _book(
    isbn: str, title: str, author: str, genre: str, year: int, pages: int
) -> BookRecord:
    return {
        "isbn": isbn,
        "title": title,
        "author": author,
        "genre": genre,
        "year": year,
        "pages": pages,
    }


# list: порядок записів важливий, а склад колекції може змінюватися
BOOKS: list[BookRecord] = [
    _book("B-001", "Кобзар", "Тарас Шевченко", "поезія", 1840, 114),
    _book("B-002", "Тигролови", "Іван Багряний", "роман", 1944, 304),
    _book("B-003", "Сад Гетсиманський", "Іван Багряний", "роман", 1950, 512),
    _book("B-004", "Місто", "Валер'ян Підмогильний", "роман", 1928, 296),
    _book("B-005", "Ворошиловград", "Сергій Жадан", "роман", 2010, 448),
    _book("B-006", "Інтернат", "Сергій Жадан", "роман", 2017, 336),
    _book("B-007", "Життя Марії", "Сергій Жадан", "поезія", 2015, 184),
    _book("B-008", "Лісова пісня", "Леся Українка", "драма", 1912, 160),
]


def generate_books(count: int, seed: int = 42) -> list[BookRecord]:
    """Відтворюваний синтетичний набір для benchmark."""
    rng = random.Random(seed)
    genres = ("роман", "поезія", "драма", "есе")
    return [
        _book(
            f"B-{index:07d}",
            f"Книга {index}",
            f"Автор {rng.randint(1, 500)}",
            rng.choice(genres),
            rng.randint(1900, 2025),
            rng.randint(50, 1200),
        )
        for index in range(1, count + 1)
    ]
