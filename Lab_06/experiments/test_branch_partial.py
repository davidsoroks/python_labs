from book_catalog.catalog import classify_book


def test_two_categories() -> None:
    assert classify_book(700) == "велика"
    assert classify_book(300) == "середня"
