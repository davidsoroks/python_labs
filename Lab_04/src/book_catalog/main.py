"""Демонстраційний сценарій."""

from book_catalog.adapters import JsonExporter
from book_catalog.container import build_application
from book_catalog.criteria import ByAuthor, ByTitle, ByYears
from book_catalog.dto import BookPayload, book_from_payload
from book_catalog.exceptions import LibraryError
from book_catalog.services import ReportingService

PAYLOADS: list[tuple[str, BookPayload]] = [
    (
        "Класика",
        {
            "id": 1,
            "title": "Тигролови",
            "author_id": 1,
            "author": "Іван Багряний",
            "year": 1944,
            "publisher": "Прометей",
            "pages": 304,
        },
    ),
    (
        "Класика",
        {
            "id": 2,
            "title": "Сад Гетсиманський",
            "author_id": 1,
            "author": "Іван Багряний",
            "year": 1950,
            "publisher": "Україна",
            "pages": 512,
        },
    ),
    (
        "Сучасна проза",
        {
            "id": 3,
            "title": "Ворошиловград",
            "author_id": 2,
            "author": "Сергій Жадан",
            "year": 2010,
            "publisher": "Фоліо",
            "pages": 448,
        },
    ),
    (
        "Сучасна проза",
        {
            "id": 4,
            "title": "Інтернат",
            "author_id": 2,
            "author": "Сергій Жадан",
            "year": 2017,
            "publisher": "Meridian Czernowitz",
            "pages": 336,
            "file_format": "epub",
        },
    ),
]


def main() -> None:
    app = build_application()
    for catalog_name, payload in PAYLOADS:
        app.registration.register(book_from_payload(payload), catalog_name)

    print(f"\n{app.registry.name}: книг — {len(app.registry)}")
    for catalog in app.registry.catalogs:
        print(f"{catalog.name} (книг: {len(catalog)}, {catalog.total_pages})")
        for book in catalog:
            print(f"  {book}")

    print("\nЗа автором «багряний»:")
    print(app.reporting.report(ByAuthor("багряний")))
    print("\nЖадан, 2015–2020 (критерії поєднано через &):")
    print(app.reporting.report(ByAuthor("жадан") & ByYears(2015, 2020)))
    print("\nНайбільша книга:", app.reporting.largest())
    print(f"Середня кількість сторінок: {app.reporting.average_pages():.1f}")

    print("\nТой самий сервіс з іншим exporter (JSON):")
    print(ReportingService(app.books, JsonExporter()).report(ByTitle("інтернат")))

    print("\nКонтроль помилок:")
    for action in (
        lambda: app.registration.register(app.books.get(1), "Класика"),
        lambda: setattr(app.books.get(1), "title", "   "),
        lambda: app.books.get(99),
    ):
        try:
            action()
        except LibraryError as error:
            print(f"  {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
