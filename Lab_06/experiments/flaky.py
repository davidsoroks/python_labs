"""Експеримент 5: нестабільна та детермінована перевірки."""

import random


def pick_book(titles: list[str], rng: random.Random) -> str:
    return rng.choice(titles)


def count_failures(runs: int, *, seeded: bool) -> int:
    titles = ["Тигролови", "Місто"]
    failures = 0
    for _ in range(runs):
        rng = random.Random(0) if seeded else random.Random()
        failures += pick_book(titles, rng) != "Місто"
    return failures


if __name__ == "__main__":
    print(f"Без seed: {count_failures(1000, seeded=False)} збоїв із 1000")
    print(f"Із seed:  {count_failures(1000, seeded=True)} збоїв із 1000")
