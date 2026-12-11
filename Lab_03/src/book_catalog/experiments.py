"""Порівняння eager і lazy: час, пам'ять, перший результат."""

import tracemalloc
from collections.abc import Callable, Iterator
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from book_catalog.filters import find_first, validate_books
from book_catalog.generator import generate_catalog
from book_catalog.models import BookRecord
from book_catalog.parsers import parse_rows
from book_catalog.readers import read_all_rows, read_lines

SIZES = (10_000, 100_000, 500_000)
EARLY_SIZE = 1_000_000


def lazy_books(path: Path) -> Iterator[BookRecord]:
    """Ті самі стадії, що й в eager-варіанті, але без проміжних списків."""
    return validate_books(parse_rows(read_lines(path)))


def eager_average(path: Path) -> float:
    books = list(validate_books(read_all_rows(path)))
    return sum(book.pages for book in books) / len(books)


def lazy_average(path: Path) -> float:
    total = count = 0
    for book in lazy_books(path):
        total += book.pages
        count += 1
    return total / count


def elapsed(function: Callable[[], object], repeats: int = 3) -> float:
    times = []
    for _ in range(repeats):
        start = perf_counter()
        function()
        times.append(perf_counter() - start)
    return median(times)


def peak_memory(function: Callable[[], object]) -> float:
    """Пікова пам'ять Python-об'єктів, МБ."""
    tracemalloc.start()
    try:
        function()
        return tracemalloc.get_traced_memory()[1] / 1024 / 1024
    finally:
        tracemalloc.stop()


def compare(path: Path) -> tuple[float, float, float, float, float, float]:
    assert abs(eager_average(path) - lazy_average(path)) < 1e-9
    return (
        elapsed(lambda: eager_average(path)),
        elapsed(lambda: lazy_average(path)),
        peak_memory(lambda: eager_average(path)),
        peak_memory(lambda: lazy_average(path)),
        elapsed(lambda: list(validate_books(read_all_rows(path)))[0]),
        elapsed(lambda: next(lazy_books(path))),
    )


def main() -> None:
    with TemporaryDirectory() as directory:
        print("Records | Eager, s | Lazy, s | Eager, MB | Lazy, MB | First E/L, s")
        for size in SIZES:
            path = Path(directory) / f"{size}.csv"
            generate_catalog(path, size)
            row = compare(path)
            print(
                f"{size:>7} | {row[0]:8.3f} | {row[1]:7.3f} | {row[2]:9.2f} | "
                f"{row[3]:8.2f} | {row[4]:.4f} / {row[5]:.4f}"
            )

        path = Path(directory) / "early.csv"
        generate_catalog(path, EARLY_SIZE)
        eager = elapsed(
            lambda: [b for b in validate_books(read_all_rows(path)) if b.pages > 1190][
                0
            ],
            repeats=1,
        )
        lazy = elapsed(
            lambda: find_first(lazy_books(path), lambda b: b.pages > 1190),
            repeats=1,
        )
        print(f"\nEarly termination, {EARLY_SIZE} records:")
        print(f"eager = {eager:.4f} s, lazy = {lazy:.6f} s")


if __name__ == "__main__":
    main()
