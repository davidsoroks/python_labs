"""Власні винятки застосунку."""


class BookCatalogError(Exception):
    """Базовий виняток системи обліку книг."""


class ValidationError(BookCatalogError):
    """Введені дані про книгу некоректні."""


class DuplicateBookError(BookCatalogError):
    """Така книга вже є в каталозі."""
