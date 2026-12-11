"""Потоки, процеси та синхронізація."""

import time
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from threading import Lock, Thread

from book_catalog.analytics import reading_minutes


def reading_threads(pages: Sequence[int], workers: int = 4) -> list[float]:
    # частини, а не окремі книги: інакше накладні витрати черги зростають
    size = max(1, len(pages) // (workers * 4))
    parts = [pages[i : i + size] for i in range(0, len(pages), size)]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = executor.map(lambda part: [reading_minutes(p) for p in part], parts)
        return [value for part in results for value in part]


def reading_processes(
    pages: Sequence[int], workers: int = 4, chunksize: int | None = None
) -> list[float]:
    chunksize = chunksize or max(1, len(pages) // (workers * 4))
    with ProcessPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(reading_minutes, pages, chunksize=chunksize))


class LoanCounter:
    """Лічильник виданих книг: спільний змінюваний стан."""

    def __init__(self) -> None:
        self.value = 0
        self._lock = Lock()

    def unsafe_increment(self) -> None:
        current = self.value
        time.sleep(0)  # перемикання потоку між читанням і записом
        self.value = current + 1

    def safe_increment(self) -> None:
        with self._lock:
            self.unsafe_increment()


def run_counter(*, safe: bool, threads: int = 8, loans: int = 2_000) -> int:
    counter = LoanCounter()
    action: Callable[[], None] = (
        counter.safe_increment if safe else counter.unsafe_increment
    )

    def work() -> None:
        for _ in range(loans):
            action()

    pool = [Thread(target=work) for _ in range(threads)]
    for thread in pool:
        thread.start()
    for thread in pool:
        thread.join()
    return counter.value
