"""Генерація каталогів для експериментів (ISBN синтетичні, але коректні)."""

import csv
import random
from pathlib import Path

AUTHORS = ("Іван Багряний", "Сергій Жадан", "Леся Українка", "Ольга Кобилянська")


def make_isbn(number: int) -> str:
    body = f"978{number:09d}"
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(body))
    return f"{body}{-total % 10}"


def generate_catalog(
    path: Path, valid: int, invalid: int = 0, *, seed: int = 42
) -> None:
    """Некоректні записи рівномірно розподілено серед коректних."""
    rng = random.Random(seed)
    total = valid + invalid
    step = total // invalid if invalid else 0
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("isbn", "title", "author", "year", "pages"))
        for number in range(1, total + 1):
            broken = bool(step) and number % step == 0 and number // step <= invalid
            writer.writerow(
                (
                    make_isbn(number),
                    f"Книга {number}",
                    rng.choice(AUTHORS),
                    rng.randint(1900, 2025),
                    "невідомо" if broken else rng.randint(50, 1200),
                )
            )
