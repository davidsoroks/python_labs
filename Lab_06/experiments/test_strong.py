"""Тест зі змістовною перевіркою виявляє помилку."""

import pytest

from experiments.buggy import average_pages


def test_average_strong() -> None:
    assert average_pages([100, 200, 300]) == pytest.approx(200)
