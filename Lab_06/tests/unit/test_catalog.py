"""Пошук, фільтрація, статистика та взаємодія із залежностями."""

from pathlib import Path
from unittest.mock import Mock, create_autospec

import pytest

from book_catalog.catalog import CatalogService, classify_book
from book_catalog.exceptions import DataExportError, DuplicateBookError
from book_catalog.exporters import JsonExporter
from book_catalog.models import Book
from book_catalog.repository import InMemoryBookRepository
from tests.conftest import BookFactory


@pytest.fixture
def exporter() -> Mock:
    mock = create_autospec(JsonExporter, instance=True)
    mock.export.return_value = 2
    return mock  # type: ignore[no-any-return]


@pytest.fixture
def service(repository: InMemoryBookRepository, exporter: Mock) -> CatalogService:
    return CatalogService(repository, exporter)


@pytest.mark.parametrize(
    ("query", "expected"),
    [("багряний", 2), (" ЖАДАН ", 1), ("Українка", 0)],
)
def test_find_by_author(service: CatalogService, query: str, expected: int) -> None:
    assert len(service.find_by_author(query)) == expected


def test_find_by_title(service: CatalogService) -> None:
    assert [b.title for b in service.find_by_title("гетс")] == ["Сад Гетсиманський"]


def test_year_filter_includes_both_bounds(service: CatalogService) -> None:
    assert [b.year for b in service.filter_by_year(1944, 1950)] == [1944, 1950]
    assert service.filter_by_year(1951, 2016) == []


def test_reversed_year_range_is_rejected(service: CatalogService) -> None:
    with pytest.raises(ValueError, match="більший"):
        service.filter_by_year(2000, 1990)


def test_statistics(service: CatalogService) -> None:
    largest = service.largest()
    assert largest is not None and largest.title == "Сад Гетсиманський"
    assert service.average_pages() == pytest.approx(384.0)


def test_empty_catalog(exporter: Mock) -> None:
    service = CatalogService(InMemoryBookRepository(), exporter)
    assert service.largest() is None
    assert service.average_pages() == 0.0
    assert service.find_by_author("будь-хто") == []


def test_duplicate_isbn_does_not_change_state(
    service: CatalogService, repository: InMemoryBookRepository, books: list[Book]
) -> None:
    with pytest.raises(DuplicateBookError):
        service.add(books[0])
    assert len(repository.all()) == 3


def test_service_reads_mock_repository(
    book_factory: BookFactory, exporter: Mock
) -> None:
    repository = create_autospec(InMemoryBookRepository, instance=True)
    repository.all.return_value = [book_factory(pages=100), book_factory(pages=201)]
    assert CatalogService(repository, exporter).average_pages() == pytest.approx(150.5)
    repository.all.assert_called_once_with()


def test_export_passes_only_selected_books(
    service: CatalogService, exporter: Mock, books: list[Book]
) -> None:
    path = Path("report.json")
    assert service.export_author("Багряний", path) == 2
    exporter.export.assert_called_once_with(books[:2], path)


def test_export_failure_is_propagated(service: CatalogService, exporter: Mock) -> None:
    exporter.export.side_effect = DataExportError("диск заповнено")
    with pytest.raises(DataExportError, match="диск"):
        service.export_author("Багряний", Path("report.json"))


def test_empty_result_is_not_exported(service: CatalogService, exporter: Mock) -> None:
    assert service.export_author("невідомий", Path("report.json")) == 0
    exporter.export.assert_not_called()


@pytest.mark.parametrize(
    ("pages", "expected"),
    [(1, "мала"), (149, "мала"), (150, "середня"), (499, "середня"), (500, "велика")],
)
def test_classify_book_boundaries(pages: int, expected: str) -> None:
    assert classify_book(pages) == expected
