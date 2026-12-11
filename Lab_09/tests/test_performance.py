from pathlib import Path

import numpy as np
import pytest

from benchmarks.framework import Benchmark, save_csv
from book_catalog.analytics import (
    author_statistics,
    filter_by_year,
    find_by_author,
    find_largest,
    page_statistics,
    reading_minutes,
    reading_prefix,
    reading_sequential,
)
from book_catalog.cache import AuthorStatisticsCache
from book_catalog.data import (
    generate_books,
    read_sequential,
    read_threads,
    write_parts,
)
from book_catalog.models import Book, Catalog
from book_catalog.parallel import reading_processes, reading_threads, run_counter
from book_catalog.profiling import peak_memory, profile
from book_catalog.vectorized import page_statistics_numpy, reading_numpy

BOOKS = [
    Book("А", "Автор 1", 1990, 100),
    Book("Б", "Автор 2", 2000, 300),
    Book("В", "Автор 1", 2010, 200),
]
PAGES = [1, 50, 333, 1200]


def test_basic_features() -> None:
    assert [b.title for b in find_by_author(BOOKS, "АВТОР 1")] == ["А", "В"]
    assert [b.title for b in filter_by_year(BOOKS, 1990, 2000)] == ["А", "Б"]
    assert find_largest(BOOKS) == BOOKS[1]
    assert author_statistics(BOOKS) == {"Автор 1": (2, 150), "Автор 2": (1, 300)}


def test_dataset_is_reproducible() -> None:
    assert generate_books(100) == generate_books(100)


def test_numpy_statistics_match_python() -> None:
    pages = [book.pages for book in generate_books(5_000)]
    expected, actual = page_statistics(pages), page_statistics_numpy(pages)
    assert (actual.count, actual.minimum, actual.maximum) == (
        expected.count,
        expected.minimum,
        expected.maximum,
    )
    assert actual.average == pytest.approx(expected.average)
    assert actual.std == pytest.approx(expected.std)


@pytest.mark.parametrize("function", [page_statistics, page_statistics_numpy])
def test_empty_statistics(function: object) -> None:
    with pytest.raises(ValueError, match="порожній"):
        function([])  # type: ignore[operator]


def test_all_reading_versions_agree() -> None:
    expected = reading_sequential(PAGES)
    assert expected[0] == reading_minutes(1)
    assert reading_threads(PAGES, 2) == expected
    assert reading_processes(PAGES, 2) == expected
    assert reading_prefix(PAGES) == pytest.approx(expected)
    assert np.allclose(reading_numpy(PAGES), expected)


def test_parallel_file_reading(tmp_path: Path) -> None:
    paths = write_parts(generate_books(100), tmp_path, 4)
    sequential = read_sequential(paths)
    assert len(sequential) == 100
    assert read_threads(paths) == sequential


def test_lock_prevents_lost_updates() -> None:
    assert run_counter(safe=True, threads=4, loans=200) == 800


def test_cache_hit_miss_and_invalidation() -> None:
    catalog = Catalog(list(BOOKS))
    cache = AuthorStatisticsCache(catalog)
    assert cache.get("Автор 1") == cache.get("Автор 1") == (2, 150)
    assert cache.info() == "hits=1, misses=1, currsize=1"
    catalog.add(Book("Г", "Автор 1", 2020, 600))
    assert cache.get("Автор 1") == (3, 300)
    assert cache.get("Невідомий") == (0, 0.0)
    cache.clear()
    assert cache.info() == "hits=0, misses=0, currsize=0"


def test_profiling_tools() -> None:
    assert "reading_sequential" in profile(lambda: reading_sequential(PAGES))
    assert peak_memory(lambda: [0] * 1_000_000) > 1


def test_benchmark_framework(tmp_path: Path) -> None:
    bench = Benchmark("demo", 1, same=lambda a, b: a == b, repeats=5)
    bench.add("baseline", lambda: 1)
    save_csv(bench.run(), tmp_path / "out.csv")
    assert "baseline" in (tmp_path / "out.csv").read_text(encoding="utf-8")
    bench.add("broken", lambda: 2)
    with pytest.raises(AssertionError, match="broken"):
        bench.run()


def test_benchmark_alternates_methods() -> None:
    calls: list[str] = []
    bench = Benchmark("demo", 1, same=lambda a, b: True, repeats=2, memory=False)
    bench.add("first", lambda: calls.append("first"))
    bench.add("second", lambda: calls.append("second"))
    bench.run()
    assert calls == ["first", "second", "first", "second"]
