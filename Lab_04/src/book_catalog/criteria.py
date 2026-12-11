"""Стратегії відбору книг (Strategy pattern)."""

from abc import ABC, abstractmethod

from book_catalog.models import Book


class SearchCriterion(ABC):
    @abstractmethod
    def matches(self, book: Book) -> bool:
        """Чи відповідає книга критерію."""

    def __and__(self, other: "SearchCriterion") -> "SearchCriterion":
        return AllOf(self, other)


class AllOf(SearchCriterion):
    """Композиція критеріїв через логічне «і»."""

    def __init__(self, *criteria: SearchCriterion) -> None:
        self._criteria = criteria

    def matches(self, book: Book) -> bool:
        return all(criterion.matches(book) for criterion in self._criteria)


class ByAuthor(SearchCriterion):
    def __init__(self, name: str) -> None:
        self._name = name.casefold()

    def matches(self, book: Book) -> bool:
        return self._name in book.author.name.casefold()


class ByTitle(SearchCriterion):
    def __init__(self, text: str) -> None:
        self._text = text.casefold()

    def matches(self, book: Book) -> bool:
        return self._text in book.title.casefold()


class ByYears(SearchCriterion):
    def __init__(self, start: int, end: int) -> None:
        self._start = start
        self._end = end

    def matches(self, book: Book) -> bool:
        return self._start <= book.year <= self._end
