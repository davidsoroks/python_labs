"""Тест без assertion проходить попри помилку і дає 100% coverage."""

from experiments.buggy import average_pages


def test_average_weak() -> None:
    average_pages([100, 200, 300])
