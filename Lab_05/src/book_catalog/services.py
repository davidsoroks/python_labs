"""Імпорт із політиками strict і tolerant та повний сценарій."""

import csv
import logging
from collections.abc import Iterator
from pathlib import Path

from book_catalog.exceptions import DataExportError, RecordValidationError
from book_catalog.exporters import get_exporter
from book_catalog.files import AtomicWriter, logged_operation
from book_catalog.models import AppConfig, Book, ImportStatistics, ProcessingConfig
from book_catalog.readers import get_importer
from book_catalog.validators import parse_book

logger = logging.getLogger(__name__)


def import_books(
    path: Path,
    *,
    rules: ProcessingConfig,
    statistics: ImportStatistics,
    errors: list[RecordValidationError] | None = None,
) -> Iterator[Book]:
    """Strict mode зупиняється на першій помилці, tolerant — пропускає запис."""
    for number, row in enumerate(get_importer(path).read(path), start=1):
        statistics.total += 1
        try:
            book = parse_book(row, record_number=number, rules=rules)
        except RecordValidationError as error:
            statistics.invalid += 1
            logger.warning("Запис %s, поле %s: %s", number, error.field, error)
            if not rules.skip_invalid:
                raise
            if errors is not None:
                errors.append(error)
            continue
        statistics.valid += 1
        yield book


def export_errors(errors: list[RecordValidationError], path: Path) -> None:
    try:
        with AtomicWriter(path) as file:
            writer = csv.writer(file)
            writer.writerow(("record", "field", "message"))
            writer.writerows((e.record_number, e.field, e) for e in errors)
    except OSError as error:
        raise DataExportError(f"Неможливо записати {path}") from error


def run_import(config: AppConfig) -> tuple[ImportStatistics, int]:
    statistics = ImportStatistics()
    errors: list[RecordValidationError] = []
    with logged_operation("Імпорт каталогу"):
        books = import_books(
            config.input_path,
            rules=config.processing,
            statistics=statistics,
            errors=errors,
        )
        exporter = get_exporter(config.output.path)
        exported = exporter.export(
            books, config.output.path, backup=config.output.backup
        )
        export_errors(errors, config.output.errors_path)
    return statistics, exported
