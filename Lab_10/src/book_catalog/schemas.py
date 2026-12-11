"""Pydantic schemas: контракт REST API."""

from typing import Annotated, Any, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator


def check_isbn(value: str) -> str:
    """Контрольна сума ISBN-13: ваги 1 і 3, сума кратна 10."""
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(value))
    if total % 10:
        raise ValueError("некоректна контрольна сума ISBN-13")
    return value


Name = Annotated[str, Field(min_length=2, max_length=120)]
Title = Annotated[str, Field(min_length=1, max_length=200)]
Year = Annotated[int, Field(ge=1450, le=2100)]
Pages = Annotated[int, Field(gt=0, le=20_000)]
Isbn = Annotated[str, Field(pattern=r"^[0-9]{13}$"), AfterValidator(check_isbn)]


class RequestModel(BaseModel):
    """Обрізає пробіли та відхиляє невідомі поля."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class AuthorCreate(RequestModel):
    name: Name


class BookCreate(RequestModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Місто",
                "author_id": 1,
                "year": 1928,
                "pages": 296,
                "isbn": "9780306406157",
            }
        }
    )

    title: Title
    author_id: int = Field(gt=0)
    year: Year
    pages: Pages
    isbn: Isbn | None = None


class BookUpdate(RequestModel):
    title: Title | None = None
    author_id: int | None = Field(default=None, gt=0)
    year: Year | None = None
    pages: Pages | None = None
    isbn: Isbn | None = None

    @model_validator(mode="after")
    def check_changes(self) -> Self:
        changes: dict[str, Any] = self.model_dump(exclude_unset=True)
        if not changes:
            raise ValueError("потрібно передати хоча б одне поле")
        # null дозволено лише для isbn: решта колонок у базі NOT NULL
        empty = [k for k, v in changes.items() if v is None and k != "isbn"]
        if empty:
            raise ValueError(f"поля не можуть бути null: {', '.join(empty)}")
        return self


class AuthorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    year: int
    pages: int
    isbn: str | None
    author: AuthorResponse


class StatisticsResponse(BaseModel):
    books_count: int
    average_pages: float
    largest_book: BookResponse | None


class AuthorsBatchRequest(RequestModel):
    author_ids: list[Annotated[int, Field(gt=0)]] = Field(min_length=1, max_length=50)


class AuthorBooks(BaseModel):
    author_id: int
    books: list[BookResponse] = []
    error: str | None = None


class ErrorResponse(BaseModel):
    error: str
    detail: str
