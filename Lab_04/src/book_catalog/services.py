"""Прикладний шар: сценарії роботи бібліотеки."""

from book_catalog.criteria import SearchCriterion
from book_catalog.models import Book, LibraryRegistry
from book_catalog.protocols import BookSource, BookStorage, Exporter, Notifier


class RegistrationService:
    """Додає книгу до сховища й каталогу та сповіщає про це."""

    def __init__(
        self, storage: BookStorage, registry: LibraryRegistry, notifier: Notifier
    ) -> None:
        self._storage = storage
        self._registry = registry
        self._notifier = notifier

    def register(self, book: Book, catalog: str) -> None:
        self._storage.add(book)
        self._registry.catalog(catalog).add(book)
        self._notifier.notify(f"Додано «{book.title}» до каталогу «{catalog}»")


class ReportingService:
    """Пошук і звіти; формат звіту визначає переданий Exporter."""

    def __init__(self, source: BookSource, exporter: Exporter) -> None:
        self._source = source
        self._exporter = exporter

    def search(self, criterion: SearchCriterion) -> list[Book]:
        return [book for book in self._source.all() if criterion.matches(book)]

    def largest(self) -> Book | None:
        return max(self._source.all(), key=lambda book: book.pages, default=None)

    def average_pages(self) -> float:
        books = self._source.all()
        return sum(book.pages.value for book in books) / len(books) if books else 0.0

    def report(self, criterion: SearchCriterion) -> str:
        return self._exporter.export(self.search(criterion))
