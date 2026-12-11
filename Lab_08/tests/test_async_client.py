"""Клієнт перевіряється без мережі: httpx.MockTransport і ASGITransport."""

import asyncio

import httpx
import pytest

from book_catalog.api import create_app
from book_catalog.client import CatalogClient
from book_catalog.config import ClientSettings

FAST = ClientSettings(base_url="http://test", backoff=0.001, concurrency=2)


@pytest.mark.asyncio
async def test_results_keep_order_and_isolate_errors() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        author_id = int(request.url.path.split("/")[2])
        if author_id == 2:
            return httpx.Response(404)
        return httpx.Response(200, json=[{"id": author_id}])

    async with CatalogClient(FAST, httpx.MockTransport(handler)) as client:
        results = await client.books_of_authors([3, 2, 1])
    assert results == [
        {"author_id": 3, "books": [{"id": 3}]},
        {"author_id": 2, "error": "HTTP 404"},
        {"author_id": 1, "books": [{"id": 1}]},
    ]


@pytest.mark.asyncio
async def test_retry_until_success() -> None:
    statuses = iter([503, 500, 200])
    transport = httpx.MockTransport(lambda _: httpx.Response(next(statuses), json=[]))
    async with CatalogClient(FAST, transport) as client:
        assert await client.get_json("/books") == []
    assert next(statuses, None) is None


@pytest.mark.asyncio
@pytest.mark.parametrize(("status", "expected_calls"), [(404, 1), (503, 3)])
async def test_only_server_errors_are_retried(status: int, expected_calls: int) -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(status)

    async with CatalogClient(FAST, httpx.MockTransport(handler)) as client:
        with pytest.raises(httpx.HTTPStatusError):
            await client.get_json("/books")
    assert calls == expected_calls


@pytest.mark.asyncio
async def test_network_error_is_reported() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("немає з'єднання")

    async with CatalogClient(FAST, httpx.MockTransport(handler)) as client:
        result = await client.books_of_author(1)
    assert result == {"author_id": 1, "error": "ConnectError"}


@pytest.mark.asyncio
async def test_semaphore_limits_concurrency() -> None:
    active = peak = 0

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.01)
        active -= 1
        return httpx.Response(200, json=[])

    async with CatalogClient(FAST, httpx.MockTransport(handler)) as client:
        await client.books_of_authors(range(1, 9))
    assert peak == 2


async def slow_handler(request: httpx.Request) -> httpx.Response:
    await asyncio.sleep(1)
    return httpx.Response(200, json=[])


@pytest.mark.asyncio
async def test_batch_endpoint_calls_real_api(url: str) -> None:
    """Пакетний endpoint звертається до другого екземпляра API в пам'яті."""
    upstream = create_app(url)
    async with upstream.router.lifespan_context(upstream):
        app = create_app(url, FAST, httpx.ASGITransport(app=upstream))
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://test"
            ) as http,
        ):
            response = await http.post("/authors/batch", json={"author_ids": [2, 99]})
    assert response.status_code == 200
    first, second = response.json()
    assert [book["title"] for book in first["books"]] == [
        "Тигролови",
        "Сад Гетсиманський",
    ]
    assert second == {"author_id": 99, "books": [], "error": "HTTP 404"}


@pytest.mark.asyncio
async def test_batch_timeout_returns_504(url: str) -> None:
    settings = ClientSettings(base_url="http://test", total_timeout=0.02)
    app = create_app(url, settings, httpx.MockTransport(slow_handler))
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as http,
    ):
        response = await http.post("/authors/batch", json={"author_ids": [1]})
    assert response.status_code == 504
