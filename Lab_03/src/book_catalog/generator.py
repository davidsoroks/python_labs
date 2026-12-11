"""Генерація тестового CSV-каталогу з контрольованою часткою помилок."""

import csv
import random
from pathlib import Path

HEADER = ("isbn", "title", "author", "year", "pages")
AUTHORS = (
    "іван багряний",
    "сергій жадан",
    "леся українка",
    "валер'ян підмогильний",
    "ольга кобилянська",
)


def generate_catalog(
    path: Path, count: int, *, seed: int = 42, invalid_every: int = 100
) -> None:
    """Кожен invalid_every-й запис пошкоджено (0 — без помилок)."""
    rng = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(HEADER)
        for index in range(1, count + 1):
            pages: object = rng.randint(50, 1200)
            if invalid_every and index % invalid_every == 0:
                pages = rng.choice(("", "багато", -10))
            writer.writerow(
                (
                    f"978{index:010d}",
                    f"Книга {index}",
                    rng.choice(AUTHORS),
                    rng.randint(1900, 2025),
                    pages,
                )
            )
