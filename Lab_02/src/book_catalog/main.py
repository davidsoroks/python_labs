"""Демонстрація обробки каталогу книг."""

import json

from book_catalog.analytics import average_by_author, build_summary, pages_range
from book_catalog.data import BOOKS, FIELDS, BookRecord
from book_catalog.decorators import HISTORY, measure_time
from book_catalog.processors import (
    create_isbn_index,
    create_pages_filter,
    create_year_filter,
    filter_books,
    find_by_author,
    get_unique_authors,
    group_by_author,
    group_by_genre_and_century,
    run_pipeline,
    sort_books,
)


def print_books(title: str, books: list[BookRecord]) -> None:
    print(f"\n{title}:")
    for book in books:
        print(
            f"  {book['isbn']}  {book['title']:<20}{book['author']:<24}"
            f"{book['year']:>5}{book['pages']:>6}"
        )


@measure_time
def process_catalog(books: list[BookRecord]) -> dict[str, object]:
    return build_summary(books, source="demo", fields=len(FIELDS))


def main() -> None:
    print_books("Каталог за роком", sort_books(BOOKS, "year"))
    print("\nАвтори (set):", ", ".join(sorted(get_unique_authors(BOOKS))))
    print("Пошук B-005 (dict):", create_isbn_index(BOOKS)["B-005"]["title"])
    print_books("Пошук за автором «Жадан»", find_by_author(BOOKS, "жадан"))

    is_long = create_pages_filter(300)
    print_books("Романи від 300 стор.", filter_books(BOOKS, is_long, genre="роман"))

    print("\nКількість книг за авторами:")
    for author, items in group_by_author(BOOKS).items():
        print(f"  {author:<24}{len(items)}")
    print("Середня кількість сторінок:")
    for author, average in average_by_author(BOOKS).items():
        print(f"  {author:<24}{average:.1f}")
    print("Жанр → століття:", group_by_genre_and_century(BOOKS))
    print("Мінімум і максимум сторінок (tuple):", pages_range(BOOKS))

    modern = run_pipeline(
        BOOKS,
        lambda books: filter_books(books, create_year_filter(1940, 2020), is_long),
        lambda books: sort_books(books, "pages", reverse=True),
    )
    print_books("Pipeline: 1940–2020, від 300 стор., за спаданням", modern)

    print("\nПідсумок:")
    print(json.dumps(process_catalog(BOOKS), ensure_ascii=False, indent=2))
    print("\nОстанні операції (deque):", *HISTORY, sep="\n  ")


if __name__ == "__main__":
    main()
