"""Ручний DI-контейнер: єдине місце, де обираються реалізації."""

from dataclasses import dataclass

from book_catalog.adapters import ConsoleNotifier, TextExporter
from book_catalog.models import Book, LibraryRegistry
from book_catalog.protocols import Exporter, Notifier
from book_catalog.repositories import InMemoryRepository
from book_catalog.services import RegistrationService, ReportingService


@dataclass(frozen=True, slots=True)
class Application:
    registry: LibraryRegistry
    books: InMemoryRepository[Book]
    registration: RegistrationService
    reporting: ReportingService


def build_application(
    exporter: Exporter | None = None, notifier: Notifier | None = None
) -> Application:
    registry = LibraryRegistry("Наукова бібліотека")
    books = InMemoryRepository[Book]()
    return Application(
        registry=registry,
        books=books,
        registration=RegistrationService(
            books, registry, notifier or ConsoleNotifier()
        ),
        reporting=ReportingService(books, exporter or TextExporter()),
    )
