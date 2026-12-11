"""Точка входу: консольне меню каталогу книг."""

from book_catalog.exceptions import BookCatalogError
from book_catalog.models import Book
from book_catalog.services import (
    add_book,
    calculate_average_pages,
    filter_by_year,
    find_by_author,
    find_largest_book,
    search,
    sort_by_year,
)
from book_catalog.validators import parse_int, parse_pages, parse_text, parse_year

MENU = """
===== Система обліку книг =====
1. Показати всі книги
2. Додати книгу
3. Пошук за автором
4. Фільтр за роком видання
5. Найбільша книга
6. Середня кількість сторінок
7. Розширений пошук
0. Вихід"""


def create_demo_books() -> list[Book]:
    return [
        Book("Кобзар", "Тарас Шевченко", 1840, 114),
        Book("Тигролови", "Іван Багряний", 1944, 304),
        Book("Сад Гетсиманський", "Іван Багряний", 1950, 512),
        Book("Місто", "Валер'ян Підмогильний", 1928, 296),
        Book("Ворошиловград", "Сергій Жадан", 2010, 448),
        Book("Інтернат", "Сергій Жадан", 2017, 336),
    ]


def print_books(books: list[Book]) -> None:
    if not books:
        print("Нічого не знайдено.")
        return
    print(f"\n{'Назва':<22}{'Автор':<26}{'Рік':>6}{'Стор.':>8}")
    print("-" * 62)
    for book in books:
        print(f"{book.title:<22}{book.author:<26}{book.year:>6}{book.pages:>8}")


def read_book() -> Book:
    return Book(
        title=parse_text(input("Назва: "), "назва"),
        author=parse_text(input("Автор: "), "автор"),
        year=parse_year(input("Рік видання: ")),
        pages=parse_pages(input("Кількість сторінок: ")),
    )


def handle_command(command: str, books: list[Book]) -> None:
    if command == "1":
        print_books(sort_by_year(books))
    elif command == "2":
        book = read_book()
        add_book(books, book)
        print(f"Додано: {book.label}")
    elif command == "3":
        print_books(find_by_author(books, parse_text(input("Автор: "), "автор")))
    elif command == "4":
        start = parse_int(input("Від року: "), "від року")
        end = parse_int(input("До року: "), "до року")
        print_books(sort_by_year(filter_by_year(books, start, end)))
    elif command == "5":
        largest = find_largest_book(books)
        if largest is None:
            print("Каталог порожній.")
        else:
            print(f"Найбільша книга: {largest.label}, {largest.pages} стор.")
    elif command == "6":
        print(f"Середня кількість сторінок: {calculate_average_pages(books):.2f}")
    elif command == "7":
        author = input("Автор (Enter — будь-який): ")
        title = input("Частина назви (Enter — будь-яка): ")
        min_pages = parse_int(input("Мінімум сторінок: ") or "0", "мінімум сторінок")
        print_books(search(books, author=author, title=title, min_pages=min_pages))
    else:
        print("Невідома команда.")


def main() -> None:
    books = create_demo_books()
    while True:
        print(MENU)
        command = input("Оберіть команду: ").strip()
        if command == "0":
            print("До побачення!")
            return
        try:
            handle_command(command, books)
        except BookCatalogError as error:
            print(f"Помилка: {error}")


if __name__ == "__main__":
    main()
