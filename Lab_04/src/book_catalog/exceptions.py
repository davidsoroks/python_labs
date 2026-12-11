"""Ієрархія винятків предметної області."""


class LibraryError(Exception):
    """Базовий виняток бібліотеки."""


class InvalidValueError(LibraryError, ValueError):
    """Value object отримав недопустиме значення."""


class DuplicateItemError(LibraryError):
    """Об'єкт із таким ідентифікатором уже існує."""


class ItemNotFoundError(LibraryError):
    """Об'єкт не знайдено."""
