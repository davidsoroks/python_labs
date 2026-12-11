"""Конкретні реалізації Exporter і Notifier (без успадкування Protocol)."""

import json
from collections.abc import Iterable

from book_catalog.dto import book_to_payload
from book_catalog.models import Book


class JsonExporter:
    def export(self, books: Iterable[Book]) -> str:
        payload = [book_to_payload(book) for book in books]
        return json.dumps(payload, ensure_ascii=False, indent=2)


class TextExporter:
    def export(self, books: Iterable[Book]) -> str:
        return "\n".join(f"- {book}" for book in books)


class ConsoleNotifier:
    def notify(self, message: str) -> None:
        print(f"[сповіщення] {message}")


class MemoryNotifier:
    """Fake для тестів: запам'ятовує повідомлення."""

    def __init__(self) -> None:
        self.messages: list[str] = []

    def notify(self, message: str) -> None:
        self.messages.append(message)
