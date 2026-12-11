"""Винятки системи обліку книг."""


class LibraryError(Exception):
    """Базовий виняток."""


class NotFoundError(LibraryError):
    """Запис із таким id не знайдено."""


class ConstraintError(LibraryError):
    """База даних відхилила зміни через порушення обмеження."""
