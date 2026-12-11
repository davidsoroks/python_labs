"""Демонстрація потокового конвеєра каталогу книг."""

from itertools import islice
from pathlib import Path

from book_catalog.analytics import (
    calculate_statistics,
    count_by_decade,
    page_differences,
    running_average,
)
from book_catalog.batches import batched
from book_catalog.generator import generate_catalog
from book_catalog.iterators import YearRange, flatten_sections, inventory_numbers
from book_catalog.models import BookRecord, StreamStats
from book_catalog.pipeline import build_pipeline, export_jsonl, first_books_after

ROOT = Path.cwd()
SAMPLE = ROOT / "data" / "sample.csv"
LARGE = ROOT / "data" / "books_100k.csv"
OUTPUT = ROOT / "output" / "zhadan.jsonl"


def show(book: BookRecord) -> None:
    print(f"  {book.isbn}  {book.title:<22}{book.author:<24}{book.year}{book.pages:>6}")


def demo_sample() -> None:
    stats = StreamStats()
    print("Коректні записи sample.csv:")
    for book in build_pipeline(SAMPLE, stats=stats):
        show(book)
    print(f"Коректних: {stats.valid}, пропущено: {stats.invalid}")

    averages = running_average(build_pipeline(SAMPLE))
    print("Streaming average:", ", ".join(f"{value:.1f}" for value in averages))
    print("Різниця сторінок (pairwise):", *page_differences(build_pipeline(SAMPLE)))


def demo_large() -> None:
    if not LARGE.exists():
        generate_catalog(LARGE, 100_000)
    print("\nПерші 3 книги після 2020 року:")
    for book in first_books_after(LARGE, 2020, 3):
        show(book)

    stats = StreamStats()
    result = calculate_statistics(build_pipeline(LARGE, stats=stats))
    print(f"\nОброблено: {stats.valid} коректних, {stats.invalid} некоректних")
    print(f"Середня кількість сторінок: {result.average_pages:.2f}")
    if result.largest:
        print("Найбільша книга:")
        show(result.largest)

    sizes = [len(batch) for batch in batched(build_pipeline(LARGE), 25_000)]
    print("Розміри пакетів:", sizes)
    decades = count_by_decade(build_pipeline(LARGE, year_from=1990))
    print("За десятиліттями:", dict(decades))

    total = sum(book.pages for book in build_pipeline(LARGE, author="жадан"))
    exported = export_jsonl(build_pipeline(LARGE, author="жадан"), OUTPUT)
    print(f"Сергій Жадан: {total} стор., експортовано {exported} книг")


def demo_iterators() -> None:
    print("\nВласний iterator:", *YearRange(2021, 2025))
    print("Нескінченний генератор + islice:", *islice(inventory_numbers(), 3))
    sections = ["Проза", ["Роман", ["Повість", "Новела"]], "Поезія"]
    print("Рекурсивний yield from:", *flatten_sections(sections))


def main() -> None:
    demo_sample()
    demo_large()
    demo_iterators()


if __name__ == "__main__":
    main()
