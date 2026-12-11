import pytest

from book_catalog.analytics import (
    average_pages,
    build_summary,
    count_genres,
    find_largest,
    pages_range,
)
from book_catalog.benchmark import run_benchmark
from book_catalog.data import BOOKS, generate_books
from book_catalog.decorators import HISTORY, log_operation
from book_catalog.processors import (
    create_isbn_index,
    create_pages_filter,
    create_year_filter,
    filter_books,
    find_by_author,
    find_linear,
    get_unique_authors,
    group_by_author,
    group_by_genre_and_century,
    run_pipeline,
    sort_books,
)


def test_index_matches_linear_search() -> None:
    index = create_isbn_index(BOOKS)
    for book in BOOKS:
        assert index[book["isbn"]] is find_linear(BOOKS, book["isbn"])
    assert find_linear(BOOKS, "немає") is None


def test_search_and_unique_authors() -> None:
    assert len(find_by_author(BOOKS, "ЖАДАН")) == 3
    assert len(get_unique_authors(BOOKS)) == 5


def test_closures_are_independent() -> None:
    long, short = create_pages_filter(500), create_pages_filter(100)
    assert len(filter_books(BOOKS, long)) == 1
    assert len(filter_books(BOOKS, short)) == len(BOOKS)


def test_filter_combines_args_and_kwargs() -> None:
    found = filter_books(BOOKS, create_year_filter(2000, 2020), genre="поезія")
    assert [book["title"] for book in found] == ["Життя Марії"]


def test_sort_and_pipeline() -> None:
    assert sort_books(BOOKS, "pages", reverse=True)[0]["pages"] == 512
    result = run_pipeline(BOOKS, lambda b: sort_books(b, "year"), lambda b: b[:2])
    assert [book["year"] for book in result] == [1840, 1912]


def test_grouping() -> None:
    assert len(group_by_author(BOOKS)["Іван Багряний"]) == 2
    assert group_by_genre_and_century(BOOKS)["поезія"] == {
        19: ["Кобзар"],
        21: ["Життя Марії"],
    }


def test_analytics() -> None:
    assert average_pages(*BOOKS) == pytest.approx(294.25)
    assert average_pages() == 0.0
    assert pages_range(BOOKS) == (114, 512)
    assert count_genres(BOOKS)["роман"] == 5
    assert find_largest([]) is None
    assert build_summary(BOOKS, source="test")["source"] == "test"


def test_decorator_keeps_metadata_and_history() -> None:
    @log_operation("тест")
    def sample() -> int:
        """Документація."""
        return 7

    assert sample() == 7
    assert sample.__name__ == "sample" and sample.__doc__ == "Документація."
    assert HISTORY[-1] == "тест (sample)"


def test_generated_data_is_reproducible() -> None:
    assert generate_books(20) == generate_books(20)
    assert len(run_benchmark((100,))) == 1
