from typing import Any

import pytest
from fastapi.testclient import TestClient

BOOK = {"title": "Месопотамія", "author_id": 3, "year": 2014, "pages": 368}


def test_root_and_openapi(client: TestClient) -> None:
    assert client.get("/").json()["docs"] == "/docs"
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/books", "/books/{book_id}", "/authors/{author_id}/books"} <= set(paths)


def test_create_and_get_book(client: TestClient) -> None:
    created = client.post("/books", json=BOOK | {"isbn": "9780306406157"})
    assert created.status_code == 201
    body = created.json()
    assert body["author"] == {"id": 3, "name": "Сергій Жадан"}
    assert client.get(created.headers["location"]).json() == body


def test_create_author(client: TestClient) -> None:
    created = client.post("/authors", json={"name": "  Леся Українка "})
    assert created.status_code == 201
    assert created.json()["name"] == "Леся Українка"
    assert client.post("/authors", json={"name": "Леся Українка"}).status_code == 409
    assert len(client.get("/authors").json()) == 4


@pytest.mark.parametrize(
    ("params", "titles"),
    [
        ({"author": "БАГРЯНИЙ"}, ["Тигролови", "Сад Гетсиманський"]),
        ({"year_from": 1944, "year_to": 1950}, ["Тигролови", "Сад Гетсиманський"]),
        ({"title": "інтер"}, ["Інтернат"]),
        ({"sort": "pages", "descending": True, "limit": 1}, ["Сад Гетсиманський"]),
        ({"sort": "year", "limit": 2, "offset": 3}, ["Ворошиловград", "Інтернат"]),
    ],
)
def test_query_parameters(
    client: TestClient, params: dict[str, Any], titles: list[str]
) -> None:
    response = client.get("/books", params=params)
    assert response.status_code == 200
    assert [book["title"] for book in response.json()] == titles


def test_update_book(client: TestClient) -> None:
    response = client.patch("/books/1", json={"pages": 120})
    assert response.status_code == 200
    assert (response.json()["pages"], response.json()["title"]) == (120, "Кобзар")


def test_delete_book(client: TestClient) -> None:
    response = client.delete("/books/1")
    assert (response.status_code, response.content) == (204, b"")
    assert client.get("/books/1").status_code == 404


def test_statistics(client: TestClient) -> None:
    body = client.get("/books/statistics").json()
    assert (body["books_count"], body["average_pages"]) == (5, 342.8)
    assert body["largest_book"]["title"] == "Сад Гетсиманський"


def test_author_books(client: TestClient) -> None:
    assert len(client.get("/authors/2/books").json()) == 2
    assert client.get("/authors/99/books").status_code == 404


@pytest.mark.parametrize(
    "changes",
    [
        {"title": " "},
        {"year": 1449},
        {"year": 2101},
        {"pages": 0},
        {"pages": "багато"},
        {"isbn": "123"},
        {"isbn": "9780306406158"},
        {"rating": 5},
    ],
)
def test_invalid_book_is_rejected(client: TestClient, changes: dict[str, Any]) -> None:
    assert client.post("/books", json=BOOK | changes).status_code == 422


@pytest.mark.parametrize("changes", [{}, {"title": None}, {"pages": -1}])
def test_invalid_patch_is_rejected(client: TestClient, changes: dict[str, Any]) -> None:
    assert client.patch("/books/1", json=changes).status_code == 422


def test_isbn_can_be_cleared(client: TestClient) -> None:
    assert client.patch("/books/1", json={"isbn": "9780306406157"}).is_success
    assert client.patch("/books/1", json={"isbn": None}).json()["isbn"] is None


@pytest.mark.parametrize(
    ("method", "path", "json", "code", "error"),
    [
        ("GET", "/books/999", None, 404, "not_found"),
        ("DELETE", "/books/999", None, 404, "not_found"),
        ("PATCH", "/books/999", {"pages": 10}, 404, "not_found"),
        ("POST", "/books", BOOK | {"author_id": 999}, 404, "not_found"),
        (
            "POST",
            "/books",
            {"title": "Інтернат", "author_id": 3, "year": 2017, "pages": 1},
            409,
            "conflict",
        ),
    ],
)
def test_structured_errors(
    client: TestClient,
    method: str,
    path: str,
    json: dict[str, Any] | None,
    code: int,
    error: str,
) -> None:
    response = client.request(method, path, json=json)
    assert response.status_code == code
    assert response.json()["error"] == error


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"sort": "author"}])
def test_invalid_query(client: TestClient, params: dict[str, Any]) -> None:
    assert client.get("/books", params=params).status_code == 422
