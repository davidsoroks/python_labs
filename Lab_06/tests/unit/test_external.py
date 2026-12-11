"""Асинхронний зовнішній каталог."""

from unittest.mock import AsyncMock, call

import pytest

from book_catalog.exceptions import ExternalCatalogError, RecordValidationError
from book_catalog.external import ExternalCatalog
from book_catalog.models import Book, ProcessingConfig


@pytest.fixture
def sleep(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    """Замінює реальне очікування, щоб тест retry був миттєвим."""
    mock = AsyncMock()
    monkeypatch.setattr("book_catalog.external.asyncio.sleep", mock)
    return mock


@pytest.mark.asyncio
async def test_book_is_loaded(books: list[Book], rules: ProcessingConfig) -> None:
    client = AsyncMock()
    client.fetch.return_value = books[0].to_dict()
    assert await ExternalCatalog(client, rules).get_book(books[0].isbn) == books[0]
    client.fetch.assert_awaited_once_with(books[0].isbn)


@pytest.mark.asyncio
async def test_retry_after_temporary_failure(
    books: list[Book], rules: ProcessingConfig, sleep: AsyncMock
) -> None:
    client = AsyncMock()
    client.fetch.side_effect = [ConnectionError(), books[0].to_dict()]
    assert await ExternalCatalog(client, rules).get_book("1") == books[0]
    assert client.fetch.await_count == 2
    sleep.assert_awaited_once_with(0.1)


@pytest.mark.asyncio
async def test_permanent_failure(rules: ProcessingConfig, sleep: AsyncMock) -> None:
    client = AsyncMock()
    client.fetch.side_effect = ConnectionError("Network error")
    with pytest.raises(ExternalCatalogError) as info:
        await ExternalCatalog(client, rules).get_book("1")
    assert isinstance(info.value.__cause__, ConnectionError)
    assert client.fetch.await_count == 3
    assert sleep.await_args_list == [call(0.1), call(0.2)]


@pytest.mark.asyncio
async def test_invalid_data_is_not_retried(rules: ProcessingConfig) -> None:
    client = AsyncMock()
    client.fetch.return_value = {"isbn": "123"}
    with pytest.raises(RecordValidationError):
        await ExternalCatalog(client, rules).get_book("123")
    client.fetch.assert_awaited_once()


@pytest.mark.asyncio
async def test_zero_attempts(rules: ProcessingConfig) -> None:
    with pytest.raises(ValueError, match="спроб"):
        await ExternalCatalog(AsyncMock(), rules, attempts=0).get_book("1")
