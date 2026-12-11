from itertools import islice
from pathlib import Path

import pytest

from book_catalog.analytics import (
    calculate_statistics,
    count_by_decade,
    page_differences,
    running_average,
)
from book_catalog.batches import batched
from book_catalog.experiments import eager_average, lazy_average
from book_catalog.filters import filter_books, find_first, validate_books
from book_catalog.generator import generate_catalog
from book_catalog.iterators import YearRange, flatten_sections, inventory_numbers
from book_catalog.models import BookRecord, StreamStats
from book_catalog.pipeline import build_pipeline, export_jsonl, first_books_after

BOOKS = [
    BookRecord("1", "А", "Автор Один", 1995, 100),
    BookRecord("2", "Б", "Автор Два", 2001, 300),
    BookRecord("3", "В", "Автор Один", 2005, 200),
]


@pytest.fixture
def catalog(tmp_path: Path) -> Path:
    path = tmp_path / "books.csv"
    generate_catalog(path, 1_000, invalid_every=100)
    return path


def test_custom_iterator_is_one_shot() -> None:
    years = YearRange(2020, 2022)
    assert iter(years) is years
    assert list(years) == [2020, 2021, 2022]
    assert list(years) == []


def test_infinite_and_recursive_generators() -> None:
    assert list(islice(inventory_numbers("A"), 2)) == ["A-000001", "A-000002"]
    assert list(flatten_sections(["а", ["б", ["в"]]])) == ["а", "б", "в"]


def test_invalid_records_are_counted(catalog: Path) -> None:
    stats = StreamStats()
    assert sum(1 for _ in build_pipeline(catalog, stats=stats)) == 990
    assert (stats.valid, stats.invalid) == (990, 10)


def test_missing_column_is_invalid() -> None:
    stats = StreamStats()
    assert list(validate_books([{"isbn": "1"}], stats)) == []
    assert stats.invalid == 1


def test_filter_by_author_and_year() -> None:
    assert [b.isbn for b in filter_books(BOOKS, author="один")] == ["1", "3"]
    assert [b.isbn for b in filter_books(BOOKS, year_from=2000, year_to=2001)] == ["2"]


def test_first_books_after_year(catalog: Path) -> None:
    found = first_books_after(catalog, 2000, 5)
    assert len(found) == 5
    assert all(book.year > 2000 for book in found)


def test_lazy_search_stops_early() -> None:
    consumed = []

    def source() -> "object":
        for book in BOOKS:
            consumed.append(book.isbn)
            yield book

    found = find_first(source(), lambda book: book.pages == 300)  # type: ignore
    assert found == BOOKS[1]
    assert consumed == ["1", "2"]


def test_statistics() -> None:
    stats = calculate_statistics(BOOKS)
    assert stats.average_pages == pytest.approx(200)
    assert stats.largest == BOOKS[1]
    assert stats.authors["Автор Один"] == 2
    assert calculate_statistics([]).average_pages == 0.0
    assert list(running_average(BOOKS)) == [100, 200, 200]
    assert list(page_differences(BOOKS)) == [200, -100]
    assert list(count_by_decade(BOOKS)) == [(1990, 1), (2000, 2)]


def test_batches() -> None:
    assert [len(batch) for batch in batched(range(10), 4)] == [4, 4, 2]
    with pytest.raises(ValueError):
        next(batched([1], 0))


def test_pipeline_joins_files_and_exports(catalog: Path, tmp_path: Path) -> None:
    output = tmp_path / "out" / "books.jsonl"
    assert export_jsonl(build_pipeline(catalog, catalog), output) == 1_980
    assert len(output.read_text(encoding="utf-8").splitlines()) == 1_980


def test_author_normalization_keeps_apostrophe(tmp_path: Path) -> None:
    path = tmp_path / "one.csv"
    path.write_text(
        "isbn,title,author,year,pages\n1,Місто,валер'ян підмогильний,1928,296\n",
        encoding="utf-8",
    )
    assert next(build_pipeline(path)).author == "Валер'ян Підмогильний"


def test_eager_and_lazy_agree(catalog: Path) -> None:
    assert eager_average(catalog) == pytest.approx(lazy_average(catalog))
