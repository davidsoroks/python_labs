"""REST API каталогу книг."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Any

import httpx
from fastapi import Depends, FastAPI, Query, Request, Response, status
from fastapi.responses import JSONResponse

from book_catalog.client import CatalogClient
from book_catalog.config import ClientSettings
from book_catalog.database import database_url, make_engine, make_session_factory
from book_catalog.exceptions import ConstraintError, NotFoundError
from book_catalog.repositories import BookFilter, SortField
from book_catalog.schemas import (
    AuthorBooks,
    AuthorCreate,
    AuthorResponse,
    AuthorsBatchRequest,
    BookCreate,
    BookResponse,
    BookUpdate,
    ErrorResponse,
    StatisticsResponse,
)
from book_catalog.services import LibraryService, NewBook


def get_service(request: Request) -> LibraryService:
    service: LibraryService = request.app.state.service
    return service


def get_client(request: Request) -> CatalogClient:
    client: CatalogClient = request.app.state.client
    return client


Service = Annotated[LibraryService, Depends(get_service)]
Client = Annotated[CatalogClient, Depends(get_client)]
NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorResponse}}
CONFLICT: dict[int | str, dict[str, Any]] = {409: {"model": ErrorResponse}}


def error_response(code: int, error: str, detail: str) -> JSONResponse:
    return JSONResponse({"error": error, "detail": detail}, status_code=code)


def create_app(
    url: str | None = None,
    settings: ClientSettings | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
) -> FastAPI:
    """Фабрика застосунку: тести передають власну базу і transport."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = make_engine(url or database_url())
        app.state.service = LibraryService(make_session_factory(engine))
        async with CatalogClient(settings or ClientSettings(), transport) as client:
            app.state.client = client
            yield
        engine.dispose()

    app = FastAPI(
        title="Book Catalog API",
        version="0.8.0",
        description="Система обліку книг: лабораторна робота №8, варіант 2",
        lifespan=lifespan,
    )

    @app.exception_handler(NotFoundError)
    async def handle_not_found(request: Request, error: NotFoundError) -> JSONResponse:
        return error_response(404, "not_found", str(error))

    @app.exception_handler(ConstraintError)
    async def handle_conflict(request: Request, error: ConstraintError) -> JSONResponse:
        return error_response(409, "conflict", str(error))

    # Обробники з базою оголошено через def: SQLAlchemy тут синхронний, і FastAPI
    # виконує їх у пулі потоків, не блокуючи event loop.

    @app.get("/", tags=["service"])
    async def root() -> dict[str, str]:
        return {"name": "Book Catalog API", "docs": "/docs"}

    @app.get("/books", response_model=list[BookResponse], tags=["books"])
    def list_books(
        service: Service,
        author: Annotated[str | None, Query(max_length=120)] = None,
        title: Annotated[str | None, Query(max_length=200)] = None,
        year_from: int | None = None,
        year_to: int | None = None,
        sort: SortField = "id",
        descending: bool = False,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        offset: Annotated[int, Query(ge=0)] = 0,
    ) -> Any:
        return service.search(
            BookFilter(author, title, year_from, year_to),
            sort=sort,
            descending=descending,
            limit=limit,
            offset=offset,
        )

    # має стояти перед /books/{book_id}, інакше "statistics" сприйметься як id
    @app.get("/books/statistics", response_model=StatisticsResponse, tags=["books"])
    def statistics(service: Service) -> Any:
        return {
            "books_count": service.count(),
            "average_pages": round(service.average_pages(), 2),
            "largest_book": service.largest_book(),
        }

    @app.get(
        "/books/{book_id}",
        response_model=BookResponse,
        responses=NOT_FOUND,
        tags=["books"],
    )
    def get_book(book_id: int, service: Service) -> Any:
        return service.get_book(book_id)

    @app.post(
        "/books",
        response_model=BookResponse,
        status_code=status.HTTP_201_CREATED,
        responses=NOT_FOUND | CONFLICT,
        tags=["books"],
    )
    def create_book(data: BookCreate, service: Service, response: Response) -> Any:
        book = service.add_book(
            data.author_id, NewBook(data.title, data.year, data.pages, data.isbn)
        )
        response.headers["Location"] = f"/books/{book.id}"
        return book

    @app.patch(
        "/books/{book_id}",
        response_model=BookResponse,
        responses=NOT_FOUND | CONFLICT,
        tags=["books"],
    )
    def update_book(book_id: int, data: BookUpdate, service: Service) -> Any:
        return service.update_book(book_id, **data.model_dump(exclude_unset=True))

    @app.delete(
        "/books/{book_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        responses=NOT_FOUND,
        tags=["books"],
    )
    def delete_book(book_id: int, service: Service) -> None:
        service.delete_book(book_id)

    @app.get("/authors", response_model=list[AuthorResponse], tags=["authors"])
    def list_authors(service: Service) -> Any:
        return service.list_authors()

    @app.post(
        "/authors",
        response_model=AuthorResponse,
        status_code=status.HTTP_201_CREATED,
        responses=CONFLICT,
        tags=["authors"],
    )
    def create_author(data: AuthorCreate, service: Service) -> Any:
        return service.add_author(data.name)

    @app.get(
        "/authors/{author_id}/books",
        response_model=list[BookResponse],
        responses=NOT_FOUND,
        tags=["authors"],
    )
    def author_books(author_id: int, service: Service) -> Any:
        return service.books_of_author(author_id)

    @app.post("/authors/batch", response_model=list[AuthorBooks], tags=["authors"])
    async def authors_batch(data: AuthorsBatchRequest, client: Client) -> Any:
        """Паралельно отримує книги декількох авторів через HTTP."""
        try:
            return await client.books_of_authors(data.author_ids)
        except TimeoutError:
            return error_response(504, "timeout", "Пакетний запит перевищив ліміт часу")

    return app


app = create_app()
