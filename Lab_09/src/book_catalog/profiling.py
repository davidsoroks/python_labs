"""Профілювання: cProfile для часу, tracemalloc для пам'яті."""

import cProfile
import io
import pstats
import tracemalloc
from collections.abc import Callable

from book_catalog.analytics import (
    author_statistics,
    filter_by_year,
    find_by_author,
    find_largest,
    page_statistics,
    reading_sequential,
)
from book_catalog.data import generate_books
from book_catalog.models import Book
from book_catalog.vectorized import page_statistics_numpy, reading_numpy, to_array


def catalog_report(books: list[Book]) -> None:
    """Усі операції каталогу; моделювання читання — для перших 2000 книг."""
    pages = [book.pages for book in books]
    find_by_author(books, "Автор 7")
    filter_by_year(books, 1990, 2000)
    author_statistics(books)
    find_largest(books)
    page_statistics(pages)
    reading_sequential(pages[:2_000])


def optimized_report(books: list[Book]) -> None:
    pages = to_array([book.pages for book in books])
    find_by_author(books, "Автор 7")
    filter_by_year(books, 1990, 2000)
    author_statistics(books)
    find_largest(books)
    page_statistics_numpy(pages)
    reading_numpy(pages[:2_000])


def profile(function: Callable[[], object], lines: int = 12) -> str:
    profiler = cProfile.Profile()
    profiler.runcall(function)
    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).strip_dirs()
    stats.sort_stats("cumulative").print_stats(lines)
    return stream.getvalue().strip()


def peak_memory(function: Callable[[], object]) -> float:
    tracemalloc.start()
    try:
        function()
        return tracemalloc.get_traced_memory()[1] / 1024 / 1024
    finally:
        tracemalloc.stop()


def main() -> None:
    size = 200_000
    books = generate_books(size)
    pages = [book.pages for book in books]
    print(f"До оптимізації, {size} книг\n{profile(lambda: catalog_report(books))}")
    print(f"\nПісля оптимізації\n{profile(lambda: optimized_report(books), 8)}")

    print("\nПікова пам'ять (tracemalloc), МБ")
    rows: dict[str, Callable[[], object]] = {
        "створення каталогу": lambda: generate_books(size),
        "статистика авторів": lambda: author_statistics(books),
        "статистика сторінок, Python": lambda: page_statistics(pages),
        "перетворення list → int32 array": lambda: to_array(pages),
        "читання, Python (list)": lambda: [0.1 * p for p in pages],
        "читання, NumPy": lambda: reading_numpy(pages),
    }
    for name, function in rows.items():
        print(f"  {name:<34}{peak_memory(function):8.2f}")


if __name__ == "__main__":
    main()
