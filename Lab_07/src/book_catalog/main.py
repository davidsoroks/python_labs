"""Демонстрація persistence layer на базі data/books.db."""

from pathlib import Path

from book_catalog import dbapi
from book_catalog.database import make_engine, make_session_factory
from book_catalog.exceptions import ConstraintError
from book_catalog.migrate import upgrade
from book_catalog.repositories import BookFilter
from book_catalog.services import LibraryService, NewBook

DATABASE = Path("data/books.db")

DEMO = {
    "Тарас Шевченко": [NewBook("Кобзар", 1840, 114)],
    "Іван Багряний": [
        NewBook("Тигролови", 1944, 304),
        NewBook("Сад Гетсиманський", 1950, 512),
    ],
    "Сергій Жадан": [
        NewBook("Ворошиловград", 2010, 448),
        NewBook("Інтернат", 2017, 336),
    ],
}


def main() -> None:
    DATABASE.parent.mkdir(exist_ok=True)
    DATABASE.unlink(missing_ok=True)  # демонстрація щоразу починається з нуля
    url = f"sqlite:///{DATABASE.as_posix()}"
    upgrade(url)
    engine = make_engine(url)
    service = LibraryService(make_session_factory(engine))

    for author, books in DEMO.items():
        service.add_author_with_books(author, books)
    print(f"Авторів: {len(service.list_authors())}, книг: {service.count()}")

    print("\nПошук за автором «ЖАДАН» (ORM):")
    for book in service.search(BookFilter(author="ЖАДАН")):
        print(f"  {book.id}. {book.title}, {book.year}, {book.pages} стор.")
    print("1940–1960:", [b.title for b in service.filter_by_year(1940, 1960)])

    largest = service.largest_book()
    print(f"Найбільша книга: {largest.title if largest else '—'}")
    print(f"Середня кількість сторінок: {service.average_pages():.1f}")

    print("\nUPDATE і DELETE:")
    print("  нова кількість сторінок:", service.update_book(1, pages=120).pages)
    service.delete_book(1)
    print("  залишилось книг:", service.count())

    print("\nСтатистика авторів (JOIN + GROUP BY):")
    for row in service.author_statistics():
        print(f"  {row.author:<18}{row.books} кн., середнє {row.average_pages}")

    print("\nТранзакція з помилкою в другій книзі:")
    try:
        service.add_author_with_books(
            "Леся Українка",
            [NewBook("Лісова пісня", 1912, 160), NewBook("Бояриня", 1914, 0)],
        )
    except ConstraintError as error:
        print(f"  ROLLBACK: {error}")
    print("  автори в базі:", [a.name for a in service.list_authors()])

    print("\nDB-API:")
    attack = "x' OR '1'='1"
    with dbapi.connect(DATABASE) as connection:
        print("  параметризований:", dbapi.find_by_author(connection, "Іван Багряний"))
        print(
            "  ін'єкція, '?':", len(dbapi.find_by_author(connection, attack)), "рядків"
        )
        unsafe = dbapi.find_by_author_unsafe(connection, attack)
        print("  ін'єкція, склеєний SQL:", len(unsafe), "рядків")
        print("\nСхема бази:")
        print("\n".join(dbapi.schema(connection)))
    engine.dispose()


if __name__ == "__main__":
    main()
