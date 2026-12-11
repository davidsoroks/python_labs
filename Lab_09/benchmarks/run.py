"""Повний набір експериментів: python -m benchmarks.run"""

import os
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from benchmarks.framework import Benchmark, Result, print_header, save_csv
from book_catalog.analytics import (
    page_statistics,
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
from book_catalog.models import Catalog
from book_catalog.parallel import reading_processes, reading_threads
from book_catalog.vectorized import page_statistics_numpy, reading_numpy, to_array

RESULTS = Path(__file__).parent / "results"
READING_SIZES = (1_000, 10_000, 20_000)
STATISTICS_SIZES = (10_000, 100_000, 300_000)
WORKERS = (1, 2, 4, 8)


def same_values(first: Any, second: Any) -> bool:
    return bool(np.allclose(first, second, rtol=1e-9))


def same_statistics(first: Any, second: Any) -> bool:
    fields = ("count", "average", "minimum", "maximum", "std")
    return all(
        abs(getattr(first, name) - getattr(second, name)) < 1e-6 for name in fields
    )


def reading(pages: list[int]) -> list[Result]:
    print_header("1. CPU-bound: моделювання часу читання")
    results = []
    for size in READING_SIZES:
        part = pages[:size]
        bench = Benchmark("reading", size, same=same_values, memory=False)
        bench.add("Sequential", partial(reading_sequential, part), workers=1)
        bench.add("Threads", partial(reading_threads, part, 4), workers=4)
        bench.add("Processes", partial(reading_processes, part, 4), workers=4)
        bench.add("Python prefix", partial(reading_prefix, part))
        bench.add("NumPy", partial(reading_numpy, part))
        results += bench.run()
    return results


def scaling(pages: list[int]) -> list[Result]:
    size = READING_SIZES[-1]
    part = pages[:size]
    print_header("2. Кількість workers")
    bench = Benchmark("workers", size, same=same_values, memory=False)
    bench.add("Sequential", partial(reading_sequential, part), workers=1)
    for workers in WORKERS:
        bench.add("Threads", partial(reading_threads, part, workers), workers=workers)
    for workers in WORKERS:
        bench.add(
            "Processes", partial(reading_processes, part, workers), workers=workers
        )
    return bench.run()


def chunks(pages: list[int]) -> list[Result]:
    size = READING_SIZES[1]
    part = pages[:size]
    print_header("3. Вплив chunksize (4 процеси)")
    bench = Benchmark("chunksize", size, same=same_values, memory=False)
    for chunksize in (1, 10, 100, 625, 2_500):
        bench.add(
            f"chunksize={chunksize}",
            partial(reading_processes, part, 4, chunksize),
            workers=4,
        )
    return bench.run()


def statistics(pages: list[int]) -> list[Result]:
    print_header("4. Статистика сторінок")
    results = []
    for size in STATISTICS_SIZES:
        part = pages[:size]
        bench = Benchmark("statistics", size, same=same_statistics)
        bench.add("Python", partial(page_statistics, part))
        bench.add("NumPy + convert", partial(page_statistics_numpy, part))
        bench.add("NumPy array", partial(page_statistics_numpy, to_array(part)))
        results += bench.run()
    return results


def files(size: int = 100_000) -> list[Result]:
    results = []
    with TemporaryDirectory() as directory:
        paths = write_parts(generate_books(size), Path(directory), 8)
        for latency in (0.0, 0.1):
            print_header(
                f"5. I/O-bound: 8 CSV-файлів, затримка {latency * 1000:.0f} мс"
            )
            name = f"files_{latency * 1000:.0f}ms"
            bench = Benchmark(name, size, same=lambda a, b: a == b, memory=False)
            bench.add("Sequential", partial(read_sequential, paths, latency), workers=1)
            bench.add("Threads", partial(read_threads, paths, latency, 8), workers=8)
            results += bench.run()
    return results


def caching(size: int = 300_000) -> list[Result]:
    print_header("6. Caching статистики автора")
    cache = AuthorStatisticsCache(Catalog(generate_books(size)))

    def cold() -> tuple[int, float]:
        cache.clear()
        return cache.get("Автор 7")

    bench = Benchmark("cache", size, same=lambda a, b: a == b, memory=False)
    bench.add("Cold", cold)  # залишає результат у кеші для наступного методу
    bench.add("Warm", lambda: cache.get("Автор 7"))
    return bench.run()


def plot(results: list[Result]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    size = READING_SIZES[-1]
    bars = [r for r in results if r.experiment == "reading" and r.size == size]
    figure, axis = plt.subplots(figsize=(7, 3.2))
    axis.barh([r.method for r in bars], [r.mean for r in bars], color="#2a78d6")
    axis.set_xscale("log")
    axis.set_xlabel("Середній час, с (логарифмічна шкала)")
    axis.set_title(f"Моделювання читання, {size} книг")
    axis.invert_yaxis()
    for index, r in enumerate(bars):
        axis.text(r.mean * 1.1, index, f"{r.mean:.4f}", va="center", fontsize=9)
    axis.margins(x=0.25)
    axis.spines[["top", "right"]].set_visible(False)
    figure.tight_layout()
    figure.savefig(RESULTS / "execution_time.png", dpi=150)

    figure, axis = plt.subplots(figsize=(7, 3.4))
    for method, color in (("Processes", "#2a78d6"), ("Threads", "#eb6834")):
        rows = [r for r in results if r.experiment == "workers" and r.method == method]
        axis.plot(
            [str(r.workers) for r in rows],
            [r.speedup for r in rows],
            marker="o",
            linewidth=2,
            color=color,
            label=method,
        )
    axis.axhline(1, color="#888888", linewidth=1, linestyle="--")
    axis.set_xlabel("Workers")
    axis.set_ylabel("Speedup")
    axis.set_title(f"Прискорення залежно від кількості workers, {size} книг")
    axis.set_ylim(bottom=0)
    axis.legend(frameon=False)
    axis.spines[["top", "right"]].set_visible(False)
    figure.tight_layout()
    figure.savefig(RESULTS / "speedup.png", dpi=150)


def main() -> None:
    print(f"CPU count: {os.cpu_count()}")
    pages = [book.pages for book in generate_books(STATISTICS_SIZES[-1])]
    results = (
        reading(pages)
        + scaling(pages)
        + chunks(pages)
        + statistics(pages)
        + files()
        + caching()
    )
    save_csv(results, RESULTS / "benchmark_results.csv")
    plot(results)
    print(f"\nУсі результати збіглися з baseline. Збережено: {RESULTS.name}/")


if __name__ == "__main__":
    main()
