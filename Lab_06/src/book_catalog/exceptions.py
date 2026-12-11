"""Ієрархія винятків застосунку."""


class ApplicationError(Exception):
    """Базовий очікуваний виняток."""


class ConfigurationError(ApplicationError):
    """Конфігурація відсутня або некоректна."""


class DataError(ApplicationError):
    """Базовий виняток роботи з даними."""


class DataImportError(DataError):
    """Вхідний файл неможливо прочитати."""


class DataExportError(DataError):
    """Результат неможливо записати."""


class RecordValidationError(DataError):
    """Один запис каталогу некоректний."""

    def __init__(self, message: str, *, record_number: int, field: str) -> None:
        super().__init__(message)
        self.record_number = record_number
        self.field = field


class DuplicateBookError(DataError):
    """Книга з таким ISBN уже є в каталозі."""


class ExternalCatalogError(ApplicationError):
    """Зовнішній каталог недоступний."""
