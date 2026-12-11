"""Функція з навмисною помилкою для експериментів 1 і 2."""


def average_pages(pages: list[int]) -> float:
    return sum(pages) / (len(pages) + 1)  # помилка: зайва одиниця
