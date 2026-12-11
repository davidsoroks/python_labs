"""П'ять експериментів лабораторної роботи."""

import csv
import logging
import traceback
import tracemalloc
from collections.abc import Callable, Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from book_catalog.config import load_config
from book_catalog.exceptions import ApplicationError, RecordValidationError
from book_catalog.exporters import JsonExporter
from book_catalog.generator import generate_catalog, make_isbn
from book_catalog.models import Book, ImportStatistics, ProcessingConfig
from book_catalog.services import import_books
from book_catalog.validators import parse_book

CONFIG = """schema_version: 1
input: {{path: "{input}"}}
output: {{path: "{output}", errors_path: "{errors}", backup: false}}
processing: {{min_year: {min_year}, max_year: 2026, skip_invalid: true}}
logging: {{level: INFO, path: "{log}", max_bytes: 1000, backup_count: 1}}
"""


def strict_vs_tolerant(root: Path) -> None:
    print("1. Strict vs tolerant (1000 коректних + 10 некоректних)")
    source = root / "mixed.csv"
    generate_catalog(source, 1000, 10)
    for skip_invalid in (False, True):
        stats = ImportStatistics()
        output = root / f"mixed_{skip_invalid}.json"
        rules = ProcessingConfig(1800, 2026, skip_invalid)
        try:
            exported = JsonExporter().export(
                import_books(source, rules=rules, statistics=stats), output
            )
            finish = "успішно"
        except RecordValidationError as error:
            exported, finish = 0, f"зупинено: {error}"
        print(
            f"  {'tolerant' if skip_invalid else 'strict':<9}total={stats.total}, "
            f"valid={stats.valid}, invalid={stats.invalid}, "
            f"exported={exported}, {finish}"
        )


def eager_import(path: Path) -> int:
    with path.open(encoding="utf-8", newline="") as file:
        return len(list(csv.DictReader(file)))


def streaming_import(path: Path) -> int:
    def rows() -> Iterator[dict[str, str]]:
        with path.open(encoding="utf-8", newline="") as file:
            yield from csv.DictReader(file)

    return sum(1 for _ in rows())


def measure(function: Callable[[Path], int], path: Path) -> tuple[float, float]:
    """Час вимірюється окремо, бо tracemalloc сповільнює виконання."""
    start = perf_counter()
    function(path)
    elapsed = perf_counter() - start
    tracemalloc.start()
    function(path)
    peak = tracemalloc.get_traced_memory()[1] / 1024 / 1024
    tracemalloc.stop()
    return elapsed, peak


def streaming_vs_eager(root: Path) -> None:
    print("\n2. Streaming vs eager")
    print("  Records | Eager, s | Streaming, s | Eager, MB | Streaming, MB")
    for size in (10_000, 100_000, 500_000):
        path = root / f"{size}.csv"
        generate_catalog(path, size)
        eager, streaming = measure(eager_import, path), measure(streaming_import, path)
        print(
            f"  {size:>7} | {eager[0]:8.3f} | {streaming[0]:12.3f} | "
            f"{eager[1]:9.2f} | {streaming[1]:13.2f}"
        )


def exception_chaining() -> None:
    print("\n3. Exception chaining")
    row = {
        "isbn": make_isbn(1),
        "title": "Місто",
        "author": "Валер'ян Підмогильний",
        "year": "wrong",
        "pages": "296",
    }
    try:
        parse_book(row, record_number=1, rules=ProcessingConfig(1800, 2026, False))
    except RecordValidationError as error:
        chain: BaseException | None = error
        while chain is not None:
            last = traceback.format_exception_only(chain)[-1].strip()
            print(f"  {last}")
            chain = chain.__cause__


def atomic_output(root: Path) -> None:
    print("\n4. Atomic output")
    output = root / "atomic.json"
    output.write_text("old valid data", encoding="utf-8")

    def broken() -> Iterator[Book]:
        yield Book(make_isbn(1), "Місто", "Валер'ян Підмогильний", 1928, 296)
        raise RuntimeError("збій під час експорту")

    try:
        JsonExporter().export(broken(), output)
    except RuntimeError as error:
        print(f"  Виняток: {error}")
    print(f"  Попередній вміст збережено: {output.read_text() == 'old valid data'}")
    print(f"  Тимчасовий файл видалено: {not (root / 'atomic.json.tmp').exists()}")


def configuration_errors(root: Path) -> None:
    print("\n5. Configuration errors")
    source = root / "mixed.csv"

    def render(min_year: int = 1800, input_path: Path = source) -> str:
        return CONFIG.format(
            input=input_path.as_posix(),
            output=(root / "new" / "nested" / "books.json").as_posix(),
            errors=(root / "errors.csv").as_posix(),
            log=(root / "app.log").as_posix(),
            min_year=min_year,
        )

    valid = render()
    cases: dict[str, str | None] = {
        "немає config.yaml": None,
        "пошкоджений YAML": "input: [",
        "немає ключа input": "\n".join(
            line for line in valid.splitlines() if not line.startswith("input")
        ),
        "min_year = 3000": render(min_year=3000),
        "немає вхідного файла": render(input_path=root / "absent.csv"),
        "немає каталогу output": valid,
    }
    for name, content in cases.items():
        path = root / "case.yaml"
        path.unlink(missing_ok=True)
        if content is not None:
            path.write_text(content, encoding="utf-8")
        try:
            config = load_config(path)
            JsonExporter().export([], config.output.path)
            result = "OK, каталог створено автоматично"
        except ApplicationError as error:
            message = str(error).replace(root.as_posix(), "…").replace(str(root), "…")
            result = f"{type(error).__name__}: {message}"
        print(f"  {name:<24}{result}")


def main() -> None:
    logging.disable(logging.CRITICAL)
    with TemporaryDirectory() as directory:
        root = Path(directory)
        strict_vs_tolerant(root)
        streaming_vs_eager(root)
        exception_chaining()
        atomic_output(root)
        configuration_errors(root)


if __name__ == "__main__":
    main()
