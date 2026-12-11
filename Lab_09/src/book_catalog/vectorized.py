"""Векторизовані реалізації на NumPy."""

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from book_catalog.analytics import BASE_MINUTES, FATIGUE, PageStatistics

IntArray = NDArray[np.int32]


def to_array(pages: Sequence[int]) -> IntArray:
    return np.asarray(pages, dtype=np.int32)


def page_statistics_numpy(pages: Sequence[int] | IntArray) -> PageStatistics:
    array = np.asarray(pages, dtype=np.int32)
    if array.size == 0:
        raise ValueError("Каталог порожній")
    return PageStatistics(
        count=int(array.size),
        average=float(np.mean(array)),
        minimum=int(np.min(array)),
        maximum=int(np.max(array)),
        std=float(np.std(array)),
    )


def reading_numpy(pages: Sequence[int] | IntArray) -> NDArray[np.float64]:
    """Таблиця накопичених сум і векторна вибірка з неї."""
    array = np.asarray(pages, dtype=np.int32)
    numbers = np.arange(1, int(np.max(array)) + 1)
    minutes = BASE_MINUTES * (1 + FATIGUE * np.sin(numbers / 40) ** 2)
    table = np.concatenate(([0.0], np.cumsum(minutes)))
    result: NDArray[np.float64] = table[array]
    return result
