"""Порівняння пошуку за ISBN у list, set і dict."""

from collections.abc import Callable
from functools import partial
from timeit import repeat

from book_catalog.data import generate_books
from book_catalog.processors import create_isbn_index, find_linear

SIZES = (1_000, 10_000, 100_000)


def time_call(function: Callable[[], object], number: int) -> float:
    """Найменший час одного виклику, мкс: він найменше залежить від завад."""
    return min(repeat(function, number=number, repeat=15)) / number * 1_000_000


def run_benchmark(
    sizes: tuple[int, ...] = SIZES,
) -> list[tuple[int, float, float, float, float]]:
    rows = []
    for size in sizes:
        books = generate_books(size)
        target = books[-1]["isbn"]  # найгірший випадок для лінійного пошуку
        index = create_isbn_index(books)
        isbns = set(index)
        rows.append(
            (
                size,
                time_call(partial(find_linear, books, target), 10),
                time_call(partial(isbns.__contains__, target), 100_000),
                time_call(partial(index.get, target), 100_000),
                time_call(partial(create_isbn_index, books), 3),
            )
        )
    return rows


def main() -> None:
    print(f"{'Записів':>9}{'list, мкс':>14}{'set, мкс':>12}{'dict, мкс':>12}", end="")
    print(f"{'побудова dict, мкс':>22}")
    for size, linear, in_set, in_dict, build in run_benchmark():
        print(f"{size:>9}{linear:>14.2f}{in_set:>12.4f}{in_dict:>12.4f}{build:>22.1f}")


if __name__ == "__main__":
    main()
