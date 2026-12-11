"""Демонстрація: базові можливості, синхронізація та кеш."""

from time import perf_counter

from book_catalog.analytics import (
    filter_by_year,
    find_by_author,
    find_largest,
    page_statistics,
)
from book_catalog.cache import AuthorStatisticsCache
from book_catalog.data import generate_books
from book_catalog.models import Book, Catalog
from book_catalog.parallel import run_counter


def timed_get(cache: AuthorStatisticsCache, author: str, label: str) -> None:
    start = perf_counter()
    count, average = cache.get(author)
    elapsed = (perf_counter() - start) * 1_000
    print(f"  {label:<22}{elapsed:9.4f} мс  книг={count}, середнє={average:.2f}")


def main() -> None:
    catalog = Catalog(generate_books(200_000))
    author = "Автор 7"
    stats = page_statistics([book.pages for book in catalog.books])
    largest = find_largest(catalog.books)
    print(f"Книг у каталозі: {stats.count}")
    print(f"{author}: {len(find_by_author(catalog.books, author))} книг")
    print(f"1990–2000: {len(filter_by_year(catalog.books, 1990, 2000))} книг")
    print(f"Середня кількість сторінок: {stats.average:.2f} (σ = {stats.std:.2f})")
    print(f"Найбільша книга: {largest.title if largest else '—'}")

    print("\nRace condition, очікується 16000 видач:")
    print(f"  без Lock: {run_counter(safe=False)}")
    print(f"  з Lock:   {run_counter(safe=True)}")

    print("\nКеш статистики автора:")
    cache = AuthorStatisticsCache(catalog)
    timed_get(cache, author, "cold (miss)")
    timed_get(cache, author, "warm (hit)")
    catalog.add(Book("Нова книга", author, 2025, 1_000))
    timed_get(cache, author, "після зміни (miss)")
    timed_get(cache, author, "warm (hit)")
    print(f"  {cache.info()}")


if __name__ == "__main__":
    main()
