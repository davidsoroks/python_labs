"""Потоковий атомарний експорт у JSON та JSON Lines."""

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Protocol

from book_catalog.exceptions import DataExportError
from book_catalog.files import AtomicWriter
from book_catalog.models import Book


class Exporter(Protocol):
    def export(
        self, books: Iterable[Book], path: Path, *, backup: bool = False
    ) -> int: ...


class JsonExporter:
    def export(self, books: Iterable[Book], path: Path, *, backup: bool = False) -> int:
        count = 0
        try:
            with AtomicWriter(path, backup=backup) as file:
                file.write("[")
                for book in books:
                    file.write(",\n" if count else "\n")
                    json.dump(book.to_dict(), file, ensure_ascii=False)
                    count += 1
                file.write("\n]\n")
        except OSError as error:
            raise DataExportError(f"Неможливо записати {path}") from error
        return count


class JsonLinesExporter:
    def export(self, books: Iterable[Book], path: Path, *, backup: bool = False) -> int:
        count = 0
        try:
            with AtomicWriter(path, backup=backup) as file:
                for book in books:
                    file.write(json.dumps(book.to_dict(), ensure_ascii=False) + "\n")
                    count += 1
        except OSError as error:
            raise DataExportError(f"Неможливо записати {path}") from error
        return count


EXPORTERS: dict[str, Exporter] = {
    ".json": JsonExporter(),
    ".jsonl": JsonLinesExporter(),
}


def get_exporter(path: Path) -> Exporter:
    try:
        return EXPORTERS[path.suffix.lower()]
    except KeyError as error:
        raise DataExportError(f"Непідтримуваний формат: {path.suffix}") from error
