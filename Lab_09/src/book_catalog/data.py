"""Відтворювані дані та читання частин каталогу з CSV."""

import csv
import random
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import sleep

from book_catalog.models import Book

AUTHORS_COUNT = 1_000


def generate_books(count: int, seed: int = 42) -> list[Book]:
    rng = random.Random(seed)
    return [
        Book(
            title=f"Книга {number}",
            author=f"Автор {rng.randint(1, AUTHORS_COUNT)}",
            year=rng.randint(1900, 2025),
            pages=rng.randint(50, 1200),
        )
        for number in range(1, count + 1)
    ]


def write_parts(books: list[Book], directory: Path, parts: int) -> list[Path]:
    """Розкладає каталог на декілька CSV-файлів."""
    paths = []
    for index in range(parts):
        path = directory / f"part_{index}.csv"
        with path.open("w", encoding="utf-8", newline="") as file:
            csv.writer(file).writerows(
                (b.title, b.author, b.year, b.pages) for b in books[index::parts]
            )
        paths.append(path)
    return paths


def read_part(path: Path, latency: float = 0.0) -> list[Book]:
    """latency імітує затримку мережевого сховища."""
    sleep(latency)
    with path.open(encoding="utf-8", newline="") as file:
        return [
            Book(title, author, int(year), int(pages))
            for title, author, year, pages in csv.reader(file)
        ]


def read_sequential(paths: Iterable[Path], latency: float = 0.0) -> list[Book]:
    return [book for path in paths for book in read_part(path, latency)]


def read_threads(
    paths: Iterable[Path], latency: float = 0.0, workers: int = 8
) -> list[Book]:
    with ThreadPoolExecutor(max_workers=workers) as executor:
        parts = executor.map(lambda path: read_part(path, latency), paths)
        return [book for part in parts for book in part]
