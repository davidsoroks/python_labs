"""Сутності предметної області."""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass, field

from book_catalog.exceptions import DuplicateItemError, InvalidValueError
from book_catalog.value_objects import PageCount, PublicationInfo


@dataclass(frozen=True, slots=True)
class Author:
    id: int
    name: str

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise InvalidValueError("Ім'я автора не може бути порожнім")


class LibraryItem(ABC):
    """Абстрактна одиниця зберігання. Базовий клас для всіх видань."""

    def __init__(self, id: int, title: str, publication: PublicationInfo) -> None:
        self.id = id
        self.title = title  # присвоєння проходить через property
        self.publication = publication

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        cleaned = " ".join(value.split())
        if not cleaned:
            raise InvalidValueError("Назва не може бути порожньою")
        self._title = cleaned

    @property
    def year(self) -> int:
        return self.publication.year

    @abstractmethod
    def describe(self) -> str:
        """Опис для звіту."""

    def __str__(self) -> str:
        return self.describe()


class Book(LibraryItem):
    """Паперова книга."""

    def __init__(
        self,
        id: int,
        title: str,
        author: Author,
        publication: PublicationInfo,
        pages: PageCount,
    ) -> None:
        super().__init__(id, title, publication)
        if pages.value == 0:
            raise InvalidValueError("Книга повинна мати хоча б одну сторінку")
        self.author = author
        self.pages = pages

    def describe(self) -> str:
        return f"{self.author.name} — «{self.title}» ({self.publication}), {self.pages}"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(id={self.id}, title={self.title!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)


class ElectronicBook(Book):
    """Електронна книга є книгою (is-a) з додатковим форматом файла."""

    def __init__(
        self,
        id: int,
        title: str,
        author: Author,
        publication: PublicationInfo,
        pages: PageCount,
        file_format: str,
    ) -> None:
        super().__init__(id, title, author, publication, pages)
        self.file_format = file_format.upper()

    def describe(self) -> str:
        return f"{super().describe()} [{self.file_format}]"


@dataclass
class BookCatalog:
    """Іменований каталог: колекція книг із поведінкою контейнера Python."""

    name: str
    _books: list[Book] = field(default_factory=list)

    def add(self, book: Book) -> None:
        if book in self:
            raise DuplicateItemError(f"Книга з id={book.id} вже є в «{self.name}»")
        self._books.append(book)

    @property
    def total_pages(self) -> PageCount:
        return sum((book.pages for book in self._books), start=PageCount(0))

    def __len__(self) -> int:
        return len(self._books)

    def __iter__(self) -> Iterator[Book]:
        return iter(self._books)

    def __contains__(self, book: object) -> bool:
        return book in self._books

    def __getitem__(self, index: int) -> Book:
        return self._books[index]


class LibraryRegistry:
    """Реєстр бібліотеки: складається (has-a) з декількох каталогів."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._catalogs: dict[str, BookCatalog] = {}

    def catalog(self, name: str) -> BookCatalog:
        """Повертає наявний каталог або створює новий."""
        return self._catalogs.setdefault(name, BookCatalog(name))

    @property
    def catalogs(self) -> tuple[BookCatalog, ...]:
        return tuple(self._catalogs.values())

    def __len__(self) -> int:
        return sum(len(catalog) for catalog in self.catalogs)
