from dataclasses import FrozenInstanceError

import pytest

from book_catalog.adapters import JsonExporter, MemoryNotifier, TextExporter
from book_catalog.container import Application, build_application
from book_catalog.criteria import ByAuthor, ByTitle, ByYears
from book_catalog.design import ComposedProcessor, CsvProcessor, InjectedService
from book_catalog.dto import book_from_payload, book_to_payload
from book_catalog.exceptions import (
    DuplicateItemError,
    InvalidValueError,
    ItemNotFoundError,
)
from book_catalog.main import PAYLOADS
from book_catalog.models import Author, BookCatalog, ElectronicBook, LibraryItem
from book_catalog.protocols import Exporter, Notifier
from book_catalog.repositories import InMemoryRepository
from book_catalog.value_objects import PageCount, PublicationInfo


@pytest.fixture
def notifier() -> MemoryNotifier:
    return MemoryNotifier()


@pytest.fixture
def app(notifier: MemoryNotifier) -> Application:
    application = build_application(notifier=notifier)
    for catalog, payload in PAYLOADS:
        application.registration.register(book_from_payload(payload), catalog)
    return application


def test_page_count_behaves_as_value() -> None:
    assert PageCount(100) + PageCount(50) == PageCount(150)
    assert PageCount(10) < PageCount(20) >= PageCount(20)
    with pytest.raises(FrozenInstanceError):
        PageCount(1).value = 2  # type: ignore[misc]


@pytest.mark.parametrize("year", [1449, 2101])
def test_publication_year_is_validated(year: int) -> None:
    with pytest.raises(InvalidValueError):
        PublicationInfo(year, "Фоліо")


def test_abstract_item_cannot_be_created() -> None:
    with pytest.raises(TypeError):
        LibraryItem(1, "Назва", PublicationInfo(2000, "Фоліо"))  # type: ignore


def test_title_property_protects_state(app: Application) -> None:
    book = app.books.get(1)
    with pytest.raises(InvalidValueError):
        book.title = "  "
    assert book.title == "Тигролови"


def test_catalog_is_container(app: Application) -> None:
    catalog = app.registry.catalog("Класика")
    assert len(catalog) == 2
    assert app.books.get(1) in catalog and app.books.get(3) not in catalog
    assert catalog[1].title == "Сад Гетсиманський"
    assert catalog.total_pages == PageCount(816)
    assert len(BookCatalog("Порожній")) == 0


def test_search_strategies(app: Application) -> None:
    assert len(app.reporting.search(ByAuthor("жадан"))) == 2
    assert len(app.reporting.search(ByTitle("сад"))) == 1
    both = app.reporting.search(ByAuthor("жадан") & ByYears(2015, 2020))
    assert [book.title for book in both] == ["Інтернат"]


def test_reporting(app: Application) -> None:
    largest = app.reporting.largest()
    assert largest is not None and largest.title == "Сад Гетсиманський"
    assert app.reporting.average_pages() == pytest.approx(400)
    assert build_application().reporting.largest() is None


def test_registration_notifies_and_rejects_duplicates(
    app: Application, notifier: MemoryNotifier
) -> None:
    assert len(notifier.messages) == 4
    with pytest.raises(DuplicateItemError):
        app.registration.register(app.books.get(1), "Класика")
    assert len(notifier.messages) == 4


def test_generic_repository_with_another_type() -> None:
    authors = InMemoryRepository[Author]()
    authors.add(Author(1, "Леся Українка"))
    assert authors.remove(1).name == "Леся Українка"
    with pytest.raises(ItemNotFoundError) as info:
        authors.get(1)
    assert isinstance(info.value.__cause__, KeyError)


def test_payload_round_trip() -> None:
    for _, payload in PAYLOADS:
        assert book_to_payload(book_from_payload(payload)) == {
            **payload,
            **({"file_format": "EPUB"} if "file_format" in payload else {}),
        }
    assert isinstance(book_from_payload(PAYLOADS[3][1]), ElectronicBook)


def test_structural_typing(notifier: MemoryNotifier) -> None:
    assert isinstance(JsonExporter(), Exporter)
    assert isinstance(TextExporter(), Exporter)
    assert isinstance(notifier, Notifier)
    assert not isinstance(notifier, Exporter)


def test_design_variants(notifier: MemoryNotifier) -> None:
    InjectedService(notifier).add("Місто")
    assert notifier.messages == ["Додано Місто"]
    composed = ComposedProcessor(lambda line: line.split(";"), "/".join)
    assert CsvProcessor().process("а,б") == "а | б"
    assert composed.process("а;б") == "а/б"
