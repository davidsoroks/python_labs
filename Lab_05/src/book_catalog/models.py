"""Моделі даних і конфігурації."""

from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Book:
    isbn: str
    title: str
    author: str
    year: int
    pages: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class OutputConfig:
    path: Path
    errors_path: Path
    backup: bool


@dataclass(frozen=True, slots=True)
class ProcessingConfig:
    min_year: int
    max_year: int
    skip_invalid: bool


@dataclass(frozen=True, slots=True)
class LoggingConfig:
    level: str
    path: Path
    max_bytes: int
    backup_count: int


@dataclass(frozen=True, slots=True)
class AppConfig:
    input_path: Path
    output: OutputConfig
    processing: ProcessingConfig
    logging: LoggingConfig


@dataclass
class ImportStatistics:
    total: int = 0
    valid: int = 0
    invalid: int = 0
